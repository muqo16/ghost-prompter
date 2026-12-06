"""
Central design tokens and stylesheet builders for GhostPrompter.

Keeping colors and button styles here means the editor and the prompter
overlay share one visual language instead of repeating inline styles.
"""

# --- Design tokens -----------------------------------------------------------
BG = "#0B0E14"            # window background
SURFACE = "#121722"       # cards, tab panes
SURFACE_2 = "#1A2234"     # raised elements, hover surfaces
TEXT = "#E6EDF3"          # primary text
TEXT_SOFT = "#C9D1D9"     # secondary text on dark surfaces
TEXT_MUTED = "#8B949E"    # labels, hints
TEXT_FAINT = "#6E7681"    # footers
ACCENT = "#00F0FF"        # brand cyan
ACCENT_2 = "#0099FF"      # gradient end for primary actions
VIOLET = "#A371F7"        # manual mode
VIOLET_TEXT = "#D2A8FF"
AMBER = "#FFA500"         # "visible" warning state
DANGER = "#F85149"        # close hover

FONT = "'Segoe UI Variable Text', 'Segoe UI', sans-serif"
RADIUS = "10px"
RADIUS_SM = "8px"


def chip(fg: str, bg: str, border: str, hover_bg: str = None,
         hover_border: str = None) -> str:
    """Small pill-style button used in the prompter header and bottom bar."""
    hb = hover_bg or bg
    hbd = hover_border or border
    return f"""
        QPushButton {{
            background-color: {bg};
            color: {fg};
            border: 1px solid {border};
            border-radius: {RADIUS_SM};
            padding: 3px 10px;
            font-size: 11px;
            font-weight: 600;
        }}
        QPushButton:hover {{
            background-color: {hb};
            border-color: {hbd};
        }}
    """


CHIP_ACCENT = chip(ACCENT, "rgba(0, 240, 255, 0.16)", "rgba(0, 240, 255, 0.45)",
                   "rgba(0, 240, 255, 0.28)", ACCENT)
CHIP_NEUTRAL = chip(TEXT, "rgba(255, 255, 255, 0.08)", "rgba(255, 255, 255, 0.18)",
                    "rgba(255, 255, 255, 0.16)", "rgba(0, 240, 255, 0.4)")
CHIP_VIOLET = chip(VIOLET_TEXT, "rgba(163, 113, 247, 0.18)", "rgba(163, 113, 247, 0.45)",
                   "rgba(163, 113, 247, 0.28)", VIOLET)
CHIP_WARN = chip(AMBER, "rgba(255, 165, 0, 0.16)", "rgba(255, 165, 0, 0.45)",
                 "rgba(255, 165, 0, 0.26)", AMBER)

ICON_BUTTON = f"""
    QPushButton {{
        background: transparent;
        color: {TEXT_SOFT};
        border: none;
        border-radius: {RADIUS_SM};
        font-size: 12px;
    }}
    QPushButton:hover {{
        background-color: rgba(255, 255, 255, 0.12);
        color: {ACCENT};
    }}
"""

ICON_BUTTON_CLOSE = f"""
    QPushButton {{
        background: transparent;
        color: {TEXT_MUTED};
        border: none;
        border-radius: {RADIUS_SM};
        font-size: 12px;
    }}
    QPushButton:hover {{
        background-color: {DANGER};
        color: #FFFFFF;
    }}
"""

ICON_BUTTON_ACTIVE = f"""
    QPushButton {{
        background-color: rgba(0, 240, 255, 0.18);
        color: {ACCENT};
        border: none;
        border-radius: {RADIUS_SM};
        font-size: 12px;
    }}
"""


