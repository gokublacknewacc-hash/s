from __future__ import annotations
import ctypes, os, threading, logging
from PySide6.QtCore import QObject, Signal
from app.core.keys import vk_to_key_name

log = logging.getLogger(__name__)

class GlobalKeyboardHook(QObject):
    keyPressed = Signal(str)
    keyReleased = Signal(str)
    error = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._thread = None
        self._stop = threading.Event()
        self._hook = None

    def start(self):
        if os.name != "nt":
            log.warning("Global keyboard hook requires Windows")
            return
        if self._thread and self._thread.is_alive():
            return
        self._stop.clear()
        self._thread = threading.Thread(target=self._run, name="KeyboardHook", daemon=False)
        self._thread.start()

    def _run(self):
        try:
            import ctypes.wintypes as wt
            user32 = ctypes.windll.user32
            kernel32 = ctypes.windll.kernel32
            WH_KEYBOARD_LL = 13
            WM_KEYDOWN, WM_KEYUP, WM_SYSKEYDOWN, WM_SYSKEYUP = 0x100, 0x101, 0x104, 0x105

            class KBDLLHOOKSTRUCT(ctypes.Structure):
                _fields_ = [("vkCode", wt.DWORD), ("scanCode", wt.DWORD),
                            ("flags", wt.DWORD), ("time", wt.DWORD),
                            ("dwExtraInfo", ctypes.c_void_p)]

            LowLevelKeyboardProc = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_int, wt.WPARAM, wt.LPARAM)

            def callback(nCode, wParam, lParam):
                if nCode == 0:
                    data = ctypes.cast(lParam, ctypes.POINTER(KBDLLHOOKSTRUCT)).contents
                    name = vk_to_key_name(int(data.vkCode))
                    if wParam in (WM_KEYDOWN, WM_SYSKEYDOWN):
                        self.keyPressed.emit(name)
                    elif wParam in (WM_KEYUP, WM_SYSKEYUP):
                        self.keyReleased.emit(name)
                return user32.CallNextHookEx(self._hook, nCode, wParam, lParam)

            self._callback = LowLevelKeyboardProc(callback)
            self._hook = user32.SetWindowsHookExW(WH_KEYBOARD_LL, self._callback, kernel32.GetModuleHandleW(None), 0)
            if not self._hook:
                raise ctypes.WinError()
            msg = wt.MSG()
            while not self._stop.is_set() and user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
                user32.TranslateMessage(ctypes.byref(msg))
                user32.DispatchMessageW(ctypes.byref(msg))
        except Exception as e:
            log.exception("Keyboard hook failed")
            self.error.emit(str(e))
        finally:
            if self._hook:
                ctypes.windll.user32.UnhookWindowsHookEx(self._hook)
                self._hook = None

    def stop(self):
        self._stop.set()
        if os.name == "nt" and self._thread and self._thread.is_alive():
            if self._hook:
                ctypes.windll.user32.PostThreadMessageW(
                    ctypes.windll.kernel32.GetThreadId(self._thread.native_id), 0x0012, 0, 0
                )
            self._thread.join(timeout=2)
        self._thread = None
