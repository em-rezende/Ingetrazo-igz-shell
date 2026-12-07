# SPDX-License-Identifier: GPL-3.0-or-later
"""Parametric Shell — side panel widget (QWidget)."""

from __future__ import annotations

import datetime as _dt

from PySide6.QtCore import Qt, Signal, QSettings

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, QLabel,
    QPushButton, QToolButton, QLineEdit, QSpinBox, QDoubleSpinBox,
    QComboBox, QCheckBox, QTextEdit, QProgressBar, QMessageBox,
    QSizePolicy, QFrame, QMenu, QScrollArea,
)

from _igz_shell_core import tr, load_icon

_SETTINGS_PREFIX = "plugins/igz_shell/panel"

SHELL_PRESETS = [
    {
        "id": "nautilus_pompilius",
        "label": "Nautilus pompilius (Chambered Nautilus)",
        "curve_shape": "circular",
        "shape_s": 1.15,
        "expansion_w": 2.85,
        "position_d": 0.25,
        "translation_t": 0.05,
        "turns": 2.75,
        "spiral_steps": 120,
        "profile_steps": 28,
        "thickness": 0.06,
        "build_inner": True,
        "close_ends": True,
        "scale": 1.0,
    },
    {
        "id": "planorbis_planorbis",
        "label": "Planorbis planorbis (Ram's-horn Planispiral)",
        "curve_shape": "circular",
        "shape_s": 1.00,
        "expansion_w": 1.85,
        "position_d": 0.48,
        "translation_t": 0.00,
        "turns": 3.50,
        "spiral_steps": 144,
        "profile_steps": 24,
        "thickness": 0.05,
        "build_inner": True,
        "close_ends": True,
        "scale": 2.0,
    },
    {
        "id": "ammonite_evolute",
        "label": "Ammonoidea sp. (Evolute Ammonite)",
        "curve_shape": "circular",
        "shape_s": 1.05,
        "expansion_w": 2.10,
        "position_d": 0.62,
        "translation_t": 0.02,
        "turns": 3.25,
        "spiral_steps": 144,
        "profile_steps": 24,
        "thickness": 0.05,
        "build_inner": True,
        "close_ends": True,
        "scale": 1.5,
    },
    {
        "id": "spirula_spirula",
        "label": "Spirula spirula (Open Gyrocone Spiral)",
        "curve_shape": "circular",
        "shape_s": 1.00,
        "expansion_w": 2.15,
        "position_d": 0.72,
        "translation_t": 0.00,
        "turns": 2.75,
        "spiral_steps": 120,
        "profile_steps": 24,
        "thickness": 0.05,
        "build_inner": True,
        "close_ends": True,
        "scale": 2.0,
    },
    {
        "id": "helix_pomatia",
        "label": "Helix pomatia (Roman Garden Snail)",
        "curve_shape": "circular",
        "shape_s": 1.05,
        "expansion_w": 2.25,
        "position_d": 0.35,
        "translation_t": 1.65,
        "turns": 3.25,
        "spiral_steps": 132,
        "profile_steps": 24,
        "thickness": 0.05,
        "build_inner": True,
        "close_ends": True,
        "scale": 1.25,
    },
    {
        "id": "architectonica_perspectiva",
        "label": "Architectonica perspectiva (Clear Sundial)",
        "curve_shape": "elliptical",
        "shape_s": 1.35,
        "expansion_w": 1.95,
        "position_d": 0.42,
        "translation_t": 0.95,
        "turns": 4.25,
        "spiral_steps": 168,
        "profile_steps": 24,
        "thickness": 0.05,
        "build_inner": True,
        "close_ends": True,
        "scale": 1.0,
    },
    {
        "id": "turritella_communis",
        "label": "Turritella communis (Tower / Auger Shell)",
        "curve_shape": "circular",
        "shape_s": 1.00,
        "expansion_w": 1.45,
        "position_d": 0.38,
        "translation_t": 2.95,
        "turns": 6.50,
        "spiral_steps": 220,
        "profile_steps": 22,
        "thickness": 0.04,
        "build_inner": True,
        "close_ends": True,
        "scale": 1.5,
    },
    {
        "id": "epitonium_scalare",
        "label": "Epitonium scalare (Precious Wentletrap)",
        "curve_shape": "circular",
        "shape_s": 1.00,
        "expansion_w": 1.65,
        "position_d": 0.52,
        "translation_t": 2.45,
        "turns": 5.00,
        "spiral_steps": 180,
        "profile_steps": 24,
        "thickness": 0.05,
        "build_inner": True,
        "close_ends": True,
        "scale": 1.25,
    },
    {
        "id": "conus_marmoreus",
        "label": "Conus marmoreus (Marble Cone Shell)",
        "curve_shape": "elliptical",
        "shape_s": 1.55,
        "expansion_w": 3.10,
        "position_d": 0.25,
        "translation_t": 2.55,
        "turns": 3.50,
        "spiral_steps": 144,
        "profile_steps": 24,
        "thickness": 0.05,
        "build_inner": True,
        "close_ends": True,
        "scale": 0.25,
    },
    {
        "id": "buccinum_undatum",
        "label": "Buccinum undatum (Common Whelk)",
        "curve_shape": "elliptical",
        "shape_s": 1.25,
        "expansion_w": 2.15,
        "position_d": 0.36,
        "translation_t": 2.10,
        "turns": 4.00,
        "spiral_steps": 156,
        "profile_steps": 24,
        "thickness": 0.05,
        "build_inner": True,
        "close_ends": True,
        "scale": 0.70,
    },
    {
        "id": "cypraea_tigris",
        "label": "Cypraea tigris (Tiger Cowry)",
        "curve_shape": "elliptical",
        "shape_s": 1.75,
        "expansion_w": 2.55,
        "position_d": 0.18,
        "translation_t": 0.70,
        "turns": 1.75,
        "spiral_steps": 96,
        "profile_steps": 28,
        "thickness": 0.07,
        "build_inner": True,
        "close_ends": True,
        "scale": 3.0,
    },
    {
        "id": "patella_vulgata",
        "label": "Patella vulgata (Common Limpet)",
        "curve_shape": "elliptical",
        "shape_s": 1.25,
        "expansion_w": 4.50,
        "position_d": 0.15,
        "translation_t": 1.60,
        "turns": 0.65,
        "spiral_steps": 64,
        "profile_steps": 32,
        "thickness": 0.06,
        "build_inner": True,
        "close_ends": True,
        "scale": 6.0,
    },
    {
        "id": "vermicularia_spirata",
        "label": "Vermicularia spirata (Uncoiled Worm Snail)",
        "curve_shape": "circular",
        "shape_s": 1.00,
        "expansion_w": 1.55,
        "position_d": 0.65,
        "translation_t": 3.40,
        "turns": 3.50,
        "spiral_steps": 144,
        "profile_steps": 22,
        "thickness": 0.05,
        "build_inner": True,
        "close_ends": True,
        "scale": 3.0,
    },
    {
        "id": "dentalium_entalis",
        "label": "Dentalium entalis (Tusk Shell)",
        "curve_shape": "circular",
        "shape_s": 1.00,
        "expansion_w": 1.35,
        "position_d": 0.20,
        "translation_t": 2.60,
        "turns": 0.85,
        "spiral_steps": 80,
        "profile_steps": 24,
        "thickness": 0.08,
        "build_inner": True,
        "close_ends": True,
        "scale": 10.0,
    },
]


