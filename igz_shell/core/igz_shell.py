# SPDX-License-Identifier: GPL-3.0-or-later
"""Parametric Shell — logarithmic spiral shell geometry and scene builder."""

from __future__ import annotations

import inspect
import math
from typing import Any

from PySide6.QtGui import QVector3D
from PySide6.QtWidgets import QApplication, QMessageBox

from _igz_shell_core import tr
from _igz_shell_core.limits import check_face_count

try:
    from core.history import SnapshotImport
except Exception:  # pragma: no cover - fallback if run outside host
    SnapshotImport = None

try:
    from core.group import Group as _CoreGroup, Mesh as _CoreMesh, new_uid as _new_uid
except Exception:  # pragma: no cover - fallback if run outside host
    _CoreGroup = None
    _CoreMesh = None
    _new_uid = None

try:
    from core.mesh import (
        EDGE_FLAG_DEFAULTS as _MESH_EDGE_FLAG_DEFAULTS,
        edge_flags as _mesh_edge_flags,
        stamp_edge_flags as _mesh_stamp_edge_flags,
    )
except Exception:  # pragma: no cover - fallback if run outside host
    _mesh_edge_flags = None
    _mesh_stamp_edge_flags = None
    _MESH_EDGE_FLAG_DEFAULTS = (False, None, None, False, None)


class GenerationCancelled(Exception):
    """Raised when the user cancels shell generation mid-process."""


def _orient_point(
    x: float,
    y: float,
    z: float,
    axis: str,
    origin: tuple[float, float, float] = (0.0, 0.0, 0.0),
) -> tuple[float, float, float]:
    """Map canonical Z-axis coiling coordinates to X, Y, or Z and apply origin."""
    ax = (axis or "Z").upper()
    if ax == "X":
        rx, ry, rz = (z, y, -x)
    elif ax == "Y":
        rx, ry, rz = (x, z, -y)
    else:
        rx, ry, rz = (x, y, z)
    return (rx + origin[0], ry + origin[1], rz + origin[2])


def _sub(
    a: tuple[float, float, float], b: tuple[float, float, float]
) -> tuple[float, float, float]:
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross(
    u: tuple[float, float, float], v: tuple[float, float, float]
) -> tuple[float, float, float]:
    return (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )


def _dot(
    u: tuple[float, float, float], v: tuple[float, float, float]
) -> float:
    return u[0] * v[0] + u[1] * v[1] + u[2] * v[2]


def _ensure_outward_winding(
    loop_indices: list[int],
    vertices: list[tuple[float, float, float]],
    outward_hint: tuple[float, float, float],
) -> tuple[int, ...]:
    """Ensure polygon winding points along outward_hint so front face is outward."""
    if len(loop_indices) < 3:
        return tuple(loop_indices)
    p0 = vertices[loop_indices[0]]
    p1 = vertices[loop_indices[1]]
    p2 = vertices[loop_indices[2]]
    n = _cross(_sub(p1, p0), _sub(p2, p0))
    if _dot(n, outward_hint) < 0.0:
        return tuple(reversed(loop_indices))
    return tuple(loop_indices)


def _check_cancelled(panel=None) -> None:
    if panel is not None and hasattr(panel, "is_cancelled") and panel.is_cancelled():
        raise GenerationCancelled()


