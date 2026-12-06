"""
Main Application Entrypoint
Ulusoy Digital - GhostPrompter
Full Bilingual Support (Turkish & English)
"""

import sys
import os
from PyQt6.QtWidgets import QApplication, QMessageBox, QSystemTrayIcon, QMenu
from PyQt6.QtCore import Qt, QPoint, QRect, QTimer
from PyQt6.QtGui import QGuiApplication

from word_matcher import WordMatcher
from voice_engine import VoiceEngine
from prompter_window import PrompterWindow
from editor_window import EditorWindow
from i18n import I18nManager
from app_icon import make_app_icon
import settings as user_settings


_single_instance_handle = None


def _acquire_single_instance() -> bool:
    """
    Returns False if another GhostPrompter is already running.
    A second copy would fight over the global F8 hotkey, which leaves the
    visible window stuck in click-through mode with no way to toggle it back.
    """
    global _single_instance_handle
    if sys.platform != "win32":
        return True
    import ctypes
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    ERROR_ALREADY_EXISTS = 183
    _single_instance_handle = kernel32.CreateMutexW(None, False, "Local\\GhostPrompterSingleInstance")
    return ctypes.get_last_error() != ERROR_ALREADY_EXISTS


def _geometry_is_on_screen(geo: list) -> bool:
    x, y, w, h = geo
    return QGuiApplication.screenAt(QPoint(x + w // 2, y + h // 2)) is not None


def main():
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)
    app.setApplicationName("GhostPrompter - Muzaffer Ulusoy")
    app_icon = make_app_icon()
    app.setWindowIcon(app_icon)

    if not _acquire_single_instance():
        QMessageBox.warning(
            None, "GhostPrompter",
            "GhostPrompter zaten çalışıyor. Açık pencereyi kullanın veya "
            "kapat.bat ile kapatın.\n\nGhostPrompter is already running."
        )
        sys.exit(0)

    S = user_settings.load()

    # Script: the last one the user applied, otherwise the first sample
    samples = I18nManager.get_samples()
    start_text = S["last_script"] or samples[list(samples.keys())[0]]

    matcher = WordMatcher(start_text)
    voice_engine = VoiceEngine(language="tr-TR")

    prompter_win = PrompterWindow(matcher, voice_engine)
    prompter_win.current_script_text = start_text
    prompter_win.apply_settings(S)
    if S["window_geometry"] and _geometry_is_on_screen(S["window_geometry"]):
        prompter_win.setGeometry(QRect(*S["window_geometry"]))

    editor_win = EditorWindow(voice_engine)
    editor_win.load_settings(S)

    def persist():
        S.update(prompter_win.collect_settings())
        user_settings.save(S)

    def on_script_applied(text: str):
        prompter_win.load_new_script(text)
        prompter_win.show()
        prompter_win.raise_()
        prompter_win.activateWindow()
        persist()

    def on_settings_changed(settings: dict):
        S.update(prompter_win.collect_settings())
        S.update({k: v for k, v in settings.items() if k in user_settings.DEFAULTS})
        prompter_win.apply_settings(S)
        persist()

    def on_prompter_lang_switched(lang_code: str):
        editor_win.set_active_language(lang_code)

    def on_editor_lang_switched(lang_code: str):
        prompter_win.set_language(lang_code)

    # Signal connections
    prompter_win.open_editor_requested.connect(lambda: (editor_win.show(), editor_win.raise_(), editor_win.activateWindow()))
    prompter_win.persist_requested.connect(persist)
    editor_win.script_applied.connect(on_script_applied)
    editor_win.settings_changed.connect(on_settings_changed)
    editor_win.ui_language_changed.connect(on_editor_lang_switched)
    prompter_win.language_switched.connect(on_prompter_lang_switched)

    # System tray: closing the prompter hides it next to the clock instead of quitting
    if QSystemTrayIcon.isSystemTrayAvailable():
        tray = QSystemTrayIcon(app_icon, app)
        tray.setToolTip("GhostPrompter")

        def show_prompter():
            prompter_win.show()
            prompter_win.raise_()
            prompter_win.activateWindow()

        menu = QMenu()
        menu.addAction("Göster / Show", show_prompter)
        menu.addAction(I18nManager.t("tray_restart") + " / Restart", prompter_win.reset_prompter)
        menu.addAction(I18nManager.t("tray_click_through") + " / Click-Through", prompter_win.toggle_click_through)
        menu.addSeparator()
        menu.addAction("Çıkış / Quit", app.quit)
        tray.setContextMenu(menu)
        tray.activated.connect(
            lambda reason: show_prompter()
            if reason in (QSystemTrayIcon.ActivationReason.Trigger,
                          QSystemTrayIcon.ActivationReason.DoubleClick)
            else None
        )
        tray.show()
        prompter_win.hide_to_tray = True
        app.setQuitOnLastWindowClosed(False)
        app.tray_icon = tray  # keep the tray icon alive

    # Show windows
    prompter_win.show()
    voice_engine.start()

    # One-time welcome guide with the shortcuts
    if not S["first_run_done"]:
        def show_guide():
            QMessageBox.information(prompter_win, I18nManager.t("first_run_title"),
                                    I18nManager.t("first_run_text"))
            S["first_run_done"] = True
            persist()
        QTimer.singleShot(700, show_guide)

    def on_app_exit():
        persist()
        voice_engine.stop()

    app.aboutToQuit.connect(on_app_exit)

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