def editor_stylesheet() -> str:
    """Stylesheet for the script editor window (scoped to #editorWindow)."""
    return f"""
    #editorWindow {{
        background-color: {BG};
    }}
    #editorWindow QLabel {{
        color: {TEXT_MUTED};
        font-family: {FONT};
    }}
    #editorWindow QLabel[role="strong"] {{
        color: {TEXT_SOFT};
        font-weight: 500;
    }}
    #editorWindow QLabel[role="accent"] {{
        color: {ACCENT};
        font-weight: 700;
    }}
    #editorWindow QLabel[role="footer"] {{
        color: {TEXT_FAINT};
        font-size: 11px;
    }}

    #editorWindow QFrame#brandBar {{
        background-color: {SURFACE};
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: {RADIUS};
    }}
    #editorWindow QLabel#brandTitle {{
        color: {ACCENT};
        font-size: 14px;
        font-weight: 700;
    }}

    #editorWindow QTabWidget::pane {{
        border: 1px solid rgba(255, 255, 255, 0.08);
        background-color: {SURFACE};
        border-radius: {RADIUS};
        top: -1px;
    }}
    #editorWindow QTabBar::tab {{
        background: transparent;
        color: {TEXT_MUTED};
        padding: 9px 20px;
        margin-right: 4px;
        border: none;
        border-bottom: 2px solid transparent;
        font-size: 13px;
        font-weight: 600;
    }}
    #editorWindow QTabBar::tab:selected {{
        color: {ACCENT};
        border-bottom: 2px solid {ACCENT};
    }}
    #editorWindow QTabBar::tab:hover:!selected {{
        color: {TEXT};
    }}

    #editorWindow QGroupBox {{
        background-color: rgba(255, 255, 255, 0.02);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: {RADIUS};
        margin-top: 14px;
        padding: 12px 14px 14px 14px;
        font-size: 12px;
        font-weight: 700;
        color: {ACCENT};
    }}
    #editorWindow QGroupBox::title {{
        subcontrol-origin: margin;
        subcontrol-position: top left;
        left: 12px;
        padding: 0 6px;
        background-color: {SURFACE};
        color: {ACCENT};
    }}

    #editorWindow QTextEdit {{
        background-color: {BG};
        border: 1px solid rgba(255, 255, 255, 0.10);
        border-radius: {RADIUS};
        padding: 16px;
        font-size: 15px;
        color: #F0F6FC;
        selection-background-color: rgba(0, 240, 255, 0.35);
    }}
    #editorWindow QTextEdit:focus {{
        border: 1px solid {ACCENT};
    }}

    #editorWindow QPushButton {{
        background-color: {SURFACE_2};
        color: {TEXT};
        border: 1px solid rgba(255, 255, 255, 0.10);
        border-radius: {RADIUS_SM};
        padding: 8px 16px;
        font-size: 13px;
        font-weight: 500;
    }}
    #editorWindow QPushButton:hover {{
        background-color: #243049;
        border-color: rgba(0, 240, 255, 0.45);
    }}
    #editorWindow QPushButton:pressed {{
        background-color: #1C2538;
    }}
    #editorWindow QPushButton#btnApply {{
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 {ACCENT}, stop:1 {ACCENT_2});
        color: {BG};
        font-weight: 700;
        font-size: 14px;
        padding: 11px 26px;
        border: none;
    }}
    #editorWindow QPushButton#btnApply:hover {{
        background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #4DF5FF, stop:1 #33ADFF);
    }}
    #editorWindow QPushButton#siteLink {{
        background: transparent;
        border: none;
        color: {TEXT_MUTED};
        padding: 0px;
        font-size: 11px;
        font-weight: 500;
    }}
    #editorWindow QPushButton#siteLink:hover {{
        color: {ACCENT};
    }}

    #editorWindow QComboBox {{
        background-color: {BG};
        border: 1px solid rgba(255, 255, 255, 0.14);
        border-radius: {RADIUS_SM};
        padding: 7px 12px;
        color: {TEXT};
        font-size: 13px;
        min-height: 18px;
    }}
    #editorWindow QComboBox:hover {{
        border-color: rgba(0, 240, 255, 0.40);
    }}
    #editorWindow QComboBox::drop-down {{
        border: none;
        width: 22px;
    }}
    #editorWindow QComboBox QAbstractItemView {{
        background-color: {SURFACE};
        color: {TEXT};
        selection-background-color: rgba(0, 240, 255, 0.85);
        selection-color: {BG};
        border: 1px solid rgba(0, 240, 255, 0.30);
        border-radius: {RADIUS_SM};
        padding: 4px;
        outline: none;
    }}
    """


def prompter_header_stylesheet() -> str:
    return f"""
        QWidget#promptHeader {{
            background-color: rgba(15, 20, 30, 0.78);
            border-top-left-radius: 12px;
            border-top-right-radius: 12px;
            border-bottom: 1px solid rgba(0, 240, 255, 0.18);
        }}
        QPushButton#brandBtn {{
            background: transparent;
            color: {ACCENT};
            font-weight: 800;
            font-size: 12px;
            border: none;
        }}
        QPushButton#brandBtn:hover {{
            color: #55F7FF;
        }}
        QLabel#statusLbl {{
            color: {TEXT_MUTED};
            font-size: 11px;
        }}
    """


def prompter_bottom_stylesheet() -> str:
    return f"""
        QWidget#promptBottom {{
            background-color: rgba(15, 20, 30, 0.78);
            border-bottom-left-radius: 12px;
            border-bottom-right-radius: 12px;
            border-top: 1px solid rgba(255, 255, 255, 0.07);
        }}
        QPushButton {{
            background-color: rgba(255, 255, 255, 0.07);
            color: {TEXT};
            border: 1px solid rgba(255, 255, 255, 0.14);
            border-radius: {RADIUS_SM};
            padding: 4px 10px;
            font-size: 11px;
            font-weight: 500;
        }}
        QPushButton:hover {{
            background-color: rgba(255, 255, 255, 0.16);
            border-color: rgba(0, 240, 255, 0.40);
        }}
        QLabel {{
            color: {TEXT_MUTED};
            font-size: 11px;
        }}
        QPushButton#siteLink {{
            background: transparent;
            border: none;
            color: {TEXT_MUTED};
            padding: 0px 4px;
            font-size: 11px;
            font-weight: 500;
        }}
        QPushButton#siteLink:hover {{
            color: {ACCENT};
        }}
        QProgressBar#micMeter {{
            background: rgba(255, 255, 255, 0.12);
            border: none;
            border-radius: 4px;
        }}
        QProgressBar#micMeter::chunk {{
            background: {ACCENT};
            border-radius: 4px;
        }}
        QSlider::groove:horizontal {{
            height: 4px;
            background: rgba(255, 255, 255, 0.14);
            border-radius: 2px;
        }}
        QSlider::sub-page:horizontal {{
            background: {ACCENT};
            border-radius: 2px;
        }}
        QSlider::handle:horizontal {{
            background: {TEXT};
            width: 12px;
            height: 12px;
            margin: -4px 0;
            border-radius: 6px;
        }}
    """