def build_shell_mesh(
    params: dict,
    panel=None,
) -> tuple[list[tuple[float, float, float]], list[tuple[int, ...]]]:
    """Build vertices and outward-oriented quad/triangle faces for a spiral shell."""
    axis = str(params.get("axis", "Z") or "Z").upper()
    direction = str(params.get("direction", "ccw") or "ccw").lower()
    dir_sign = -1.0 if direction == "cw" else 1.0

    curve_shape = str(params.get("curve_shape", "circular"))
    shape_s = max(0.05, float(params.get("shape_s", 1.35)))
    expansion_w = max(1.01, float(params.get("expansion_w", 2.20)))
    position_d = max(0.0, float(params.get("position_d", 0.35)))
    translation_t = float(params.get("translation_t", 1.40))
    turns = max(0.05, float(params.get("turns", 2.50)))
    n_u = max(8, int(params.get("spiral_steps", 96)))
    n_v = max(6, int(params.get("profile_steps", 24)))
    thickness = max(0.0, float(params.get("thickness", 0.0)))
    build_inner = bool(params.get("build_inner", True))
    close_ends = bool(params.get("close_ends", True)) if build_inner else False
    scale = max(0.01, float(params.get("scale", 1.0)))

    raw_origin = params.get("origin") or (0.0, 0.0, 0.0)
    origin = (
        float(raw_origin[0]) if len(raw_origin) > 0 else 0.0,
        float(raw_origin[1]) if len(raw_origin) > 1 else 0.0,
        float(raw_origin[2]) if len(raw_origin) > 2 else 0.0,
    )

    two_pi = 2.0 * math.pi
    max_theta = turns * two_pi
    growth_k = math.log(expansion_w) / two_pi
    base_scale = 1.0

    outer_rings: list[list[tuple[float, float, float]]] = []
    inner_rings: list[list[tuple[float, float, float]]] = []
    section_centers: list[tuple[float, float, float]] = []
    has_thickness = bool(build_inner and thickness > 1e-6)

    for i in range(n_u + 1):
        if i % 8 == 0:
            _check_cancelled(panel)
            if panel is not None and hasattr(panel, "update_progress"):
                panel.update_progress(int(30.0 * i / max(1, n_u)), 100)
                QApplication.processEvents()

        u = i / n_u
        theta = dir_sign * (u * max_theta)
        exp_factor = math.exp(growth_k * abs(theta))

        denom = 1.0 + position_d
        raw_ratio = (1.0 - position_d) / denom if denom > 0 else 0.25
        ratio = max(0.18, abs(raw_ratio))
        r_aperture = max(0.02, base_scale * exp_factor * ratio)
        r_center = position_d * exp_factor

        if curve_shape == "elliptical":
            rx_out = r_aperture * math.sqrt(shape_s)
            rz_out = r_aperture / math.sqrt(shape_s)
        else:
            rx_out = r_aperture
            rz_out = r_aperture * shape_s

        if has_thickness:
            local_wall = thickness * exp_factor
            max_safe_wall = 0.75 * min(rx_out, rz_out)
            safe_wall = min(local_wall, max_safe_wall)
            rx_in = max(1e-4, rx_out - safe_wall)
            rz_in = max(1e-4, rz_out - safe_wall)
        else:
            rx_in = rx_out
            rz_in = rz_out

        z_offset = dir_sign * translation_t * (exp_factor - 1.0)
        cos_th = math.cos(theta)
        sin_th = math.sin(theta)

        c_pt = _orient_point(
            r_center * cos_th * scale,
            r_center * sin_th * scale,
            z_offset * scale,
            axis,
            origin,
        )
        section_centers.append(c_pt)

        ring_out: list[tuple[float, float, float]] = []
        ring_in: list[tuple[float, float, float]] = []

        for j in range(n_v):
            phi = (j / n_v) * two_pi
            c_phi = math.cos(phi)
            s_phi = math.sin(phi)

            local_r_out = r_center + rx_out * c_phi
            local_z_out = z_offset + rz_out * s_phi
            ring_out.append(
                _orient_point(
                    local_r_out * cos_th * scale,
                    local_r_out * sin_th * scale,
                    local_z_out * scale,
                    axis,
                    origin,
                )
            )

            if has_thickness:
                local_r_in = r_center + rx_in * c_phi
                local_z_in = z_offset + rz_in * s_phi
                ring_in.append(
                    _orient_point(
                        local_r_in * cos_th * scale,
                        local_r_in * sin_th * scale,
                        local_z_in * scale,
                        axis,
                        origin,
                    )
                )

        outer_rings.append(ring_out)
        if has_thickness:
            inner_rings.append(ring_in)

    vertices: list[tuple[float, float, float]] = []
    faces: list[tuple[int, ...]] = []

    def _append_rings(
        rings_data: list[list[tuple[float, float, float]]],
    ) -> list[list[int]]:
        idx_grid: list[list[int]] = []
        for ring in rings_data:
            row_indices: list[int] = []
            for pt in ring:
                row_indices.append(len(vertices))
                vertices.append(pt)
            idx_grid.append(row_indices)
        return idx_grid

    outer_grid = _append_rings(outer_rings)

    for i in range(n_u):
        r0 = outer_grid[i]
        r1 = outer_grid[i + 1]
        c_mid = (
            0.5 * (section_centers[i][0] + section_centers[i + 1][0]),
            0.5 * (section_centers[i][1] + section_centers[i + 1][1]),
            0.5 * (section_centers[i][2] + section_centers[i + 1][2]),
        )
        for j in range(n_v):
            jn = (j + 1) % n_v
            quad = [r0[j], r1[j], r1[jn], r0[jn]]
            f_center = (
                0.25 * sum(vertices[k][0] for k in quad),
                0.25 * sum(vertices[k][1] for k in quad),
                0.25 * sum(vertices[k][2] for k in quad),
            )
            hint = _sub(f_center, c_mid)
            faces.append(_ensure_outward_winding(quad, vertices, hint))

    if has_thickness and inner_rings:
        inner_grid = _append_rings(inner_rings)

        for i in range(n_u):
            r0 = inner_grid[i]
            r1 = inner_grid[i + 1]
            c_mid = (
                0.5 * (section_centers[i][0] + section_centers[i + 1][0]),
                0.5 * (section_centers[i][1] + section_centers[i + 1][1]),
                0.5 * (section_centers[i][2] + section_centers[i + 1][2]),
            )
            for j in range(n_v):
                jn = (j + 1) % n_v
                quad = [r0[j], r1[j], r1[jn], r0[jn]]
                f_center = (
                    0.25 * sum(vertices[k][0] for k in quad),
                    0.25 * sum(vertices[k][1] for k in quad),
                    0.25 * sum(vertices[k][2] for k in quad),
                )
                hint = _sub(c_mid, f_center)
                faces.append(_ensure_outward_winding(quad, vertices, hint))

        if close_ends:
            start_hint = _sub(section_centers[0], section_centers[1])
            end_hint = _sub(section_centers[-1], section_centers[-2])
            for j in range(n_v):
                jn = (j + 1) % n_v
                end_quad = [
                    outer_grid[-1][j],
                    inner_grid[-1][j],
                    inner_grid[-1][jn],
                    outer_grid[-1][jn],
                ]
                start_quad = [
                    outer_grid[0][j],
                    inner_grid[0][j],
                    inner_grid[0][jn],
                    outer_grid[0][jn],
                ]
                faces.append(_ensure_outward_winding(end_quad, vertices, end_hint))
                faces.append(_ensure_outward_winding(start_quad, vertices, start_hint))

    return vertices, faces


