#!/usr/bin/env python3
"""
Screenshot capture and processing module
Extracted and enhanced from CODE-X1 vision-tools.ts
"""
import asyncio
import base64
import io
import os
import platform
import subprocess
from pathlib import Path
from typing import Optional, Tuple, Union
from uuid import uuid4

import numpy as np
from PIL import Image


class ScreenCapture:
    """Advanced screenshot capture with optimization and cross-platform support"""
    
    def __init__(self, 
                 output_dir: Optional[str] = None,
                 max_pixels: int = 768_000,
                 quality: int = 75,
                 format: str = "PNG"):
        """
        Initialize screen capture system
        
        Args:
            output_dir: Directory to save screenshots (default: /tmp/vision_screenshots)
            max_pixels: Maximum pixels for compression
            quality: JPEG quality (1-100)
            format: Image format (PNG, JPEG)
        """
        self.output_dir = Path(output_dir or "/tmp/vision_screenshots")
        self.max_pixels = max_pixels
        self.quality = quality
        self.format = format.upper()
        self.platform = platform.system().lower()
        
        # Ensure output directory exists
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
    async def take_screenshot(self, 
                            filename: Optional[str] = None,
                            compress: bool = True) -> str:
        """
        Take a screenshot and save to file
        
        Args:
            filename: Custom filename (default: auto-generated)
            compress: Whether to compress the image
            
        Returns:
            Path to the saved screenshot
        """
        if filename is None:
            timestamp = int(asyncio.get_event_loop().time() * 1000)
            filename = f"screenshot_{timestamp}.{self.format.lower()}"
            
        filepath = self.output_dir / filename
        
        try:
            if self.platform == "darwin":  # macOS
                await self._capture_macos(str(filepath))
            elif self.platform == "linux":
                await self._capture_linux(str(filepath))
            elif self.platform == "windows":
                await self._capture_windows(str(filepath))
            else:
                # Fallback to PIL/pyautogui
                await self._capture_fallback(str(filepath))
                
            # Apply compression if requested
            if compress:
                await self._compress_image(str(filepath))
                
            return str(filepath)
            
        except Exception as e:
            raise RuntimeError(f"Screenshot capture failed: {e}")
    
    async def _capture_macos(self, filepath: str) -> None:
        """Capture screenshot on macOS using MSS (screencapture is broken)"""
        try:
            import mss
            with mss.mss() as sct:
                # Capture all monitors
                monitor = sct.monitors[0]  # All monitors
                screenshot = sct.grab(monitor)
                mss.tools.to_png(screenshot.rgb, screenshot.size, output=filepath)
        except ImportError:
            # Fallback to screencapture if MSS not available
            process = await asyncio.create_subprocess_exec(
                "screencapture", "-C", "-x", filepath,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await process.communicate()
            
            if process.returncode != 0:
                raise RuntimeError(f"screencapture failed: {stderr.decode()}")
    
    async def _capture_linux(self, filepath: str) -> None:
        """Capture screenshot on Linux using various methods"""
        # Try different screenshot tools in order of preference
        tools = [
            ["gnome-screenshot", "-f", filepath],
            ["scrot", filepath],
            ["import", "-window", "root", filepath],  # ImageMagick
            ["xwd", "-root", "-out", filepath]
        ]
        
        for tool in tools:
            try:
                process = await asyncio.create_subprocess_exec(
                    *tool,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE
                )
                stdout, stderr = await process.communicate()
                
                if process.returncode == 0:
                    return
                    
            except FileNotFoundError:
                continue  # Tool not found, try next
                
        # Fallback to Python-based capture
        await self._capture_fallback(filepath)
    
    async def _capture_windows(self, filepath: str) -> None:
        """Capture screenshot on Windows"""
        # Use PowerShell for Windows screenshot
        script = f"""
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
$Screen = [System.Windows.Forms.SystemInformation]::VirtualScreen
$bitmap = New-Object System.Drawing.Bitmap $Screen.Width, $Screen.Height
$graphics = [System.Drawing.Graphics]::FromImage($bitmap)
$graphics.CopyFromScreen($Screen.Left, $Screen.Top, 0, 0, $bitmap.Size)
$bitmap.Save("{filepath}")
$graphics.Dispose()
$bitmap.Dispose()
"""
        
        process = await asyncio.create_subprocess_exec(
            "powershell", "-Command", script,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        stdout, stderr = await process.communicate()
        
        if process.returncode != 0:
            await self._capture_fallback(filepath)
    
    async def _capture_fallback(self, filepath: str) -> None:
        """Fallback screenshot method using PIL/pyautogui"""
        try:
            import pyautogui
            screenshot = pyautogui.screenshot()
            screenshot.save(filepath)
        except ImportError:
            try:
                import mss
                with mss.mss() as sct:
                    # Capture all monitors
                    monitor = sct.monitors[0]  # All monitors
                    screenshot = sct.grab(monitor)
                    mss.tools.to_png(screenshot.rgb, screenshot.size, output=filepath)
            except ImportError:
                raise RuntimeError("No screenshot method available. Install pyautogui or mss.")
    
    async def _compress_image(self, filepath: str) -> None:
        """Compress image to reduce file size and token usage"""
        try:
            with Image.open(filepath) as img:
                # Calculate new dimensions while preserving aspect ratio
                width, height = img.size
                total_pixels = width * height
                
                if total_pixels > self.max_pixels:
                    ratio = (self.max_pixels / total_pixels) ** 0.5
                    new_width = int(width * ratio)
                    new_height = int(height * ratio)
                    
                    # Resize image
                    img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
                
                # Convert to RGB if necessary (for JPEG)
                if self.format == "JPEG" and img.mode in ("RGBA", "P"):
                    background = Image.new("RGB", img.size, (255, 255, 255))
                    background.paste(img, mask=img.split()[-1] if img.mode == "RGBA" else None)
                    img = background
                
                # Save with compression
                save_kwargs = {"format": self.format}
                if self.format == "JPEG":
                    save_kwargs["quality"] = self.quality
                    save_kwargs["optimize"] = True
                elif self.format == "PNG":
                    save_kwargs["optimize"] = True
                    
                img.save(filepath, **save_kwargs)
                
        except Exception as e:
            # If compression fails, keep original
            print(f"Warning: Image compression failed: {e}")
    
    async def get_base64(self, filepath: str) -> str:
        """Convert screenshot to base64 string"""
        try:
            with open(filepath, "rb") as f:
                image_data = f.read()
            return base64.b64encode(image_data).decode("utf-8")
        except Exception as e:
            raise RuntimeError(f"Failed to convert image to base64: {e}")
    
    async def get_image_info(self, filepath: str) -> dict:
        """Get information about the screenshot"""
        try:
            with Image.open(filepath) as img:
                return {
                    "filepath": filepath,
                    "format": img.format,
                    "mode": img.mode,
                    "size": img.size,
                    "width": img.size[0],
                    "height": img.size[1],
                    "file_size": os.path.getsize(filepath)
                }
        except Exception as e:
            raise RuntimeError(f"Failed to get image info: {e}")
    
    def get_screen_size(self) -> Tuple[int, int]:
        """Get screen resolution"""
        try:
            if self.platform == "darwin":
                # macOS
                result = subprocess.run(
                    ["system_profiler", "SPDisplaysDataType"],
                    capture_output=True, text=True
                )
                for line in result.stdout.split('\n'):
                    if 'Resolution:' in line:
                        parts = line.split('Resolution:')[1].strip().split(' x ')
                        if len(parts) >= 2:
                            width = int(parts[0].strip())
                            height = int(parts[1].split()[0].strip())
                            return width, height
            else:
                # Fallback to pyautogui
                import pyautogui
                return pyautogui.size()
        except:
            pass
        
        # Default fallback
        return 1920, 1080
    
    async def cleanup_old_screenshots(self, max_age_hours: int = 24) -> int:
        """Clean up old screenshots"""
        import time
        
        current_time = time.time()
        max_age_seconds = max_age_hours * 3600
        removed_count = 0
        
        for filepath in self.output_dir.glob("screenshot_*"):
            try:
                if current_time - filepath.stat().st_mtime > max_age_seconds:
                    filepath.unlink()
                    removed_count += 1
            except Exception:
                continue  # Skip files that can't be processed
                
        return removed_count


# Convenience functions for backward compatibility
async def take_screenshot(filepath: Optional[str] = None) -> str:
    """Quick screenshot function"""
    capture = ScreenCapture()
    return await capture.take_screenshot(filepath)

async def screenshot_to_base64(filepath: Optional[str] = None) -> str:
    """Take screenshot and return as base64"""
    capture = ScreenCapture()
    screenshot_path = await capture.take_screenshot(filepath)
    return await capture.get_base64(screenshot_path)