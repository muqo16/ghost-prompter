"""
Main Prompter Overlay Window
Ulusoy Digital - GhostPrompter
Full Internationalization (Turkish & English ) + Stealth Mode + Click-Through (F8)
"""

import sys
import ctypes
from ctypes import wintypes
import webbrowser
from PyQt6.QtCore import Qt, QPoint, QEvent, pyqtSignal, QSize, QTimer
from PyQt6.QtGui import QIcon, QFont, QColor, QCursor, QGuiApplication, QKeySequence, QShortcut
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QSlider, QFrame, QGraphicsDropShadowEffect,
    QSizeGrip, QToolTip, QApplication, QProgressBar
)

from prompter_view import PrompterCanvas
from word_matcher import WordMatcher
from voice_engine import VoiceEngine
from i18n import I18nManager
import stealth
import theme
import time
from app_icon import ui_icon
import settings as user_settings


class PrompterWindow(QMainWindow):
    open_editor_requested = pyqtSignal()
    language_switched = pyqtSignal(str)
    persist_requested = pyqtSignal()   # main.py saves settings on this
    _HOTKEY_CLICK_THROUGH_ID = 1008
    # Fallback for when plain F8 is taken by another app: Ctrl+Shift+F8
    _HOTKEY_CLICK_THROUGH_ALT_ID = 1009

    def __init__(self, matcher: WordMatcher, voice_engine: VoiceEngine):
        super().__init__()
        self.matcher = matcher
        self.voice_engine = voice_engine
        
        # Window Configuration
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        # A smaller window hides the bottom controls and leaves too little
        # room for the resize grip on a frameless window.
        self.setMinimumSize(520, 200)
        self.resize(860, 480)
        self.restore_shortcut = QShortcut(QKeySequence("Ctrl+0"), self)
        self.restore_shortcut.activated.connect(self.restore_comfortable_size)

        # State flags
        self.is_stealth_active = True
        self.is_click_through = False
        self.is_always_on_top = True
        self.is_top_banner_mode = False
        self._last_decoder_latency_ms = None
        self._global_f8_registered = False
        self._registered_hotkey_hwnd = None
        self._registered_hotkey_ids = []
        # Set by main.py when a system tray icon is available: closing hides instead
        self.hide_to_tray = False
        self.click_hotkey = "F8"
        self.current_script_text = ""

        self.saved_normal_geo = None
        self.drag_position = QPoint()
        self.is_dragging = False

        # Setup UI
        self._init_ui()
        self.retranslate_ui()
        self._connect_signals()
        self._setup_auto_hide()

    def _init_ui(self):
        self.central_widget = QWidget(self)
        self.central_layout = QVBoxLayout(self.central_widget)
        self.central_layout.setContentsMargins(6, 6, 6, 6)
        self.central_layout.setSpacing(0)
        self.setCentralWidget(self.central_widget)

        # Outer Glass Card with Border
        self.card_frame = QFrame(self.central_widget)
        self.card_frame.setObjectName("cardFrame")
        self.card_frame.setStyleSheet("""
            QFrame#cardFrame {
                background-color: rgba(10, 14, 22, 0.25);
                border: 1px solid rgba(0, 240, 255, 0.35);
                border-radius: 12px;
            }
        """)

        self.card_layout = QVBoxLayout(self.card_frame)
        self.card_layout.setContentsMargins(0, 0, 0, 0)
        self.card_layout.setSpacing(0)

        # 1. Top Header Bar
        self.header_bar = QWidget(self.card_frame)
        self.header_bar.setFixedHeight(42)
        self.header_bar.setObjectName("promptHeader")
        self.header_bar.setStyleSheet(theme.prompter_header_stylesheet())

        self.header_layout = QHBoxLayout(self.header_bar)
        self.header_layout.setContentsMargins(12, 0, 8, 0)
        self.header_layout.setSpacing(8)

        # Brand Button
        self.brand_btn = QPushButton("ULUSOY DIGITAL", self.header_bar)
        self.brand_btn.setToolTip("ulusoydigital.com - Muzaffer Ulusoy")
        self.brand_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.brand_btn.setObjectName("brandBtn")

        self.brand_btn.clicked.connect(lambda: webbrowser.open("https://ulusoydigital.com"))

        # Language Quick Switcher Toggle (TR / EN)
        self.btn_lang_toggle = QPushButton("TR", self.header_bar)
        self.btn_lang_toggle.setToolTip("Switch Language / Dil Değiştir (Türkçe / English)")
        self.btn_lang_toggle.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_lang_toggle.setStyleSheet(theme.CHIP_NEUTRAL)

        self.btn_lang_toggle.clicked.connect(self.toggle_language)

        # Ghost Mode Badge
        self.stealth_badge = QPushButton(self.header_bar)
        self.stealth_badge.setCursor(Qt.CursorShape.PointingHandCursor)
        self.stealth_badge.setStyleSheet(theme.CHIP_ACCENT)

        self.stealth_badge.clicked.connect(self.toggle_stealth_mode)

        # Click-Through Mode Toggle Badge (F8)
        self.click_through_badge = QPushButton(self.header_bar)
        self.click_through_badge.setCursor(Qt.CursorShape.PointingHandCursor)
        self.click_through_badge.setStyleSheet(theme.CHIP_NEUTRAL)

        self.click_through_badge.clicked.connect(self.toggle_click_through)

        # Slim Top Banner Preset Button
        self.btn_top_banner = QPushButton(self.header_bar)
        self.btn_top_banner.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_top_banner.setStyleSheet(theme.CHIP_VIOLET)

        self.btn_top_banner.clicked.connect(self.toggle_top_banner_mode)

        # Status Label
        self.status_lbl = QLabel(self.header_bar)
        self.status_lbl.setObjectName("statusLbl")

        # Controls
        self.btn_editor = self._create_icon_btn("gear", "", self._open_editor)
        self.btn_restore_size = self._create_icon_btn("fit", "", self.restore_comfortable_size)
        self.btn_pin = self._create_icon_btn("pin", "", self.toggle_always_on_top)
        self.btn_min = self._create_icon_btn("minimize", "", self.showMinimized)
        self.btn_max = self._create_icon_btn("maximize", "", self.toggle_maximize_restore)
        self.btn_close = self._create_icon_btn("close", "", self.close, is_close=True)

        self.header_layout.addWidget(self.brand_btn)
        self.header_layout.addWidget(self.btn_lang_toggle)
        self.header_layout.addWidget(self.stealth_badge)
        self.header_layout.addWidget(self.click_through_badge)
        self.header_layout.addWidget(self.btn_top_banner)
        self.header_layout.addWidget(self.status_lbl)
        self.header_layout.addStretch()
        self.header_layout.addWidget(self.btn_editor)
        self.header_layout.addWidget(self.btn_restore_size)
        self.header_layout.addWidget(self.btn_pin)
        self.header_layout.addWidget(self.btn_min)
        self.header_layout.addWidget(self.btn_max)
        self.header_layout.addWidget(self.btn_close)

        # 2. Prompter Canvas
        self.canvas = PrompterCanvas(self.matcher, self.card_frame)

        # 3. Bottom Controls Bar
        self.bottom_bar = QWidget(self.card_frame)
        self.bottom_bar.setFixedHeight(44)
        self.bottom_bar.setObjectName("promptBottom")
        self.bottom_bar.setStyleSheet(theme.prompter_bottom_stylesheet())

        self.bottom_layout = QHBoxLayout(self.bottom_bar)
        self.bottom_layout.setContentsMargins(12, 0, 12, 0)
        self.bottom_layout.setSpacing(8)

        self.btn_mode = QPushButton(self.bottom_bar)
        self.btn_mode.setStyleSheet("background-color: #00F0FF; color: #0B0E14; font-weight: bold;")
        self.btn_mode.clicked.connect(self.toggle_voice_manual_mode)

        self.btn_play_pause = QPushButton(self.bottom_bar)
        self.btn_play_pause.setFixedWidth(34)
        self.btn_play_pause.setIcon(ui_icon("pause", theme.TEXT))
        self.btn_play_pause.setIconSize(QSize(14, 14))
        self.btn_play_pause.clicked.connect(self.toggle_play_pause)

        self.btn_reset = QPushButton(self.bottom_bar)
        self.btn_reset.clicked.connect(self.reset_prompter)

        self.btn_font_minus = QPushButton(self.bottom_bar)
        self.btn_font_minus.setFixedWidth(30)
        self.btn_font_minus.setIcon(ui_icon("font_minus", theme.TEXT))
        self.btn_font_minus.setIconSize(QSize(16, 16))
        self.btn_font_minus.clicked.connect(lambda: self.adjust_font_size(-3))
        
        self.btn_font_plus = QPushButton(self.bottom_bar)
        self.btn_font_plus.setFixedWidth(30)
        self.btn_font_plus.setIcon(ui_icon("font_plus", theme.TEXT))
        self.btn_font_plus.setIconSize(QSize(16, 16))
        self.btn_font_plus.clicked.connect(lambda: self.adjust_font_size(3))

        self.btn_mirror = QPushButton(self.bottom_bar)
        self.btn_mirror.clicked.connect(self.canvas.toggle_mirror_h)

        self.opacity_lbl = QLabel(self.bottom_bar)
        self.opacity_slider = QSlider(Qt.Orientation.Horizontal, self.bottom_bar)
        self.opacity_slider.setRange(0, 100)
        self.opacity_slider.setValue(15)
        self.opacity_slider.setFixedWidth(70)
        self.opacity_slider.valueChanged.connect(self._on_opacity_change)

        self.speed_lbl = QLabel(self.bottom_bar)
        self.speed_slider = QSlider(Qt.Orientation.Horizontal, self.bottom_bar)
        self.speed_slider.setRange(1, 20)
        self.speed_slider.setValue(6)
        self.speed_slider.setFixedWidth(70)
        self.speed_slider.valueChanged.connect(self._on_speed_change)
        self.speed_lbl.setVisible(False)
        self.speed_slider.setVisible(False)

        self.mic_meter = QProgressBar(self.bottom_bar)
        self.mic_meter.setObjectName("micMeter")
        self.mic_meter.setRange(0, 100)
        self.mic_meter.setValue(0)
        self.mic_meter.setTextVisible(False)
        self.mic_meter.setFixedSize(56, 8)
        self.mic_meter.setToolTip("Mikrofon seviyesi / Mic level")
        self.mic_meter.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.progress_lbl = QLabel("0 / 0", self.bottom_bar)
        self.progress_lbl.setStyleSheet("color: #00F0FF; font-weight: bold;")

        self.site_btn = QPushButton("ulusoydigital.com", self.bottom_bar)
        self.site_btn.setObjectName("siteLink")
        self.site_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.site_btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.site_btn.clicked.connect(lambda: webbrowser.open("https://ulusoydigital.com"))

        self.size_grip = QSizeGrip(self.bottom_bar)
        self.size_grip.setFixedSize(22, 22)
        self.size_grip.setToolTip("Ctrl+0")

        self.bottom_layout.addWidget(self.btn_mode)
        self.bottom_layout.addWidget(self.btn_play_pause)
        self.bottom_layout.addWidget(self.btn_reset)
        self.bottom_layout.addWidget(self.btn_font_minus)
        self.bottom_layout.addWidget(self.btn_font_plus)
        self.bottom_layout.addWidget(self.btn_mirror)
        self.bottom_layout.addWidget(self.opacity_lbl)
        self.bottom_layout.addWidget(self.opacity_slider)
        self.bottom_layout.addWidget(self.speed_lbl)
        self.bottom_layout.addWidget(self.speed_slider)
        self.bottom_layout.addStretch()
        self.bottom_layout.addWidget(self.mic_meter)
        self.bottom_layout.addWidget(self.progress_lbl)
        self.bottom_layout.addWidget(self.site_btn)
        self.bottom_layout.addWidget(self.size_grip)

        # Prevent all bottom bar widgets from stealing keyboard focus
        # so Up/Down arrow keys always control font size
        for w in [self.btn_mode, self.btn_play_pause, self.btn_reset,
                   self.btn_font_minus, self.btn_font_plus, self.btn_mirror,
                   self.opacity_slider, self.speed_slider, self.size_grip]:
            w.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        # Same for header bar widgets
        for w in [self.brand_btn, self.btn_lang_toggle, self.stealth_badge,
                   self.click_through_badge, self.btn_top_banner,
                   self.btn_editor, self.btn_restore_size, self.btn_pin,
                   self.btn_min, self.btn_max, self.btn_close]:
            w.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.card_layout.addWidget(self.header_bar)
        self.card_layout.addWidget(self.canvas, 1)
        self.card_layout.addWidget(self.bottom_bar)
        self.central_layout.addWidget(self.card_frame)

        # Synchronize initial canvas and card opacity with the slider value
        self._on_opacity_change(self.opacity_slider.value())

    def retranslate_ui(self):
        """Updates all strings according to active language."""
        t = I18nManager.t
        lang = I18nManager.get_language()
        
        self.setWindowTitle(t("app_title"))
        self.btn_lang_toggle.setText("TR" if lang == "tr" else "EN")
        
        self.stealth_badge.setText(t("stealth_hidden") if self.is_stealth_active else t("stealth_visible"))
        self.stealth_badge.setToolTip(t("stealth_tip"))
        
        self.click_through_badge.setText(t("click_through_on") if self.is_click_through else t("click_through_off"))
        self.click_through_badge.setToolTip(t("click_through_tip"))
        
        self.btn_top_banner.setText(t("normal_size_btn") if self.is_top_banner_mode else t("top_banner_btn"))
        self.btn_top_banner.setToolTip(t("top_banner_tip"))
        
        self.status_lbl.setText(t("status_waiting"))
        
        self.btn_editor.setToolTip(t("btn_editor_tip"))
        self.btn_restore_size.setToolTip(t("btn_restore_size_tip"))
        self.btn_pin.setToolTip(t("btn_pin_tip"))
        self.btn_min.setToolTip(t("btn_min_tip"))
        self.btn_max.setToolTip(t("btn_restore_tip") if self.isMaximized() else t("btn_max_tip"))
        self._set_max_icon(self.isMaximized())
        self.btn_close.setToolTip(t("btn_close_tip"))
        
        self.btn_mode.setText(t("mode_manual") if self.canvas.is_manual_mode else t("mode_voice"))
        self.btn_mode.setToolTip(t("mode_tip"))
        self.btn_play_pause.setToolTip(t("btn_play_pause_tip"))
        
        self.btn_reset.setText(t("btn_reset"))
        self.btn_reset.setToolTip(t("btn_reset_tip"))
        
        self.btn_font_minus.setToolTip(t("btn_font_minus_tip"))
        self.btn_font_plus.setToolTip(t("btn_font_plus_tip"))
        
        self.btn_mirror.setText(t("btn_mirror"))
        self.btn_mirror.setToolTip(t("btn_mirror_tip"))
        
        self.opacity_lbl.setText(t("lbl_opacity"))
        self.opacity_slider.setToolTip(t("opacity_tip"))

    def toggle_language(self):
        """Switches between Turkish (tr) and English (en)."""
        new_lang = "en" if I18nManager.get_language() == "tr" else "tr"
        self.set_language(new_lang)

    def set_language(self, lang_code: str):
        I18nManager.set_language(lang_code)
        
        # Switch voice engine language
        target_voice_lang = "en-US" if lang_code == "en" else "tr-TR"
        self.voice_engine.set_language(target_voice_lang)
        
        self.retranslate_ui()
        self.language_switched.emit(lang_code)

    def _set_max_icon(self, maximized: bool):
        self.btn_max.setIcon(ui_icon("restore" if maximized else "maximize", theme.TEXT_SOFT))

    def _create_icon_btn(self, icon_name: str, tooltip: str, callback, is_close: bool = False) -> QPushButton:
        btn = QPushButton(self.header_bar)
        btn.setIcon(ui_icon(icon_name, theme.TEXT_SOFT))
        btn.setIconSize(QSize(16, 16))
        btn.setToolTip(tooltip)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setFixedSize(28, 28)
        btn.setStyleSheet(theme.ICON_BUTTON_CLOSE if is_close else theme.ICON_BUTTON)
        btn.clicked.connect(callback)
        return btn

    def _connect_signals(self):
        self.voice_engine.signals.speech_detected.connect(self._on_speech_recognized)
        self.voice_engine.signals.recognition_latency.connect(self._on_recognition_latency)
        self.voice_engine.signals.status_changed.connect(self._on_voice_status_changed)
        self.voice_engine.signals.error_occurred.connect(self._on_voice_error)
        self.canvas.progress_changed.connect(self._on_progress_update)
        self.voice_engine.signals.level.connect(self._on_mic_level)

    def _on_mic_level(self, level: int):
        self.mic_meter.setValue(level)

    # --- Auto-hide: header and bottom bar fade out while the script is scrolling ---
    AUTO_HIDE_IDLE_SECONDS = 2.5

    def _setup_auto_hide(self):
        self._last_activity = time.monotonic()
        for w in (self, self.canvas, self.card_frame, self.header_bar, self.bottom_bar):
            w.setMouseTracking(True)
        QApplication.instance().installEventFilter(self)
        self._last_cursor_pos = QCursor.pos()
        self._chrome_timer = QTimer(self)
        self._chrome_timer.timeout.connect(self._update_chrome)
        self._chrome_timer.start(200)

    def eventFilter(self, obj, event):
        # Only real presses and wheel turns count as activity. Mouse Enter/Move
        # events fire again whenever the layout shifts under a still cursor, which
        # made the bars reappear right after hiding. Movement is polled instead.
        if event.type() in (QEvent.Type.MouseButtonPress, QEvent.Type.Wheel):
            if obj is self or (isinstance(obj, QWidget) and self.isAncestorOf(obj)):
                self._reveal_chrome()
        return super().eventFilter(obj, event)

    def _reveal_chrome(self):
        self._last_activity = time.monotonic()
        self._set_chrome_visible(True)

    def _set_chrome_visible(self, visible: bool):
        for w in (self.header_bar, self.bottom_bar):
            if (not w.isHidden()) != visible:
                w.setVisible(visible)

    def _update_chrome(self):
        if not self.isVisible():
            return
        pos = QCursor.pos()
        if pos != self._last_cursor_pos:
            self._last_cursor_pos = pos
            if self.frameGeometry().contains(pos):
                self._reveal_chrome()
        # Keep the controls when paused, in click-through mode, or while the mouse is on them
        keep = (self.is_click_through or not self.canvas.is_playing
                or self.header_bar.underMouse() or self.bottom_bar.underMouse())
        idle = time.monotonic() - self._last_activity
        self._set_chrome_visible(keep or idle < self.AUTO_HIDE_IDLE_SECONDS)

    def _ensure_global_f8_hotkey(self):
        """Registers system-wide F8 hotkey so click-through can be exited even without focus."""
        if sys.platform != "win32":
            return
        hwnd = int(self.winId())
        if self._registered_hotkey_ids and self._registered_hotkey_hwnd == hwnd:
            return
        self._unregister_global_hotkeys()

        fallback = (stealth.MOD_CONTROL | stealth.MOD_SHIFT, stealth.VK_F8)
        mods, vk = stealth.parse_hotkey(self.click_hotkey) or (0, stealth.VK_F8)
        self._global_f8_registered = stealth.register_global_hotkey(
            hwnd, self._HOTKEY_CLICK_THROUGH_ID, vk, mods | stealth.MOD_NOREPEAT)
        alt_ok = False
        if (mods, vk) != fallback:
            alt_ok = stealth.register_global_hotkey(
                hwnd, self._HOTKEY_CLICK_THROUGH_ALT_ID, stealth.VK_F8,
                stealth.MOD_CONTROL | stealth.MOD_SHIFT | stealth.MOD_NOREPEAT)

        self._registered_hotkey_ids = [
            hid for hid, ok in ((self._HOTKEY_CLICK_THROUGH_ID, self._global_f8_registered),
                                (self._HOTKEY_CLICK_THROUGH_ALT_ID, alt_ok)) if ok
        ]
        self._registered_hotkey_hwnd = hwnd if self._registered_hotkey_ids else None
        if not self._global_f8_registered:
            print(f"[Hotkey] {self.click_hotkey} could not be registered (in use by another app or GhostPrompter window). "
                  "Ctrl+Shift+F8 is tried as a fallback.")

    def _unregister_global_hotkeys(self):
        if self._registered_hotkey_hwnd:
            for hid in self._registered_hotkey_ids:
                stealth.unregister_global_hotkey(self._registered_hotkey_hwnd, hid)
        self._registered_hotkey_ids = []
        self._registered_hotkey_hwnd = None
        self._global_f8_registered = False

    def showEvent(self, event):
        super().showEvent(event)
        self.apply_stealth_mode(self.is_stealth_active)
        self._ensure_global_f8_hotkey()

    def closeEvent(self, event):
        if self.hide_to_tray:
            self.persist_requested.emit()
            event.ignore()
            self.hide()
            return
        self._unregister_global_hotkeys()
        super().closeEvent(event)

    def nativeEvent(self, eventType, message):
        if sys.platform == "win32" and eventType in (b"windows_generic_MSG", b"windows_dispatcher_MSG"):
            try:
                msg = wintypes.MSG.from_address(int(message))
                if msg.message == stealth.WM_HOTKEY and msg.wParam in self._registered_hotkey_ids:
                    self.toggle_click_through()
                    return True, 0
            except Exception:
                pass
        # Calling super().nativeEvent() crashes with an access violation on
        # some PyQt6 builds. QWidget's default answer is "not handled", so
        # returning that directly is equivalent and safe.
        return False, 0

    def apply_stealth_mode(self, enable: bool):
        hwnd = int(self.winId())
        success = stealth.set_stealth_mode(hwnd, enable)
        self.is_stealth_active = enable and success
        t = I18nManager.t
        if self.is_stealth_active:
            self.stealth_badge.setText(t("stealth_hidden"))
            self.stealth_badge.setStyleSheet(theme.CHIP_ACCENT)
        else:
            self.stealth_badge.setText(t("stealth_visible"))
            self.stealth_badge.setStyleSheet(theme.CHIP_WARN)

    def toggle_stealth_mode(self):
        self.apply_stealth_mode(not self.is_stealth_active)

    def toggle_click_through(self):
        self.is_click_through = not self.is_click_through
        hwnd = int(self.winId())
        stealth.set_click_through(hwnd, self.is_click_through)
        t = I18nManager.t
        
        if self.is_click_through:
            self.click_through_badge.setText(t("click_through_on"))
            self.click_through_badge.setStyleSheet(theme.chip("#00FFA3", "rgba(0, 255, 163, 0.18)", "rgba(0, 255, 163, 0.55)", "rgba(0, 255, 163, 0.28)", "#00FFA3"))
            self.status_lbl.setText(t("status_click_through"))
        else:
            self.click_through_badge.setText(t("click_through_off"))
            self.click_through_badge.setStyleSheet(theme.CHIP_NEUTRAL)
            self.status_lbl.setText(t("status_waiting"))

    def toggle_top_banner_mode(self):
        self.is_top_banner_mode = not self.is_top_banner_mode
        screen = QGuiApplication.primaryScreen().availableGeometry()
        t = I18nManager.t
        
        if self.is_top_banner_mode:
            self.saved_normal_geo = self.geometry()
            banner_w = int(screen.width() * 0.94)
            banner_h = 220
            banner_x = int((screen.width() - banner_w) / 2)
            banner_y = screen.top() + 6
            self.setGeometry(banner_x, banner_y, banner_w, banner_h)
            self.btn_top_banner.setText(t("normal_size_btn"))
        else:
            if self.saved_normal_geo:
                self.setGeometry(self.saved_normal_geo)
            else:
                self.resize(860, 480)
            self.btn_top_banner.setText(t("top_banner_btn"))

    def restore_comfortable_size(self):
        """Return to a usable, centered size even when resize controls were hidden."""
        self.is_top_banner_mode = False
        self.btn_top_banner.setText(I18nManager.t("top_banner_btn"))

        # Restore normal window state first
        self.showNormal()

        screen = QGuiApplication.screenAt(self.frameGeometry().center()) or QGuiApplication.primaryScreen()
        available = screen.availableGeometry()
        width = min(860, available.width())
        height = min(480, available.height())
        x = available.x() + max(0, (available.width() - width) // 2)
        y = available.y() + max(0, (available.height() - height) // 2)
        self.setGeometry(x, y, width, height)

        self._set_max_icon(False)
        self.btn_max.setToolTip(I18nManager.t("btn_max_tip"))

        # Re-show and bring to front
        self.show()
        self.raise_()
        self.activateWindow()
        self.apply_stealth_mode(self.is_stealth_active)

    def toggle_maximize_restore(self):
        """Toggle full screen / normal prompter size."""
        if self.isMaximized():
            self.showNormal()
            self._set_max_icon(False)
            self.btn_max.setToolTip(I18nManager.t("btn_max_tip"))
        else:
            self.showMaximized()
            self._set_max_icon(True)
            self.btn_max.setToolTip(I18nManager.t("btn_restore_tip"))
        self.apply_stealth_mode(self.is_stealth_active)

    def changeEvent(self, event):
        if event.type() == event.Type.WindowStateChange:
            if not self.isMinimized():
                self.apply_stealth_mode(self.is_stealth_active)
                if hasattr(self, "btn_max"):
                    self._set_max_icon(self.isMaximized())
                    self.btn_max.setToolTip(
                        I18nManager.t("btn_restore_tip") if self.isMaximized() else I18nManager.t("btn_max_tip")
                    )
        super().changeEvent(event)

    def toggle_always_on_top(self):
        self.is_always_on_top = not self.is_always_on_top
        flags = self.windowFlags()
        if self.is_always_on_top:
            flags |= Qt.WindowType.WindowStaysOnTopHint
            self.btn_pin.setStyleSheet(theme.ICON_BUTTON_ACTIVE)
            self.btn_pin.setIcon(ui_icon("pin", theme.ACCENT))
        else:
            flags &= ~Qt.WindowType.WindowStaysOnTopHint
            self.btn_pin.setStyleSheet(theme.ICON_BUTTON)
            self.btn_pin.setIcon(ui_icon("pin", theme.TEXT_SOFT))
        self.setWindowFlags(flags)
        self.show()
        self.apply_stealth_mode(self.is_stealth_active)
        self._ensure_global_f8_hotkey()

    def toggle_voice_manual_mode(self):
        self.canvas.is_manual_mode = not self.canvas.is_manual_mode
        t = I18nManager.t
        if self.canvas.is_manual_mode:
            self.btn_mode.setText(t("mode_manual"))
            self.btn_mode.setStyleSheet("background-color: #A371F7; color: #FFFFFF; font-weight: bold;")
            self.voice_engine.pause()
            self.status_lbl.setText(t("status_manual"))
            self.speed_lbl.setVisible(True)
            self.speed_slider.setVisible(True)
            self._update_speed_label()
        else:
            self.btn_mode.setText(t("mode_voice"))
            self.btn_mode.setStyleSheet("background-color: #00F0FF; color: #0B0E14; font-weight: bold;")
            self.voice_engine.resume()
            self.status_lbl.setText(t("status_waiting"))
            self.speed_lbl.setVisible(False)
            self.speed_slider.setVisible(False)

    def toggle_play_pause(self):
        self.canvas.is_playing = not self.canvas.is_playing
        if self.canvas.is_playing:
            self.btn_play_pause.setIcon(ui_icon("pause", theme.TEXT))
            if not self.canvas.is_manual_mode:
                self.voice_engine.resume()
        else:
            self.btn_play_pause.setIcon(ui_icon("play", theme.TEXT))
            self.voice_engine.pause()

    def reset_prompter(self):
        self.matcher.reset_progress()
        self.canvas.update_active_word(0)
        self.canvas.current_scroll_y = 0
        self.canvas.target_scroll_y = 0

    def adjust_font_size(self, delta: int):
        new_size = self.canvas.font_size + delta
        self.canvas.set_font_size(new_size)

    def _on_opacity_change(self, value: int):
        self.canvas.set_bg_opacity(value)
        alpha = (value / 100.0) * 0.85
        self.card_frame.setStyleSheet(f"""
            QFrame#cardFrame {{
                background-color: rgba(10, 14, 22, {alpha:.2f});
                border: 1px solid rgba(0, 240, 255, 0.35);
                border-radius: 12px;
            }}
        """)

    def _on_speed_change(self, value: int):
        self.canvas.manual_speed = value * 0.5
        self._update_speed_label()

    def _update_speed_label(self):
        t = I18nManager.t
        speed = self.speed_slider.value() * 0.5
        self.speed_lbl.setText(f"{t('lbl_speed')} {speed:.1f}")

    def _on_speech_recognized(self, phrase: str):
        if not self.canvas.is_playing or self.canvas.is_manual_mode:
            return

        self.status_lbl.setText(f"\"{phrase[:24]}...\"" if len(phrase) > 24 else f"\"{phrase}\"")
        matched_idx = self.matcher.match_spoken_phrase(phrase)
        if matched_idx is not None:
            # The detected word has just been read.  Mark it as read and move
            # the cursor to the *next* word immediately, rather than leaving
            # the already-spoken word highlighted.
            self.canvas.update_active_word(matched_idx + 1)
            if self._last_decoder_latency_ms is not None:
                self.status_lbl.setText(f"{I18nManager.t('status_next_word')} • {self._last_decoder_latency_ms} ms")

    def _on_recognition_latency(self, latency_ms: int):
        """Show the measured audio-frame-to-decoder delay without claiming
        it is the physical speech onset time (which a microphone cannot know).
        """
        self._last_decoder_latency_ms = latency_ms

    def _on_voice_status_changed(self, status: str):
        self.status_lbl.setText(status)

    def _on_voice_error(self, err: str):
        self.status_lbl.setText(f"{err[:25]}")

    def _on_progress_update(self, current: int, total: int):
        self.progress_lbl.setText(f"{min(current, total)} / {total}")

    def _open_editor(self):
        self.open_editor_requested.emit()

    def set_click_through_hotkey(self, text: str) -> bool:
        """Changes the click-through hotkey. Returns False if the text is not a usable key."""
        if not stealth.parse_hotkey(text):
            return False
        self.click_hotkey = text
        self._unregister_global_hotkeys()
        if self.winId():
            self._ensure_global_f8_hotkey()
        return True

    def apply_settings(self, S: dict):
        c = self.canvas
        c.set_font_family(S["font_family"])
        c.set_font_size(int(S["font_size"]))
        c.set_line_spacing(S["line_spacing"])
        c.set_margin(S["side_margin"])
        if S["theme"] == "Custom" and S.get("custom_color"):
            c.set_custom_color(S["custom_color"])
        else:
            c.set_theme(S["theme"])
        self.opacity_slider.setValue(int(S["opacity"]))
        self.speed_slider.setValue(int(S["speed"]))
        if bool(S["mirror"]) != c.mirror_h:
            c.toggle_mirror_h()
        self.set_click_through_hotkey(S["click_through_hotkey"])

    def collect_settings(self) -> dict:
        g = self.geometry()
        return {
            "font_size": self.canvas.font_size,
            "opacity": self.opacity_slider.value(),
            "speed": self.speed_slider.value(),
            "mirror": self.canvas.mirror_h,
            "click_through_hotkey": self.click_hotkey,
            "last_script": self.current_script_text,
            "window_geometry": [g.x(), g.y(), g.width(), g.height()],
        }

    def load_new_script(self, text: str):
        self.current_script_text = text
        self.matcher.load_script(text)
        self.canvas.recompute_layout()
        self.reset_prompter()

    # Window Drag Mechanics
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            if self.header_bar.geometry().contains(event.position().toPoint()):
                self.is_dragging = True
                self.drag_position = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
                event.accept()
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self.is_dragging and event.buttons() & Qt.MouseButton.LeftButton:
            self.move(event.globalPosition().toPoint() - self.drag_position)
            event.accept()
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        self.is_dragging = False
        super().mouseReleaseEvent(event)

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            if self.header_bar.geometry().contains(event.position().toPoint()):
                self.toggle_maximize_restore()
                event.accept()
                return
        super().mouseDoubleClickEvent(event)

    # Keyboard Shortcuts
    def keyPressEvent(self, event):
        self._reveal_chrome()
        key = event.key()
        if key == Qt.Key.Key_F11:
            self.toggle_maximize_restore()
        elif key == Qt.Key.Key_0 and event.modifiers() & Qt.KeyboardModifier.ControlModifier:
            self.restore_comfortable_size()
        elif key == Qt.Key.Key_F8 and not self._global_f8_registered:
            self.toggle_click_through()
        elif key == Qt.Key.Key_Space:
            self.toggle_play_pause()
        elif key == Qt.Key.Key_R:
            self.reset_prompter()
        elif key == Qt.Key.Key_G:
            self.toggle_stealth_mode()
        elif key == Qt.Key.Key_M:
            self.canvas.toggle_mirror_h()
        elif key == Qt.Key.Key_Right:
            self.canvas.update_active_word(self.matcher.current_index + 1)
        elif key == Qt.Key.Key_Left:
            self.canvas.update_active_word(max(0, self.matcher.current_index - 1))
        elif key == Qt.Key.Key_Up:
            self.adjust_font_size(2)
        elif key == Qt.Key.Key_Down:
            self.adjust_font_size(-2)
        elif key == Qt.Key.Key_Escape:
            self.showMinimized()
        else:
            super().keyPressEvent(event)