def _populate_mesh(
    mesh: Any,
    vertices: list[tuple[float, float, float]],
    faces: list[tuple[int, ...]],
    name: str,
    params: dict,
    panel=None,
) -> int:
    """Populate a core.group.Mesh using QVector3D loops via Mesh.add_face."""
    add_face = getattr(mesh, "add_face", None)
    if not callable(add_face):
        raise RuntimeError("Mesh does not expose a callable add_face method.")

    qvecs = [QVector3D(float(x), float(y), float(z)) for (x, y, z) in vertices]
    added = 0
    first_err: Exception | None = None
    total_faces = max(1, len(faces))

    for idx, f_idx in enumerate(faces):
        if idx % 200 == 0:
            _check_cancelled(panel)
            if panel is not None and hasattr(panel, "update_progress"):
                pct = 30 + int(60.0 * idx / total_faces)
                panel.update_progress(pct, 100)
                QApplication.processEvents()

        loop = [qvecs[k] for k in f_idx]
        try:
            face = add_face(loop)
            if face is not None:
                if not hasattr(face, "attrs") or not isinstance(face.attrs, dict):
                    face.attrs = {}
                face.attrs["igz_shell"] = name
                face.attrs["igz_shell_params"] = dict(params)
                added += 1
        except Exception as exc:
            if first_err is None:
                first_err = exc

    if added == 0 and first_err is not None:
        raise RuntimeError(f"add_face failed: {first_err}") from first_err

    weld = getattr(mesh, "weld_coincident", None)
    if callable(weld):
        try:
            weld()
        except Exception:
            pass

    return added


