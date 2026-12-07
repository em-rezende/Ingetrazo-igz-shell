# SPDX-License-Identifier: GPL-3.0-or-later
"""Parametric Shell — entry point for IngeTrazo."""

from __future__ import annotations

import importlib.util
import os
import sys
import types

from PySide6.QtCore import Qt, QEvent, QSettings
from PySide6.QtGui import QAction
from PySide6.QtWidgets import QMessageBox, QToolBar, QTabBar

_HERE = os.path.dirname(os.path.abspath(__file__))

KEY = "igz_shell"
TITLE = "Parametric Shell"
VERSION = "1.0.0"

TOOLBAR_OBJECT_NAME = f"{KEY}_toolbar"

SETTINGS_KEY_POS = f"plugins/{KEY}/toolbar_pos"
SETTINGS_KEY_VISIBLE = f"plugins/{KEY}/toolbar_visible"
SETTINGS_KEY_PLACED = f"plugins/{KEY}/toolbar_placed"


def _load_package(pkg_name: str, folder: str):
    if pkg_name in sys.modules:
        return sys.modules[pkg_name]

    stub = types.ModuleType(pkg_name)
    stub.__path__ = [os.path.join(_HERE, folder)]
    sys.modules[pkg_name] = stub

    init_path = os.path.join(_HERE, folder, "__init__.py")
    if os.path.isfile(init_path):
        spec = importlib.util.spec_from_file_location(pkg_name, init_path)
        pkg = importlib.util.module_from_spec(spec)
        pkg.__path__ = stub.__path__
        sys.modules[pkg_name] = pkg
        spec.loader.exec_module(pkg)
        return pkg

    return stub


_load_package("_igz_shell_core", "core")

from _igz_shell_core import tr, load_icon          # noqa: E402
from _igz_shell_core.panel import make_panel      # noqa: E402
from _igz_shell_core.igz_shell import (           # noqa: E402
    run as run_shell,
    load_selected_group_params,
)


def _make_theme_watch_class():
    from PySide6.QtCore import QObject

    class _ThemeWatch(QObject):
        def __init__(self, actions, refresh):
            super().__init__()
            self._actions = actions
            self._refresh = refresh

        def eventFilter(self, obj, event):  # noqa: N802
            if event.type() in (
                QEvent.PaletteChange,
                QEvent.ApplicationPaletteChange,
                QEvent.StyleChange,
            ):
                try:
                    self._refresh(self._actions)
                except Exception:
                    pass
            return False

    return _ThemeWatch


def _refresh_icons(window, actions):
    for action, icon_name in actions:
        try:
            action.setIcon(load_icon(icon_name, window))
        except Exception:
            pass


def _area_name(area):
    if area == Qt.LeftToolBarArea:
        return "left"
    if area == Qt.RightToolBarArea:
        return "right"
    if area == Qt.BottomToolBarArea:
        return "bottom"
    return "top"


def _area_from_name(name):
    return {
        "left": Qt.LeftToolBarArea,
        "right": Qt.RightToolBarArea,
        "bottom": Qt.BottomToolBarArea,
    }.get(name, Qt.TopToolBarArea)


def _place_toolbar(window, toolbar):
    try:
        st = QSettings()
        pos = st.value(SETTINGS_KEY_POS, "top", type=str)
        visible = st.value(SETTINGS_KEY_VISIBLE, True, type=bool)
        add_toolbar = getattr(window, "addToolBar", None)
        if callable(add_toolbar):
            add_toolbar(_area_from_name(pos), toolbar)
        toolbar.setVisible(visible)
        st.setValue(SETTINGS_KEY_PLACED, True)
        _install_position_saver(window, toolbar, st)
    except Exception:
        add_toolbar = getattr(window, "addToolBar", None)
        if callable(add_toolbar):
            add_toolbar(Qt.TopToolBarArea, toolbar)


def _install_position_saver(window, toolbar, settings):
    from PySide6.QtCore import QObject

    class _PositionSaver(QObject):
        def __init__(self):
            super().__init__(toolbar)
            self._prev_area = window.toolBarArea(toolbar)
            self._prev_visible = toolbar.isVisible()

        def eventFilter(self, obj, event):  # noqa: N802
            try:
                if event.type() == QEvent.Move:
                    area = window.toolBarArea(toolbar)
                    if area != self._prev_area:
                        self._prev_area = area
                        settings.setValue(SETTINGS_KEY_POS, _area_name(area))
                elif event.type() == QEvent.Hide:
                    if self._prev_visible:
                        self._prev_visible = False
                        settings.setValue(SETTINGS_KEY_VISIBLE, False)
                elif event.type() == QEvent.Show:
                    if not self._prev_visible:
                        self._prev_visible = True
                        settings.setValue(SETTINGS_KEY_VISIBLE, True)
            except Exception:
                pass
            return False

    saver = _PositionSaver()
    toolbar.installEventFilter(saver)
    toolbar._igz_shell_saver = saver


