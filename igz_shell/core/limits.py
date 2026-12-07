# SPDX-License-Identifier: GPL-3.0-or-later
"""Parametric Shell — safety limits for generated shell geometry."""

MAX_TRIANGLES = 1_000_000
WARN_TRIANGLES = 300_000
MIN_STEPS = 8
MAX_STEPS = 720


def check_face_count(n_faces: int, warn: bool = True):
    if n_faces > MAX_TRIANGLES:
        raise ValueError(
            f"About {n_faces:,} faces exceed the safe limit of "
            f"{MAX_TRIANGLES:,}. Reduce turns, steps, or resolution."
        )
    if warn and n_faces > WARN_TRIANGLES:
        return "large"
    return None