# ---------------------------------------------------------------------------
# Helpers de layout: permitem que os widgets encolham abaixo do seu
# minimumSizeHint natural (Qt respeita esse hint, o que impede o painel
# de se ajustar a larguras menores).
# ---------------------------------------------------------------------------

class _ShrinkSpinBox(QDoubleSpinBox):
    def minimumSizeHint(self):
        hint = super().minimumSizeHint()
        hint.setWidth(50)
        return hint


class _ShrinkSpinBoxInt(QSpinBox):
    def minimumSizeHint(self):
        hint = super().minimumSizeHint()
        hint.setWidth(50)
        return hint


class _ShrinkCoordSpin(QDoubleSpinBox):
    def minimumSizeHint(self):
        hint = super().minimumSizeHint()
        hint.setWidth(40)
        return hint


class _ElidedComboBox(QComboBox):
    def sizeHint(self):
        hint = super().sizeHint()
        hint.setWidth(140)
        return hint

    def minimumSizeHint(self):
        hint = super().minimumSizeHint()
        hint.setWidth(60)
        return hint


class _ShrinkWrapper(QWidget):
    """Deixa o conteúdo encolher abaixo do seu minimumSizeHint."""

    def minimumSizeHint(self):
        hint = super().minimumSizeHint()
        hint.setWidth(60)
        return hint


class _CollapsibleSection(QWidget):
    def __init__(self, title: str, parent=None, expanded: bool = True):
        super().__init__(parent)
        self._expanded = expanded

        self._toggle = QToolButton(self)
        self._toggle.setCheckable(True)
        self._toggle.setChecked(expanded)
        self._toggle.setArrowType(Qt.DownArrow if expanded else Qt.RightArrow)
        self._toggle.setAutoRaise(True)
        self._toggle.setText(title)
        self._toggle.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
        self._toggle.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self._toggle.clicked.connect(self._on_toggle)

        self._body = QWidget(self)
        self._body_layout = QVBoxLayout(self._body)
        self._body_layout.setContentsMargins(4, 4, 4, 4)
        self._body_layout.setSpacing(4)
        self._body.setVisible(expanded)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)
        outer.addWidget(self._toggle)
        outer.addWidget(self._body)

    def _on_toggle(self, checked: bool):
        self._expanded = checked
        self._body.setVisible(checked)
        self._toggle.setArrowType(Qt.DownArrow if checked else Qt.RightArrow)

    def body_layout(self) -> QVBoxLayout:
        return self._body_layout

    def is_expanded(self) -> bool:
        return self._expanded


def _make_coord_spin(parent, default: float = 0.0) -> QDoubleSpinBox:
    sp = _ShrinkCoordSpin(parent)
    sp.setRange(-100_000.0, 100_000.0)
    sp.setDecimals(2)
    sp.setSingleStep(1.0)
    sp.setValue(default)
    sp.setMinimumWidth(0)
    sp.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
    return sp


