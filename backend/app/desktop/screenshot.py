import pyautogui
import numpy as np
from PIL import Image
import base64
import io
import time

class ScreenshotCapture:

    @staticmethod
    def capture_full() -> Image.Image:
        screenshot = pyautogui.screenshot()
        return screenshot

    @staticmethod
    def capture_region(x: int, y: int, width: int, height: int) -> Image.Image:
        screenshot = pyautogui.screenshot(region=(x, y, width, height))
        return screenshot

    @staticmethod
    def to_base64(image: Image.Image) -> str:
        buffer = io.BytesIO()
        image.save(buffer, format="PNG")
        return base64.b64encode(buffer.getvalue()).decode()

    @staticmethod
    def save(image: Image.Image, path: str):
        image.save(path)

    @staticmethod
    def get_screen_size() -> tuple[int, int]:
        return pyautogui.size()

    @staticmethod
    def find_element_on_screen(image_path: str, confidence: float = 0.8):
        """Locate a UI element by image matching."""
        try:
            location = pyautogui.locateOnScreen(image_path, confidence=confidence)
            if location:
                center = pyautogui.center(location)
                return {"found": True, "x": center.x, "y": center.y, "region": location}
        except Exception as e:
            pass
        return {"found": False}