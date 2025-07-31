import pyautogui
import platform
import time
import math

from operate.utils.misc import convert_percent_to_decimal


class OperatingSystem:
    def write(self, content):
        try:
            content = content.replace("\\n", "\n")
            for char in content:
                pyautogui.write(char)
                time.sleep(0.05)
        except Exception as e:
            print("[OperatingSystem][write] error:", e)

    def press(self, keys):
        try:
            for key in keys:
                pyautogui.keyDown(key)
            time.sleep(0.1)
            for key in keys:
                pyautogui.keyUp(key)
        except Exception as e:
            print("[OperatingSystem][press] error:", e)

    def mouse(self, click_detail):
        try:
            print(f"[MOUSE] Raw click_detail: {click_detail}")
            x_raw = click_detail.get("x")
            y_raw = click_detail.get("y")
            print(f"[MOUSE] Raw coordinates: x={x_raw}, y={y_raw}")
            
            x = convert_percent_to_decimal(x_raw)
            y = convert_percent_to_decimal(y_raw)
            print(f"[MOUSE] Converted coordinates: x={x}, y={y}")

            if click_detail and isinstance(x, float) and isinstance(y, float):
                self.click_at_percentage(x, y)
            else:
                print(f"[MOUSE] Invalid coordinate types: x={type(x)}, y={type(y)}")

        except Exception as e:
            print("[OperatingSystem][mouse] error:", e)

    def click_at_percentage(
        self,
        x_percentage,
        y_percentage,
        duration=0.2,
        circle_radius=10,
        circle_duration=0.1,
    ):
        try:
            # Get actual screen dimensions
            screen_width, screen_height = pyautogui.size()
            
            # Convert percentages to pixel coordinates on actual screen
            x_pixel = int(screen_width * float(x_percentage))
            y_pixel = int(screen_height * float(y_percentage))
            
            print(f"[CLICK] Screen: {screen_width}x{screen_height}")
            print(f"[CLICK] Percentages: x={x_percentage:.3f}, y={y_percentage:.3f}")  
            print(f"[CLICK] Pixels: x={x_pixel}, y={y_pixel}")

            # Move to position and click
            pyautogui.moveTo(x_pixel, y_pixel, duration=duration)
            pyautogui.click(x_pixel, y_pixel)
            print(f"[CLICK] SUCCESS at ({x_pixel}, {y_pixel})")
            
        except Exception as e:
            print(f"[CLICK] ERROR: {e}")