def _point_xyz(pt) -> tuple[float, float, float] | None:
    if pt is None:
        return None
    pos = getattr(pt, "position", None)
    if pos is not None and pos is not pt:
        pt = pos

    if isinstance(pt, (tuple, list)) and len(pt) >= 3:
        try:
            return (float(pt[0]), float(pt[1]), float(pt[2]))
        except Exception:
            return None

    coords: list[float] = []
    for attr in ("x", "y", "z"):
        if not hasattr(pt, attr):
            return None
        val = getattr(pt, attr)
        if callable(val):
            try:
                val = val()
            except Exception:
                return None
        try:
            coords.append(float(val))
        except Exception:
            return None

    return (coords[0], coords[1], coords[2])


def _vec_norm(
    v: tuple[float, float, float] | None,
) -> tuple[float, float, float] | None:
    if v is None:
        return None
    length = math.sqrt(_dot(v, v))
    if length <= 1e-12:
        return None
    return (v[0] / length, v[1] / length, v[2] / length)


def _face_normal_unit(face) -> tuple[float, float, float] | None:
    if face is None:
        return None

    fn_normal = getattr(face, "normal", None)
    if callable(fn_normal):
        try:
            norm = _vec_norm(_point_xyz(fn_normal()))
            if norm is not None:
                return norm
        except Exception:
            pass

    verts = getattr(face, "loop", None)
    if verts is None:
        verts = getattr(face, "vertices", None)
        if callable(verts):
            try:
                verts = verts()
            except Exception:
                verts = []

    pts = [p for p in (_point_xyz(v) for v in (verts or [])) if p is not None]
    if len(pts) < 3:
        return None

    nx = ny = nz = 0.0
    count = len(pts)
    for idx in range(count):
        curr = pts[idx]
        nxt = pts[(idx + 1) % count]
        nx += (curr[1] - nxt[1]) * (curr[2] + nxt[2])
        ny += (curr[2] - nxt[2]) * (curr[0] + nxt[0])
        nz += (curr[0] - nxt[0]) * (curr[1] + nxt[1])
    return _vec_norm((nx, ny, nz))


def _dihedral_angle_deg(face_a, face_b) -> float:
    n1 = _face_normal_unit(face_a)
    n2 = _face_normal_unit(face_b)
    if n1 is None or n2 is None:
        return 0.0
    cos_theta = max(-1.0, min(1.0, _dot(n1, n2)))
    return math.degrees(math.acos(cos_theta))


def _set_edge_soft(edge, is_soft: bool) -> None:
    soft_val = bool(is_soft)
    if _mesh_edge_flags is not None and _mesh_stamp_edge_flags is not None:
        try:
            current = _mesh_edge_flags(edge)
            flags = (
                list(current)
                if isinstance(current, (tuple, list)) and len(current) >= 4
                else list(_MESH_EDGE_FLAG_DEFAULTS)
            )
            flags[0] = soft_val
            _mesh_stamp_edge_flags(edge, tuple(flags))
        except Exception:
            pass

    if hasattr(edge, "soft"):
        try:
            edge.soft = soft_val
        except Exception:
            pass


