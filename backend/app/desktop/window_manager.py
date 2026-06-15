import subprocess
import ctypes
import pyautogui
import time

user32 = ctypes.windll.user32

class WindowManager:

    @staticmethod
    def get_active_window_title() -> str:
        hwnd = user32.GetForegroundWindow()
        length = user32.GetWindowTextLengthW(hwnd)
        buf = ctypes.create_unicode_buffer(length + 1)
        user32.GetWindowTextW(hwnd, buf, length + 1)
        return buf.value

    @staticmethod
    def minimize_active():
        pyautogui.hotkey("win", "down")

    @staticmethod
    def maximize_active():
        pyautogui.hotkey("win", "up")

    @staticmethod
    def open_app(app_name: str):
        """Open an application by name via Windows search."""
        pyautogui.press("win")
        time.sleep(0.5)
        pyautogui.typewrite(app_name, interval=0.05)
        time.sleep(0.8)
        pyautogui.press("enter")

    @staticmethod
    def open_run_dialog(command: str):
        """Run a command via Win+R."""
        pyautogui.hotkey("win", "r")
        time.sleep(0.4)
        pyautogui.typewrite(command, interval=0.05)
        pyautogui.press("enter")

    @staticmethod
    def take_to_desktop():
        pyautogui.hotkey("win", "d")

    @staticmethod
    def open_task_manager():
        pyautogui.hotkey("ctrl", "shift", "esc")

    @staticmethod
    def open_explorer(path: str = None):
        if path:
            subprocess.Popen(f'explorer "{path}"')
        else:
            subprocess.Popen("explorer")

    @staticmethod
    def list_open_windows() -> list[str]:
        """Return titles of all visible windows."""
        windows = []
        def callback(hwnd, extra):
            if user32.IsWindowVisible(hwnd):
                length = user32.GetWindowTextLengthW(hwnd)
                if length > 0:
                    buf = ctypes.create_unicode_buffer(length + 1)
                    user32.GetWindowTextW(hwnd, buf, length + 1)
                    windows.append(buf.value)
        import ctypes
        WNDENUMPROC = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_int))
        user32.EnumWindows(WNDENUMPROC(callback), 0)
        return windows