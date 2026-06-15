import pyautogui
import time

pyautogui.FAILSAFE = True       # move mouse to top-left corner to abort
pyautogui.PAUSE = 0.05          # small pause between actions for stability

class MouseController:

    @staticmethod
    def move(x: int, y: int, duration: float = 0.3):
        pyautogui.moveTo(x, y, duration=duration)

    @staticmethod
    def click(x: int = None, y: int = None, button: str = "left", clicks: int = 1):
        if x is not None and y is not None:
            pyautogui.click(x, y, button=button, clicks=clicks, interval=0.1)
        else:
            pyautogui.click(button=button, clicks=clicks)

    @staticmethod
    def right_click(x: int = None, y: int = None):
        if x and y:
            pyautogui.rightClick(x, y)
        else:
            pyautogui.rightClick()

    @staticmethod
    def double_click(x: int, y: int):
        pyautogui.doubleClick(x, y)

    @staticmethod
    def drag(x1: int, y1: int, x2: int, y2: int, duration: float = 0.5):
        pyautogui.dragTo(x2, y2, duration=duration, button="left")

    @staticmethod
    def scroll(x: int, y: int, amount: int):
        pyautogui.scroll(amount, x=x, y=y)

    @staticmethod
    def get_position() -> tuple[int, int]:
        return pyautogui.position()


class KeyboardController:

    @staticmethod
    def type_text(text: str, interval: float = 0.02):
        pyautogui.typewrite(text, interval=interval)

    @staticmethod
    def press(key: str):
        pyautogui.press(key)

    @staticmethod
    def hotkey(*keys: str):
        pyautogui.hotkey(*keys)

    @staticmethod
    def key_down(key: str):
        pyautogui.keyDown(key)

    @staticmethod
    def key_up(key: str):
        pyautogui.keyUp(key)

    # Predefined common shortcuts
    @staticmethod
    def copy():
        pyautogui.hotkey("ctrl", "c")

    @staticmethod
    def paste():
        pyautogui.hotkey("ctrl", "v")

    @staticmethod
    def undo():
        pyautogui.hotkey("ctrl", "z")

    @staticmethod
    def select_all():
        pyautogui.hotkey("ctrl", "a")

    @staticmethod
    def save():
        pyautogui.hotkey("ctrl", "s")

    @staticmethod
    def open_file_dialog():
        pyautogui.hotkey("ctrl", "o")

    @staticmethod
    def close_window():
        pyautogui.hotkey("alt", "F4")

    @staticmethod
    def switch_window():
        pyautogui.hotkey("alt", "tab")

    @staticmethod
    def open_start_menu():
        pyautogui.press("win")