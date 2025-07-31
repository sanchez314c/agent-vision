#!/usr/bin/env python3

import asyncio
import base64
import mss
from pathlib import Path
from uuid import uuid4
from anthropic import Anthropic
from PIL import Image

class CalculatorTest:
    def __init__(self):
        self.client = Anthropic()
        
    async def take_screenshot(self):
        """Take screenshot and apply compression (like in the actual system)"""
        with mss.mss() as sct:
            screenshot = sct.grab(sct.monitors[1])
            img = Image.frombytes("RGB", screenshot.size, screenshot.rgb)
            
            # Apply the same compression as the real system
            if img.width > 1920:
                ratio = 1920 / img.width
                new_width = 1920
                new_height = int(img.height * ratio)
                img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
            
            # Save as JPEG with compression
            output_path = f"/tmp/calculator_test_{uuid4().hex}.jpg"
            img.save(output_path, 'JPEG', quality=60)
            
            with open(output_path, "rb") as f:
                return base64.b64encode(f.read()).decode(), img.size
    
    def apply_coordinate_scaling(self, x_percent, y_percent, compressed_size):
        """Apply our coordinate scaling fix"""
        import pyautogui
        
        # Get actual screen dimensions
        screen_width, screen_height = pyautogui.size()
        compressed_width, compressed_height = compressed_size
        
        print(f"🖥️ Screen: {screen_width}x{screen_height}")
        print(f"📷 Compressed: {compressed_width}x{compressed_height}")
        
        if screen_width > 1920:
            # Calculate compression ratio
            compression_ratio = 1920 / screen_width
            
            # Convert percentages to compressed image coordinates
            x_compressed = int(compressed_width * float(x_percent))
            y_compressed = int(compressed_height * float(y_percent))
            
            # Scale back up to actual screen coordinates
            x_pixel = int(x_compressed / compression_ratio)
            y_pixel = int(y_compressed / compression_ratio)
            
            print(f"🔄 Scaling: ({x_percent:.3f}, {y_percent:.3f}) → ({x_compressed}, {y_compressed}) → ({x_pixel}, {y_pixel})")
        else:
            # No scaling needed
            x_pixel = int(compressed_width * float(x_percent))
            y_pixel = int(compressed_height * float(y_percent))
            print(f"➡️ Direct: ({x_percent:.3f}, {y_percent:.3f}) → ({x_pixel}, {y_pixel})")
            
        return x_pixel, y_pixel

    async def test_calculator_click(self):
        """Test clicking number 2 in Calculator"""
        print("🔍 Taking screenshot of Calculator...")
        screenshot_b64, compressed_size = await self.take_screenshot()
        
        prompt = """You are controlling a macOS Calculator app. Look at this screenshot and identify the number "2" button.

Respond with JSON only containing the percentage coordinates (0.0 to 1.0) of where to click the "2" button:
{"x": 0.5, "y": 0.6}

Example: if the "2" button is at the center-right of the Calculator window, respond with coordinates like {"x": 0.6, "y": 0.5}"""

        try:
            response = self.client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=100,
                messages=[{
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {
                            "type": "image", 
                            "source": {
                                "type": "base64",
                                "media_type": "image/jpeg",
                                "data": screenshot_b64
                            }
                        }
                    ]
                }]
            )
            
            response_text = response.content[0].text.strip()
            print(f"🤖 Claude response: {response_text}")
            
            # Parse coordinates
            import json
            import re
            json_match = re.search(r'\{[^}]*\}', response_text)
            if json_match:
                coords = json.loads(json_match.group())
                x_percent = coords["x"]
                y_percent = coords["y"]
                
                print(f"📍 Target percentages: ({x_percent:.3f}, {y_percent:.3f})")
                
                # Apply our coordinate scaling fix
                x_pixel, y_pixel = self.apply_coordinate_scaling(x_percent, y_percent, compressed_size)
                
                print(f"🖱️ Clicking Calculator '2' button at ({x_pixel}, {y_pixel})")
                
                # Execute click using cliclick
                cmd = f"cliclick c:{x_pixel},{y_pixel}"
                process = await asyncio.create_subprocess_shell(cmd)
                await process.communicate()
                
                print("✅ Click executed! Check if '2' appeared in Calculator.")
                
            else:
                print("❌ Could not parse coordinates from response")
                
        except Exception as e:
            print(f"❌ Error: {e}")

async def main():
    print("🧮 Testing Calculator Coordinate Scaling Fix")
    print("📋 Make sure Calculator app is open and visible")
    
    # Give user time to prepare
    await asyncio.sleep(2)
    
    test = CalculatorTest()
    await test.test_calculator_click()

if __name__ == "__main__":
    asyncio.run(main())