def _smooth_mesh_edges(mesh: Any, max_angle_deg: float = 30.0) -> int:
    """Mark edges between adjacent faces within max_angle_deg as soft."""
    if mesh is None or max_angle_deg <= 0.0:
        return 0

    edges = getattr(mesh, "edges", None)
    if callable(edges):
        try:
            edges = edges()
        except Exception:
            edges = []
    if not edges:
        return 0

    softened = 0
    for edge in edges:
        faces = getattr(edge, "faces", None)
        if callable(faces):
            try:
                faces = faces()
            except Exception:
                faces = []
        face_list = list(faces or [])
        if len(face_list) != 2:
            continue
        ang = _dihedral_angle_deg(face_list[0], face_list[1])
        if ang <= max_angle_deg + 1e-9:
            _set_edge_soft(edge, True)
            softened += 1
    return softened


def _build_group(name: str, mesh: Any, params: dict) -> Any:
    """Instantiate core.group.Group and attach mesh."""
    if _CoreGroup is None:
        raise RuntimeError("core.group.Group is not available.")

    uid = _new_uid() if callable(_new_uid) else None
    group = None
    last_err: Exception | None = None

    try:
        sig = inspect.signature(_CoreGroup)
        kwargs: dict[str, Any] = {}
        for param_name in sig.parameters:
            if param_name == "name":
                kwargs["name"] = name
            elif param_name == "mesh":
                kwargs["mesh"] = mesh
            elif param_name == "uid" and uid is not None:
                kwargs["uid"] = uid
        if kwargs:
            group = _CoreGroup(**kwargs)
    except Exception:
        group = None

    if group is None:
        for args, kwargs in (
            ((), {"name": name, "mesh": mesh}),
            ((), {"name": name}),
            ((name, mesh), {}),
            ((name,), {}),
            ((), {}),
        ):
            try:
                group = _CoreGroup(*args, **kwargs)
                break
            except TypeError as exc:
                last_err = exc
                continue
            except Exception as exc:
                last_err = exc
                break

    if group is None:
        raise RuntimeError(f"Failed to instantiate Group: {last_err}")

    if hasattr(group, "name") and getattr(group, "name", None) != name:
        try:
            group.name = name
        except Exception:
            pass

    if getattr(group, "mesh", None) is not mesh:
        try:
            group.mesh = mesh
        except Exception:
            pass

    if uid is not None and hasattr(group, "uid") and not getattr(group, "uid", None):
        try:
            group.uid = uid
        except Exception:
            pass

    if not hasattr(group, "attrs") or not isinstance(group.attrs, dict):
        try:
            group.attrs = {}
        except Exception:
            pass
    if isinstance(getattr(group, "attrs", None), dict):
        group.attrs["igz_shell"] = name
        group.attrs["igz_shell_params"] = dict(params)

    return group


def _add_mesh_to_scene(
    scene: Any,
    name: str,
    vertices: list[tuple[float, float, float]],
    faces: list[tuple[int, ...]],
    params: dict,
    panel=None,
) -> int:
    """Create a named Group containing the shell mesh and register in scene."""
    if _CoreMesh is None:
        raise RuntimeError("core.group.Mesh is not available.")

    mesh = _CoreMesh()
    face_count = _populate_mesh(mesh, vertices, faces, name, params, panel=panel)

    if bool(params.get("smooth_edges", True)):
        smooth_angle = float(params.get("smooth_angle", 30.0))
        _smooth_mesh_edges(mesh, max_angle_deg=smooth_angle)

    group = _build_group(name, mesh, params)

    groups = getattr(scene, "groups", None)
    if not isinstance(groups, list):
        raise RuntimeError("scene.groups list is not available.")

    groups.append(group)

    groups_by_uid = getattr(scene, "groups_by_uid", None)
    uid = getattr(group, "uid", None)
    if isinstance(groups_by_uid, dict) and uid is not None:
        groups_by_uid[uid] = group

    sel = getattr(scene, "selection", None)
    if isinstance(sel, list):
        sel.clear()
        sel.append(group)

    return face_count