_PANEL_DOCK = None


def _bring_dock_to_front(window, dock):
    if dock is None:
        return
    try:
        siblings = dock.tabifiedDockWidgets()
    except Exception:
        siblings = []
    try:
        for sib in siblings:
            sib.lower()
    except Exception:
        pass
    try:
        dock.setVisible(True)
    except Exception:
        pass
    try:
        dock.raise_()
    except Exception:
        pass

    if siblings:
        try:
            title = dock.windowTitle()
            for tb in window.findChildren(QTabBar):
                for i in range(tb.count()):
                    if tb.tabText(i) == title:
                        tb.setCurrentIndex(i)
                        return
        except Exception:
            pass


def _dock_is_front(dock):
    if dock is None:
        return False
    try:
        if not dock.isVisible():
            return False
    except Exception:
        return False
    try:
        siblings = dock.tabifiedDockWidgets()
    except Exception:
        siblings = []
    if not siblings:
        return True
    return False


def setup(app) -> None:
    global _PANEL_DOCK

    window = app.window
    title_tr = tr(TITLE)

    toolbar = QToolBar(title_tr, window)
    toolbar.setObjectName(TOOLBAR_OBJECT_NAME)
    toolbar.setWindowTitle(title_tr)

    submenu = None
    add_menu = getattr(app, "add_menu", None)
    if callable(add_menu):
        try:
            submenu = add_menu(title_tr)
        except Exception:
            submenu = None

    panel = None
    dock = None
    try:
        panel = make_panel(app, window)
        panel.executar_requisitado.connect(
            lambda params: run_shell(app, params, panel=panel)
        )
        if callable(load_selected_group_params):
            panel.carregar_selecao_requisitado.connect(
                lambda: load_selected_group_params(app, panel=panel)
            )

        add_panel = getattr(app, "add_panel", None)
        if callable(add_panel):
            dock = add_panel(title_tr, panel, name=KEY, stretch=1)
            _PANEL_DOCK = dock

            try:
                set_icon = getattr(app, "_set_panel_icon", None)
                icon = load_icon("igz_shell", window)
                if callable(set_icon) and not icon.isNull():
                    set_icon(dock, icon)
                elif hasattr(dock, "setWindowIcon") and not icon.isNull():
                    dock.setWindowIcon(icon)
            except Exception:
                pass
    except Exception as exc:
        print(f"[{KEY}] could not create panel: {exc}")
        import traceback
        traceback.print_exc()

    panel_icon_name = "igz_shell_panel"
    gen_icon_name = "igz_shell"
    actions_for_theme = []

    action_show_panel = QAction(
        load_icon(panel_icon_name, window),
        tr("Show Panel"),
        window,
    )
    action_show_panel.setToolTip(tr("Show or hide the plugin side panel."))
    action_show_panel.setCheckable(True)
    try:
        action_show_panel.setChecked(
            _PANEL_DOCK.isVisible() if _PANEL_DOCK is not None else True
        )
    except Exception:
        action_show_panel.setChecked(True)

    def _toggle_or_show_panel(_checked=False):
        try:
            d = _PANEL_DOCK
            if d is None:
                return
            if _dock_is_front(d):
                d.hide()
                return
            _bring_dock_to_front(window, d)
            try:
                w = d.widget()
                if w is not None:
                    w.setFocus()
            except Exception:
                pass
            try:
                window.raise_()
                window.activateWindow()
            except Exception:
                pass
        except Exception as exc:
            print(f"[{KEY}] _toggle_or_show_panel failed: {exc}")

    action_show_panel.triggered.connect(_toggle_or_show_panel)

    if _PANEL_DOCK is not None:
        try:
            _PANEL_DOCK.visibilityChanged.connect(action_show_panel.setChecked)
        except Exception:
            pass

    toolbar.addAction(action_show_panel)
    if submenu is not None:
        submenu.addAction(action_show_panel)
    actions_for_theme.append((action_show_panel, panel_icon_name))

    def _trigger_generate(_checked=False):
        if panel is not None:
            _bring_dock_to_front(window, _PANEL_DOCK)
            run_shell(app, panel.parametros(), panel=panel)
        else:
            QMessageBox.information(
                window,
                title_tr,
                tr("Panel is not available."),
            )

    action_generate = QAction(
        load_icon(gen_icon_name, window),
        tr("Generate Parametric Shell"),
        window,
    )
    action_generate.setToolTip(
        tr("Generate a parametric 3D shell in the scene.")
    )
    action_generate.triggered.connect(_trigger_generate)

    toolbar.addAction(action_generate)
    if submenu is not None:
        submenu.addAction(action_generate)
    actions_for_theme.append((action_generate, gen_icon_name))

    _place_toolbar(window, toolbar)

    try:
        Watch = _make_theme_watch_class()
        watch = Watch(actions_for_theme, lambda acts: _refresh_icons(window, acts))
        window.installEventFilter(watch)
        toolbar._igz_shell_watch = watch
    except Exception:
        pass