def _make_compact_spin(parent, is_int: bool = False) -> QWidget:
    if is_int:
        sp = _ShrinkSpinBoxInt(parent)
    else:
        sp = _ShrinkSpinBox(parent)
    sp.setMinimumWidth(0)
    sp.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
    return sp


class IgzShellPanel(QWidget):
    """Side panel for parametric shell generation."""

    executar_requisitado = Signal(dict)
    carregar_selecao_requisitado = Signal()

    def __init__(self, app, parent=None):
        super().__init__(parent)
        self._app = app
        self._window = parent
        self._settings = QSettings()
        self._cancel_requested = False

        self.setObjectName("IgzShellPanel")
        self.setWindowTitle(tr("Parametric Shell"))
        self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Preferred)

        self._build_ui()
        self._wire_signals()
        self._restore_state()
        self._sync_inner_wall_controls()
        self._sync_smooth_controls()

        self.log_info(tr("Panel ready."))

    def _build_ui(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        self.scroll_area = QScrollArea(self)
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QFrame.NoFrame)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.scroll_area.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        outer.addWidget(self.scroll_area)

        inner = QWidget(self.scroll_area)
        content = _ShrinkWrapper(self.scroll_area)
        wrap_lay = QVBoxLayout(content)
        wrap_lay.setContentsMargins(0, 0, 0, 0)
        wrap_lay.setSpacing(0)
        wrap_lay.addWidget(inner)
        self.scroll_area.setWidget(content)

        root = QVBoxLayout(inner)
        root.setContentsMargins(8, 8, 8, 8)
        root.setSpacing(8)

         # --- Presets pulldown bar ---
        preset_row = QHBoxLayout()
        preset_row.setSpacing(6)
        preset_row.addWidget(QLabel(tr("Presets:"), inner))

        self.cb_presets = _ElidedComboBox(inner)
        self.cb_presets.setToolTip(
            tr("Choose a natural shell preset based on scientific morphology.")
        )
        self.cb_presets.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.cb_presets.setMinimumWidth(0)
        self.cb_presets.setSizeAdjustPolicy(
            QComboBox.AdjustToMinimumContentsLengthWithIcon
        )
        self.cb_presets.setMinimumContentsLength(10)
        self.cb_presets.addItem(tr("Select Shell Preset"), None)
        for _preset in SHELL_PRESETS:
            self.cb_presets.addItem(tr(_preset["label"]), _preset)
        preset_row.addWidget(self.cb_presets, 1)

        root.addLayout(preset_row)

        # --- Section: Shell Parameters ---
        sec_params = _CollapsibleSection(tr("Shell Parameters"), inner)
        form = QFormLayout()
        form.setLabelAlignment(Qt.AlignRight)
        form.setFieldGrowthPolicy(QFormLayout.AllNonFixedFieldsGrow)
        form.setContentsMargins(4, 4, 4, 4)
        form.setSpacing(6)

        self.ed_nome = QLineEdit(inner)
        self.ed_nome.setPlaceholderText(tr("Shell object name"))
        self.ed_nome.setClearButtonEnabled(True)
        self.ed_nome.setText("ParametricShell")
        self.ed_nome.setMinimumWidth(0)
        form.addRow(tr("Name:"), self.ed_nome)

        self.cb_axis = QComboBox(inner)
        self.cb_axis.addItem(tr("Z Axis"), "Z")
        self.cb_axis.addItem(tr("X Axis"), "X")
        self.cb_axis.addItem(tr("Y Axis"), "Y")
        self.cb_axis.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        form.addRow(tr("Coiling Axis:"), self.cb_axis)

        self.cb_direction = QComboBox(inner)
        self.cb_direction.addItem(tr("Counter-clockwise"), "ccw")
        self.cb_direction.addItem(tr("Clockwise"), "cw")
        self.cb_direction.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        form.addRow(tr("Coiling Direction:"), self.cb_direction)

        self.cb_curve_shape = QComboBox(inner)
        self.cb_curve_shape.addItem(tr("Circular"), "circular")
        self.cb_curve_shape.addItem(tr("Elliptical"), "elliptical")
        self.cb_curve_shape.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        form.addRow(tr("Generating Curve (S):"), self.cb_curve_shape)

        self.sp_shape_ratio = _make_compact_spin(inner, is_int=False)
        self.sp_shape_ratio.setRange(0.10, 10.00)
        self.sp_shape_ratio.setDecimals(2)
        self.sp_shape_ratio.setSingleStep(0.05)
        self.sp_shape_ratio.setValue(1.35)
        form.addRow(tr("Shape Ratio (S):"), self.sp_shape_ratio)

        self.sp_expansion_w = _make_compact_spin(inner, is_int=False)
        self.sp_expansion_w.setRange(1.01, 25.00)
        self.sp_expansion_w.setDecimals(2)
        self.sp_expansion_w.setSingleStep(0.10)
        self.sp_expansion_w.setValue(2.20)
        form.addRow(tr("Expansion Rate (W):"), self.sp_expansion_w)

        self.sp_position_d = _make_compact_spin(inner, is_int=False)
        self.sp_position_d.setRange(0.00, 5.00)
        self.sp_position_d.setDecimals(2)
        self.sp_position_d.setSingleStep(0.05)
        self.sp_position_d.setValue(0.35)
        form.addRow(tr("Whorl Position (D):"), self.sp_position_d)

        self.sp_translation_t = _make_compact_spin(inner, is_int=False)
        self.sp_translation_t.setRange(-20.00, 50.00)
        self.sp_translation_t.setDecimals(2)
        self.sp_translation_t.setSingleStep(0.10)
        self.sp_translation_t.setValue(1.40)
        form.addRow(tr("Translation Rate (T):"), self.sp_translation_t)

        self.sp_turns = _make_compact_spin(inner, is_int=False)
        self.sp_turns.setRange(0.25, 12.00)
        self.sp_turns.setDecimals(2)
        self.sp_turns.setSingleStep(0.25)
        self.sp_turns.setValue(2.50)
        form.addRow(tr("Turns:"), self.sp_turns)

        self.sp_scale = _make_compact_spin(inner, is_int=False)
        self.sp_scale.setRange(0.01, 100.00)
        self.sp_scale.setDecimals(2)
        self.sp_scale.setSingleStep(0.25)
        self.sp_scale.setValue(1.00)
        form.addRow(tr("Scale:"), self.sp_scale)

        origin_widget = QWidget(inner)
        origin_row = QHBoxLayout(origin_widget)
        origin_row.setContentsMargins(0, 0, 0, 0)
        origin_row.setSpacing(4)
        self.sp_origin_x = _make_coord_spin(origin_widget, 0.0)
        self.sp_origin_y = _make_coord_spin(origin_widget, 0.0)
        self.sp_origin_z = _make_coord_spin(origin_widget, 0.0)
        origin_row.addWidget(QLabel("X:", origin_widget))
        origin_row.addWidget(self.sp_origin_x, 1)
        origin_row.addWidget(QLabel("Y:", origin_widget))
        origin_row.addWidget(self.sp_origin_y, 1)
        origin_row.addWidget(QLabel("Z:", origin_widget))
        origin_row.addWidget(self.sp_origin_z, 1)
        form.addRow(tr("Origin:"), origin_widget)

        self.sp_spiral_steps = _make_compact_spin(inner, is_int=True)
        self.sp_spiral_steps.setRange(8, 720)
        self.sp_spiral_steps.setSingleStep(8)
        self.sp_spiral_steps.setValue(96)
        form.addRow(tr("Spiral Segments:"), self.sp_spiral_steps)

        self.sp_profile_steps = _make_compact_spin(inner, is_int=True)
        self.sp_profile_steps.setRange(6, 180)
        self.sp_profile_steps.setSingleStep(2)
        self.sp_profile_steps.setValue(24)
        form.addRow(tr("Profile Segments:"), self.sp_profile_steps)

        self.sp_thickness = _make_compact_spin(inner, is_int=False)
        self.sp_thickness.setRange(0.00, 100.00)
        self.sp_thickness.setDecimals(3)
        self.sp_thickness.setSingleStep(0.05)
        self.sp_thickness.setValue(0.05)
        form.addRow(tr("Wall Thickness:"), self.sp_thickness)

        inner_row = QHBoxLayout()
        inner_row.setSpacing(8)
        self.ck_build_inner = QCheckBox(tr("Build inner wall"), inner)
        self.ck_build_inner.setChecked(True)
        inner_row.addWidget(self.ck_build_inner)

        self.ck_close_ends = QCheckBox(tr("Close aperture & apex"), inner)
        self.ck_close_ends.setChecked(True)
        inner_row.addWidget(self.ck_close_ends)
        form.addRow("", inner_row)

        smooth_row = QHBoxLayout()
        smooth_row.setSpacing(6)
        self.ck_smooth_edges = QCheckBox(tr("Smooth edges"), inner)
        self.ck_smooth_edges.setChecked(True)
        smooth_row.addWidget(self.ck_smooth_edges)

        self.sp_smooth_angle = _make_compact_spin(inner, is_int=False)
        self.sp_smooth_angle.setRange(0.0, 180.0)
        self.sp_smooth_angle.setDecimals(1)
        self.sp_smooth_angle.setSingleStep(1.0)
        self.sp_smooth_angle.setValue(30.0)
        self.sp_smooth_angle.setSuffix("°")
        smooth_row.addWidget(self.sp_smooth_angle, 1)
        form.addRow("", smooth_row)

        sec_params.body_layout().addLayout(form)
        root.addWidget(sec_params)

        # --- Section: Actions ---
        sec_actions = _CollapsibleSection(tr("Actions"), inner)

        row_actions = QHBoxLayout()
        row_actions.setSpacing(6)

        self.btn_executar = QPushButton(
            load_icon("igz_shell", self._window),
            tr("Generate"),
            inner,
        )
        self.btn_executar.setDefault(True)
        self.btn_executar.setMinimumWidth(0)
        self.btn_executar.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        row_actions.addWidget(self.btn_executar)

        self.btn_limpar = QPushButton(tr("Reset"), inner)
        self.btn_limpar.setMinimumWidth(0)
        self.btn_limpar.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        row_actions.addWidget(self.btn_limpar)

        self.btn_cancelar = QPushButton(tr("Cancel"), inner)
        self.btn_cancelar.setEnabled(False)
        self.btn_cancelar.setMinimumWidth(0)
        self.btn_cancelar.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        row_actions.addWidget(self.btn_cancelar)

        sec_actions.body_layout().addLayout(row_actions)
        root.addWidget(sec_actions)

        # --- Section: Log ---
        sec_log = _CollapsibleSection(tr("Log"), inner)

        self.txt_log = QTextEdit(inner)
        self.txt_log.setReadOnly(True)
        self.txt_log.setPlaceholderText(
            tr("Plugin messages will appear here.")
        )
        self.txt_log.setMinimumHeight(72)
        self.txt_log.setMaximumHeight(160)
        self.txt_log.setMinimumWidth(0)
        sec_log.body_layout().addWidget(self.txt_log)

        row_log = QHBoxLayout()
        row_log.setContentsMargins(0, 2, 0, 0)
        row_log.addStretch(1)

        self.btn_limpar_log = QPushButton(tr("Clear Log"), inner)
        self.btn_limpar_log.setMinimumWidth(0)
        row_log.addWidget(self.btn_limpar_log)

        sec_log.body_layout().addLayout(row_log)
        root.addWidget(sec_log)

        # --- Progress bar ---
        self.progress = QProgressBar(inner)
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.progress.setTextVisible(True)
        self.progress.setMinimumWidth(0)
        root.addWidget(self.progress)

        root.addStretch(1)

        self._sections = {
            "params": sec_params,
            "actions": sec_actions,
            "log": sec_log,
        }

    def _sync_inner_wall_controls(self):
        """Disable and uncheck close_ends when inner wall generation is off."""
        has_inner = self.ck_build_inner.isChecked()
        if not has_inner:
            self.ck_close_ends.setChecked(False)
            self.ck_close_ends.setEnabled(False)
        else:
            self.ck_close_ends.setEnabled(True)

    def _on_build_inner_toggled(self, _checked: bool):
        self._sync_inner_wall_controls()
        self._save_state()

    def _sync_smooth_controls(self):
        """Enable angle spinbox only when smooth edges is checked."""
        self.sp_smooth_angle.setEnabled(self.ck_smooth_edges.isChecked())

    def _on_smooth_edges_toggled(self, _checked: bool):
        self._sync_smooth_controls()
        self._save_state()

    def _on_preset_changed(self, index: int):
        """Aplica o preset selecionado no QComboBox (índice 0 = placeholder)."""
        if index <= 0:
            return
        preset = self.cb_presets.itemData(index)
        if isinstance(preset, dict):
            self.apply_preset(preset)

    def apply_preset(self, preset: dict):
        """Apply a shell preset to the form controls and save state."""
        shape_idx = 1 if preset.get("curve_shape") == "elliptical" else 0
        scale_val = float(preset.get("scale", 1.0))
        build_inner = bool(preset.get("build_inner", True))

        self.cb_curve_shape.setCurrentIndex(shape_idx)
        self.sp_shape_ratio.setValue(float(preset.get("shape_s", 1.35)))
        self.sp_expansion_w.setValue(float(preset.get("expansion_w", 2.20)))
        self.sp_position_d.setValue(float(preset.get("position_d", 0.35)))
        self.sp_translation_t.setValue(float(preset.get("translation_t", 1.40)))
        self.sp_turns.setValue(float(preset.get("turns", 2.50)))
        self.sp_scale.setValue(scale_val)
        self.sp_spiral_steps.setValue(int(preset.get("spiral_steps", 96)))
        self.sp_profile_steps.setValue(int(preset.get("profile_steps", 24)))
        self.sp_thickness.setValue(float(preset.get("thickness", 0.05)))
        self.ck_build_inner.setChecked(build_inner)
        self._sync_inner_wall_controls()
        if build_inner:
            self.ck_close_ends.setChecked(bool(preset.get("close_ends", True)))

        short_name = preset["id"].split("_")[0].capitalize()
        self.ed_nome.setText(f"Shell_{short_name}")

        label_tr = tr(preset["label"])

        idx = self.cb_presets.findData(preset)
        if idx >= 0:
            self.cb_presets.blockSignals(True)
            self.cb_presets.setCurrentIndex(idx)
            self.cb_presets.blockSignals(False)

        self._save_state()
        self.log_info(
            tr("Applied preset: {preset} (scale={scale}x)").format(
                preset=label_tr, scale=scale_val
            )
        )

    def load_from_params(self, params: dict, source_name: str = ""):
        """Populate panel fields from stored shell parameters."""
        if not isinstance(params, dict):
            return

        if params.get("name"):
            self.ed_nome.setText(str(params["name"]))

        axis = str(params.get("axis", "Z")).upper()
        axis_idx = self.cb_axis.findData(axis)
        if axis_idx >= 0:
            self.cb_axis.setCurrentIndex(axis_idx)

        direction = str(params.get("direction", "ccw")).lower()
        dir_idx = self.cb_direction.findData(direction)
        if dir_idx >= 0:
            self.cb_direction.setCurrentIndex(dir_idx)

        shape = str(params.get("curve_shape", "circular")).lower()
        shape_idx = self.cb_curve_shape.findData(shape)
        if shape_idx >= 0:
            self.cb_curve_shape.setCurrentIndex(shape_idx)

        self.sp_shape_ratio.setValue(float(params.get("shape_s", 1.35)))
        self.sp_expansion_w.setValue(float(params.get("expansion_w", 2.20)))
        self.sp_position_d.setValue(float(params.get("position_d", 0.35)))
        self.sp_translation_t.setValue(float(params.get("translation_t", 1.40)))
        self.sp_turns.setValue(float(params.get("turns", 2.50)))
        self.sp_scale.setValue(float(params.get("scale", 1.00)))

        origin = params.get("origin") or (0.0, 0.0, 0.0)
        if len(origin) >= 3:
            self.sp_origin_x.setValue(float(origin[0]))
            self.sp_origin_y.setValue(float(origin[1]))
            self.sp_origin_z.setValue(float(origin[2]))

        self.sp_spiral_steps.setValue(int(params.get("spiral_steps", 96)))
        self.sp_profile_steps.setValue(int(params.get("profile_steps", 24)))
        self.sp_thickness.setValue(float(params.get("thickness", 0.05)))

        build_inner = bool(params.get("build_inner", True))
        self.ck_build_inner.setChecked(build_inner)
        self._sync_inner_wall_controls()
        if build_inner:
            self.ck_close_ends.setChecked(bool(params.get("close_ends", True)))

        smooth_edges = bool(params.get("smooth_edges", True))
        self.ck_smooth_edges.setChecked(smooth_edges)
        self.sp_smooth_angle.setValue(float(params.get("smooth_angle", 30.0)))
        self._sync_smooth_controls()

        self._save_state()
        if source_name:
            self.log_info(
                tr("Loaded parameters from selected group '{name}'.").format(
                    name=source_name
                )
            )


    def _wire_signals(self):
        self.cb_presets.currentIndexChanged.connect(self._on_preset_changed)
        self.btn_executar.clicked.connect(self._on_executar)
        self.btn_limpar.clicked.connect(self._on_limpar)
        self.btn_limpar_log.clicked.connect(self.txt_log.clear)
        self.btn_cancelar.clicked.connect(self._on_cancelar)
        self.ck_build_inner.toggled.connect(self._on_build_inner_toggled)
        self.ck_smooth_edges.toggled.connect(self._on_smooth_edges_toggled)

        for widget in (
            self.ed_nome,
            self.cb_axis,
            self.cb_direction,
            self.cb_curve_shape,
            self.sp_shape_ratio,
            self.sp_expansion_w,
            self.sp_position_d,
            self.sp_translation_t,
            self.sp_turns,
            self.sp_scale,
            self.sp_origin_x,
            self.sp_origin_y,
            self.sp_origin_z,
            self.sp_spiral_steps,
            self.sp_profile_steps,
            self.sp_thickness,
            self.ck_close_ends,
            self.sp_smooth_angle,
        ):
            if isinstance(widget, QLineEdit):
                widget.textChanged.connect(self._save_state)
            elif isinstance(widget, QComboBox):
                widget.currentIndexChanged.connect(self._save_state)
            elif isinstance(widget, (QSpinBox, QDoubleSpinBox)):
                widget.valueChanged.connect(self._save_state)
            elif isinstance(widget, QCheckBox):
                widget.toggled.connect(self._save_state)

        for _key, sec in self._sections.items():
            sec._toggle.clicked.connect(lambda _c=False: self._save_state())

    def log(self, level: str, message: str):
        colors = {
            "info": "#6aa9ff",
            "ok": "#3fbf72",
            "warn": "#d9a441",
            "error": "#d9534f",
        }
        stamp = _dt.datetime.now().strftime("%H:%M:%S")
        color = colors.get(level, colors["info"])
        self.txt_log.append(
            f'<span style="color:#888">[{stamp}]</span> '
            f'<span style="color:{color}">[{level}]</span> {message}'
        )

    def log_info(self, msg):
        self.log("info", msg)

    def log_ok(self, msg):
        self.log("ok", msg)

    def log_warn(self, msg):
        self.log("warn", msg)

    def log_error(self, msg):
        self.log("error", msg)

    def begin_progress(self, maximum: int = 100):
        self._cancel_requested = False
        self.btn_cancelar.setEnabled(True)
        self.btn_executar.setEnabled(False)
        self.progress.setRange(0, max(1, maximum))
        self.progress.setValue(0)

    def update_progress(self, value: int, maximum: int = 100):
        self.progress.setRange(0, max(1, maximum))
        self.progress.setValue(max(0, min(value, maximum)))

    def finish_progress(self, reset_to_zero: bool = True):
        self.btn_cancelar.setEnabled(False)
        self.btn_executar.setEnabled(True)
        self._cancel_requested = False
        if reset_to_zero:
            self.progress.setRange(0, 100)
            self.progress.setValue(0)
        else:
            self.progress.setRange(0, 100)
            self.progress.setValue(100)

    def is_cancelled(self) -> bool:
        return self._cancel_requested

    def set_progress(self, value: int, total: int = 100):
        if total <= 0:
            self.progress.setRange(0, 0)
            return
        self.progress.setRange(0, total)
        self.progress.setValue(value)
        if value >= total:
            self.finish_progress(reset_to_zero=True)

    def parametros(self) -> dict:
        build_inner = bool(self.ck_build_inner.isChecked())
        close_ends = bool(self.ck_close_ends.isChecked()) if build_inner else False
        return {
            "name": self.ed_nome.text().strip() or "ParametricShell",
            "axis": self.cb_axis.currentData() or "Z",
            "direction": self.cb_direction.currentData() or "ccw",
            "curve_shape": self.cb_curve_shape.currentData(),
            "shape_s": float(self.sp_shape_ratio.value()),
            "expansion_w": float(self.sp_expansion_w.value()),
            "position_d": float(self.sp_position_d.value()),
            "translation_t": float(self.sp_translation_t.value()),
            "turns": float(self.sp_turns.value()),
            "scale": float(self.sp_scale.value()),
            "origin": (
                float(self.sp_origin_x.value()),
                float(self.sp_origin_y.value()),
                float(self.sp_origin_z.value()),
            ),
            "spiral_steps": int(self.sp_spiral_steps.value()),
            "profile_steps": int(self.sp_profile_steps.value()),
            "thickness": float(self.sp_thickness.value()),
            "build_inner": build_inner,
            "close_ends": close_ends,
            "smooth_edges": bool(self.ck_smooth_edges.isChecked()),
            "smooth_angle": float(self.sp_smooth_angle.value()),
        }

    def _on_executar(self):
        params = self.parametros()
        errors = []
        if not params["name"]:
            errors.append(tr("Please enter a name."))
        if params["expansion_w"] <= 1.0:
            errors.append(tr("Expansion rate (W) must be greater than 1.0."))
        if params["turns"] <= 0.0:
            errors.append(tr("Turns must be greater than 0."))
        if params["scale"] <= 0.0:
            errors.append(tr("Scale must be greater than 0."))
        if errors:
            self.ed_nome.setFocus()
            self.log_warn("; ".join(errors))
            return

        self.log_info(
            tr(
                "Generating shell '{name}' on {axis} axis (S={s}, W={w}, D={d}, T={t}, scale={scale}x)..."
            ).format(
                name=params["name"],
                axis=params["axis"],
                s=params["shape_s"],
                w=params["expansion_w"],
                d=params["position_d"],
                t=params["translation_t"],
                scale=params["scale"],
            )
        )
        self.begin_progress(100)
        self.executar_requisitado.emit(params)

    def _on_limpar(self):
        self.ed_nome.setText("ParametricShell")
        self.cb_axis.setCurrentIndex(0)
        self.cb_direction.setCurrentIndex(0)
        self.cb_curve_shape.setCurrentIndex(0)
        self.sp_shape_ratio.setValue(1.35)
        self.sp_expansion_w.setValue(2.20)
        self.sp_position_d.setValue(0.35)
        self.sp_translation_t.setValue(1.40)
        self.sp_turns.setValue(2.50)
        self.sp_scale.setValue(1.00)
        self.sp_origin_x.setValue(0.0)
        self.sp_origin_y.setValue(0.0)
        self.sp_origin_z.setValue(0.0)
        self.sp_spiral_steps.setValue(96)
        self.sp_profile_steps.setValue(24)
        self.sp_thickness.setValue(0.05)
        self.ck_build_inner.setChecked(True)
        self._sync_inner_wall_controls()
        self.ck_close_ends.setChecked(True)
        self.ck_smooth_edges.setChecked(True)
        self.sp_smooth_angle.setValue(30.0)
        self._sync_smooth_controls()
        self.cb_presets.blockSignals(True)
        self.cb_presets.setCurrentIndex(0)
        self.cb_presets.blockSignals(False)
        self.finish_progress(reset_to_zero=True)
        self.log_info(tr("Form reset."))

    def _on_cancelar(self):
        self._cancel_requested = True
        self.finish_progress(reset_to_zero=True)
        self.log_warn(tr("Cancelled by user."))

    def _restore_defaults(self):
        self._on_limpar()
        self._save_state()
        self.log_info(tr("Defaults restored."))

    def _show_about(self):
        QMessageBox.information(
            self._window,
            tr("Parametric Shell"),
            tr(
                "Generates parametric 3D shells using a logarithmic spiral "
                "model (S: generating curve shape, W: expansion rate, "
                "D: whorl position, T: translation rate) along X, Y, or Z."
            ),
        )

    def _restore_state(self):
        s = self._settings
        self.ed_nome.setText(
            s.value(f"{_SETTINGS_PREFIX}/name", "ParametricShell", type=str)
        )
        axis_idx = s.value(f"{_SETTINGS_PREFIX}/axis_idx", 0, type=int)
        if 0 <= axis_idx < self.cb_axis.count():
            self.cb_axis.setCurrentIndex(axis_idx)
        dir_idx = s.value(f"{_SETTINGS_PREFIX}/direction_idx", 0, type=int)
        if 0 <= dir_idx < self.cb_direction.count():
            self.cb_direction.setCurrentIndex(dir_idx)
        idx = s.value(f"{_SETTINGS_PREFIX}/curve_shape_idx", 0, type=int)
        if 0 <= idx < self.cb_curve_shape.count():
            self.cb_curve_shape.setCurrentIndex(idx)
        self.sp_shape_ratio.setValue(
            s.value(f"{_SETTINGS_PREFIX}/shape_s", 1.35, type=float)
        )
        self.sp_expansion_w.setValue(
            s.value(f"{_SETTINGS_PREFIX}/expansion_w", 2.20, type=float)
        )
        self.sp_position_d.setValue(
            s.value(f"{_SETTINGS_PREFIX}/position_d", 0.35, type=float)
        )
        self.sp_translation_t.setValue(
            s.value(f"{_SETTINGS_PREFIX}/translation_t", 1.40, type=float)
        )
        self.sp_turns.setValue(
            s.value(f"{_SETTINGS_PREFIX}/turns", 2.50, type=float)
        )
        self.sp_scale.setValue(
            s.value(f"{_SETTINGS_PREFIX}/scale", 1.00, type=float)
        )
        self.sp_origin_x.setValue(
            s.value(f"{_SETTINGS_PREFIX}/origin_x", 0.0, type=float)
        )
        self.sp_origin_y.setValue(
            s.value(f"{_SETTINGS_PREFIX}/origin_y", 0.0, type=float)
        )
        self.sp_origin_z.setValue(
            s.value(f"{_SETTINGS_PREFIX}/origin_z", 0.0, type=float)
        )
        self.sp_spiral_steps.setValue(
            s.value(f"{_SETTINGS_PREFIX}/spiral_steps", 96, type=int)
        )
        self.sp_profile_steps.setValue(
            s.value(f"{_SETTINGS_PREFIX}/profile_steps", 24, type=int)
        )
        self.sp_thickness.setValue(
            s.value(f"{_SETTINGS_PREFIX}/thickness", 0.05, type=float)
        )
        build_inner = s.value(f"{_SETTINGS_PREFIX}/build_inner", True, type=bool)
        self.ck_build_inner.setChecked(build_inner)
        self._sync_inner_wall_controls()
        if build_inner:
            self.ck_close_ends.setChecked(
                s.value(f"{_SETTINGS_PREFIX}/close_ends", True, type=bool)
            )
        self.ck_smooth_edges.setChecked(
            s.value(f"{_SETTINGS_PREFIX}/smooth_edges", True, type=bool)
        )
        self.sp_smooth_angle.setValue(
            s.value(f"{_SETTINGS_PREFIX}/smooth_angle", 30.0, type=float)
        )
        self._sync_smooth_controls()
        for key, sec in self._sections.items():
            expanded = s.value(
                f"{_SETTINGS_PREFIX}/sec_{key}_expanded", True, type=bool
            )
            if expanded != sec.is_expanded():
                sec._toggle.setChecked(expanded)
                sec._on_toggle(expanded)

    def _save_state(self):
        s = self._settings
        s.setValue(f"{_SETTINGS_PREFIX}/name", self.ed_nome.text())
        s.setValue(f"{_SETTINGS_PREFIX}/axis_idx", self.cb_axis.currentIndex())
        s.setValue(
            f"{_SETTINGS_PREFIX}/direction_idx",
            self.cb_direction.currentIndex(),
        )
        s.setValue(
            f"{_SETTINGS_PREFIX}/curve_shape_idx",
            self.cb_curve_shape.currentIndex(),
        )
        s.setValue(f"{_SETTINGS_PREFIX}/shape_s", self.sp_shape_ratio.value())
        s.setValue(
            f"{_SETTINGS_PREFIX}/expansion_w", self.sp_expansion_w.value()
        )
        s.setValue(f"{_SETTINGS_PREFIX}/position_d", self.sp_position_d.value())
        s.setValue(
            f"{_SETTINGS_PREFIX}/translation_t", self.sp_translation_t.value()
        )
        s.setValue(f"{_SETTINGS_PREFIX}/turns", self.sp_turns.value())
        s.setValue(f"{_SETTINGS_PREFIX}/scale", self.sp_scale.value())
        s.setValue(f"{_SETTINGS_PREFIX}/origin_x", self.sp_origin_x.value())
        s.setValue(f"{_SETTINGS_PREFIX}/origin_y", self.sp_origin_y.value())
        s.setValue(f"{_SETTINGS_PREFIX}/origin_z", self.sp_origin_z.value())
        s.setValue(
            f"{_SETTINGS_PREFIX}/spiral_steps", self.sp_spiral_steps.value()
        )
        s.setValue(
            f"{_SETTINGS_PREFIX}/profile_steps", self.sp_profile_steps.value()
        )
        s.setValue(f"{_SETTINGS_PREFIX}/thickness", self.sp_thickness.value())
        s.setValue(
            f"{_SETTINGS_PREFIX}/build_inner", self.ck_build_inner.isChecked()
        )
        s.setValue(
            f"{_SETTINGS_PREFIX}/close_ends", self.ck_close_ends.isChecked()
        )
        s.setValue(
            f"{_SETTINGS_PREFIX}/smooth_edges", self.ck_smooth_edges.isChecked()
        )
        s.setValue(
            f"{_SETTINGS_PREFIX}/smooth_angle", float(self.sp_smooth_angle.value())
        )
        for key, sec in self._sections.items():
            s.setValue(
                f"{_SETTINGS_PREFIX}/sec_{key}_expanded", sec.is_expanded()
            )


def make_panel(app, window):
    """Return the QWidget content for app.add_panel()."""
    return IgzShellPanel(app, window)