def load_selected_group_params(app, panel=None) -> None:
    """Read igz_shell_params from the selected Group and populate the panel."""
    window = getattr(app, "window", None)
    title_tr = tr("Parametric Shell")
    scene = getattr(app, "scene", None)
    selection = list(getattr(scene, "selection", None) or []) if scene else []

    for item in selection:
        if type(item).__name__ in ("Group", "ComponentInstance"):
            attrs = getattr(item, "attrs", None)
            if isinstance(attrs, dict) and isinstance(attrs.get("igz_shell_params"), dict):
                grp_name = str(getattr(item, "name", "") or attrs.get("igz_shell") or "Group")
                if panel is not None and hasattr(panel, "load_from_params"):
                    panel.load_from_params(attrs["igz_shell_params"], source_name=grp_name)
                return

    msg = tr("No selected shell group with saved parameters found.")
    if panel is not None:
        panel.log_warn(msg)
    else:
        QMessageBox.information(window, title_tr, msg)


def run(app, params: dict, panel=None) -> None:
    """Generate and insert a parametric shell group into the scene."""
    window = getattr(app, "window", None)
    title_tr = tr("Parametric Shell")
    name = str(params.get("name", "ParametricShell")).strip() or "ParametricShell"

    scene = getattr(app, "scene", None)
    if scene is None:
        if panel is not None:
            panel.log_error(tr("No active scene available."))
            panel.finish_progress(reset_to_zero=True)
        QMessageBox.information(window, title_tr, tr("No active scene available."))
        return

    try:
        vertices, faces = build_shell_mesh(params, panel=panel)
        check_face_count(len(faces))
    except GenerationCancelled:
        if panel is not None:
            panel.finish_progress(reset_to_zero=True)
        return
    except ValueError as exc:
        if panel is not None:
            panel.log_warn(str(exc))
            panel.finish_progress(reset_to_zero=True)
        QMessageBox.warning(window, title_tr, str(exc))
        return
    except Exception as exc:
        if panel is not None:
            panel.log_error(str(exc))
            panel.finish_progress(reset_to_zero=True)
        QMessageBox.critical(
            window, title_tr, tr("Error: {e}").format(e=exc)
        )
        return

    added_count = [0]

    def mutate(_scene):
        added_count[0] = _add_mesh_to_scene(
            scene, name, vertices, faces, params, panel=panel
        )
        return added_count[0]

    try:
        history = getattr(getattr(app, "viewport", None), "history", None)
        if SnapshotImport is not None and history is not None and hasattr(history, "execute"):
            history.execute(SnapshotImport(mutate))
        else:
            mutate(scene)

        for ver_attr in ("geometry_version", "content_version", "version"):
            if hasattr(scene, ver_attr):
                try:
                    setattr(scene, ver_attr, getattr(scene, ver_attr) + 1)
                except Exception:
                    pass

        viewport = getattr(app, "viewport", None)
        notify = getattr(viewport, "notify_scene_changed", None)
        if callable(notify):
            notify()
        update_vp = getattr(viewport, "update", None)
        if callable(update_vp):
            update_vp()

        if panel is not None:
            panel.finish_progress(reset_to_zero=True)
            panel.log_ok(
                tr(
                    "Generated group '{name}' with {v} vertices and {f} faces."
                ).format(
                    name=name,
                    v=len(vertices),
                    f=added_count[0],
                )
            )
    except GenerationCancelled:
        if panel is not None:
            panel.finish_progress(reset_to_zero=True)
    except Exception as exc:
        if panel is not None:
            panel.finish_progress(reset_to_zero=True)
            panel.log_error(tr("Error: {e}").format(e=exc))
        QMessageBox.critical(
            window, title_tr, tr("Error: {e}").format(e=exc)
        )
