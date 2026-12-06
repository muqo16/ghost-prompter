"""
Windows Screen Capture Invisibility (Stealth Mode) & Click-Through Module
Uses Windows Win32 API SetWindowDisplayAffinity to exclude the prompter window
from screen recordings, and SetWindowLongPtr for Click-Through mouse transparency.
"""

import sys
import ctypes
from ctypes import wintypes

# Win32 Constants
WDA_NONE = 0x00000000
WDA_MONITOR = 0x00000001
WDA_EXCLUDEFROMCAPTURE = 0x00000011  # Windows 10 Version 2004+ / Windows 11

GWL_EXSTYLE = -20
WS_EX_TRANSPARENT = 0x00000020
WS_EX_LAYERED = 0x00080000

WM_HOTKEY = 0x0312
MOD_ALT = 0x0001
MOD_CONTROL = 0x0002
MOD_WIN = 0x0008
MOD_SHIFT = 0x0004
MOD_NOREPEAT = 0x4000
VK_F8 = 0x77

user32 = None
if sys.platform == "win32":
    try:
        user32 = ctypes.windll.user32
        
        user32.SetWindowDisplayAffinity.argtypes = [wintypes.HWND, wintypes.DWORD]
        user32.SetWindowDisplayAffinity.restype = wintypes.BOOL
        
        user32.GetWindowDisplayAffinity.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
        user32.GetWindowDisplayAffinity.restype = wintypes.BOOL

        user32.RegisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int, wintypes.UINT, wintypes.UINT]
        user32.RegisterHotKey.restype = wintypes.BOOL
        user32.UnregisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int]
        user32.UnregisterHotKey.restype = wintypes.BOOL

        # 64-bit and 32-bit window long pointer functions
        if hasattr(user32, "GetWindowLongPtrW"):
            user32.GetWindowLongPtrW.argtypes = [wintypes.HWND, ctypes.c_int]
            user32.GetWindowLongPtrW.restype = ctypes.c_ssize_t
            user32.SetWindowLongPtrW.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_ssize_t]
            user32.SetWindowLongPtrW.restype = ctypes.c_ssize_t
            _get_long = user32.GetWindowLongPtrW
            _set_long = user32.SetWindowLongPtrW
        else:
            user32.GetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int]
            user32.GetWindowLongW.restype = wintypes.LONG
            user32.SetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int, wintypes.LONG]
            user32.SetWindowLongW.restype = wintypes.LONG
            _get_long = user32.GetWindowLongW
            _set_long = user32.SetWindowLongW

    except Exception as e:
        print(f"[Stealth] Win32 init warning: {e}")


def parse_hotkey(text: str):
    """
    Parses a portable key string such as "F8", "Ctrl+Shift+F8" or "Ctrl+Alt+K".
    Returns (modifiers, virtual_key) or None if it cannot be used as a global hotkey.
    """
    if not text:
        return None
    mods = 0
    vk = None
    for part in [p.strip() for p in text.split("+") if p.strip()]:
        low = part.lower()
        if low in ("ctrl", "control"):
            mods |= MOD_CONTROL
        elif low == "shift":
            mods |= MOD_SHIFT
        elif low == "alt":
            mods |= MOD_ALT
        elif low in ("meta", "win"):
            mods |= MOD_WIN
        elif low.startswith("f") and low[1:].isdigit() and 1 <= int(low[1:]) <= 24:
            vk = 0x70 + int(low[1:]) - 1
        elif len(part) == 1 and (part.isalpha() or part.isdigit()):
            vk = ord(part.upper())
        else:
            return None
    if vk is None:
        return None
    return mods, vk


def is_stealth_supported() -> bool:
    """Returns True if running on Windows with SetWindowDisplayAffinity support."""
    return user32 is not None and hasattr(user32, "SetWindowDisplayAffinity")


def set_stealth_mode(hwnd: int, enable: bool = True) -> bool:
    """
    Toggles stealth mode for the given window handle.
    When enable is True, sets WDA_EXCLUDEFROMCAPTURE (0x11) so screen recorders
    will not capture this window at all.
    """
    if not is_stealth_supported() or not hwnd:
        return False

    try:
        if enable:
            res = user32.SetWindowDisplayAffinity(hwnd, WDA_EXCLUDEFROMCAPTURE)
            if not res:
                res = user32.SetWindowDisplayAffinity(hwnd, WDA_MONITOR)
            return bool(res)
        else:
            res = user32.SetWindowDisplayAffinity(hwnd, WDA_NONE)
            return bool(res)
    except Exception as e:
        print(f"[Stealth] Error setting display affinity: {e}")
        return False


def set_click_through(hwnd: int, enable: bool = True) -> bool:
    """
    Toggles mouse click-through for the given window handle.
    When enable is True, mouse clicks pass directly to the application behind it.
    """
    if user32 is None or not hwnd:
        return False
    try:
        style = _get_long(hwnd, GWL_EXSTYLE)
        if enable:
            new_style = style | WS_EX_TRANSPARENT | WS_EX_LAYERED
        else:
            new_style = style & ~WS_EX_TRANSPARENT
        _set_long(hwnd, GWL_EXSTYLE, new_style)
        return True
    except Exception as e:
        print(f"[Stealth] Error setting click-through: {e}")
        return False


def register_global_hotkey(hwnd: int, hotkey_id: int, vk: int = VK_F8, modifiers: int = MOD_NOREPEAT) -> bool:
    """Registers a system-wide Windows hotkey so F8 works even in click-through mode."""
    if user32 is None or not hwnd or not hasattr(user32, "RegisterHotKey"):
        return False
    try:
        return bool(user32.RegisterHotKey(hwnd, hotkey_id, modifiers, vk))
    except Exception as e:
        print(f"[Stealth] Error registering global hotkey: {e}")
        return False


def unregister_global_hotkey(hwnd: int, hotkey_id: int) -> bool:
    """Unregisters a previously registered system-wide Windows hotkey."""
    if user32 is None or not hwnd or not hasattr(user32, "UnregisterHotKey"):
        return False
    try:
        return bool(user32.UnregisterHotKey(hwnd, hotkey_id))
    except Exception as e:
        print(f"[Stealth] Error unregistering global hotkey: {e}")
        return False
