#!/usr/bin/env python3
"""
Desktop Automation Module
Extracted and enhanced from CODE-X1 vision-tools.ts
Cross-platform desktop automation capabilities
"""
import asyncio
import platform
import subprocess
from typing import List, Optional, Tuple

import structlog


logger = structlog.get_logger(__name__)


class Automation:
    """Cross-platform desktop automation system with coordinate scaling fix"""
    
    def __init__(self, delay: float = 0.5):
        """
        Initialize automation system
        
        Args:
            delay: Default delay between actions (seconds)
        """
        self.delay = delay
        self.platform = platform.system().lower()
        
        # Get screen dimensions for coordinate scaling
        try:
            import pyautogui
            self.screen_width, self.screen_height = pyautogui.size()
        except ImportError:
            self.screen_width, self.screen_height = 1920, 1080  # Default fallback
            
        logger.info("Automation initialized", platform=self.platform, 
                   screen_size=f"{self.screen_width}x{self.screen_height}")
    
    def scale_coordinates(self, x_percent: float, y_percent: float, compressed_size: Tuple[int, int]) -> Tuple[int, int]:
        """
        Apply coordinate scaling fix for accurate clicks when Claude sees compressed images
        
        Args:
            x_percent: X coordinate as percentage (0.0 to 1.0)
            y_percent: Y coordinate as percentage (0.0 to 1.0) 
            compressed_size: Size of compressed image Claude sees (width, height)
            
        Returns:
            Tuple of actual pixel coordinates (x, y)
        """
        compressed_width, compressed_height = compressed_size
        
        if self.screen_width > 1920:
            # Screen is high-res but Claude sees compressed image
            compression_ratio = 1920 / self.screen_width
            
            # Convert percentages to compressed image coordinates
            x_compressed = int(compressed_width * x_percent)
            y_compressed = int(compressed_height * y_percent)
            
            # Scale back up to actual screen coordinates
            x_pixel = int(x_compressed / compression_ratio)
            y_pixel = int(y_compressed / compression_ratio)
            
            logger.debug("Coordinate scaling applied", 
                        percent=(x_percent, y_percent),
                        compressed=(x_compressed, y_compressed),
                        final=(x_pixel, y_pixel))
        else:
            # No scaling needed for low-res screens
            x_pixel = int(compressed_width * x_percent)
            y_pixel = int(compressed_height * y_percent)
            
        return x_pixel, y_pixel
    
    async def click_at(self, x: int, y: int, button: str = "left") -> None:
        """
        Click at specific coordinates
        
        Args:
            x: X coordinate
            y: Y coordinate  
            button: Mouse button ("left", "right", "middle")
        """
        try:
            if self.platform == "darwin":  # macOS
                await self._click_macos(x, y, button)
            elif self.platform == "linux":
                await self._click_linux(x, y, button)
            elif self.platform == "windows":
                await self._click_windows(x, y, button)
            else:
                await self._click_fallback(x, y, button)
                
            await asyncio.sleep(self.delay)
            logger.debug("Click executed", x=x, y=y, button=button)
            
        except Exception as e:
            logger.error("Click failed", error=str(e), x=x, y=y)
            raise RuntimeError(f"Click failed at ({x}, {y}): {e}")
    
    async def _click_macos(self, x: int, y: int, button: str) -> None:
        """Click using macOS native tools"""
        if button == "left":
            script = f'tell application "System Events" to click at {{{x}, {y}}}'
        elif button == "right":
            script = f'tell application "System Events" to right click at {{{x}, {y}}}'
        else:
            # For middle click, use cliclick if available, otherwise AppleScript workaround
            try:
                process = await asyncio.create_subprocess_exec(
                    "cliclick", f"c:{x},{y}" if button == "left" else f"rc:{x},{y}",
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE
                )
                await process.communicate()
                return
            except FileNotFoundError:
                script = f'tell application "System Events" to click at {{{x}, {y}}}'
        
        process = await asyncio.create_subprocess_exec(
            "osascript", "-e", script,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        stdout, stderr = await process.communicate()
        
        if process.returncode != 0:
            raise RuntimeError(f"AppleScript click failed: {stderr.decode()}")
    
    async def _click_linux(self, x: int, y: int, button: str) -> None:
        """Click using Linux tools"""
        button_map = {"left": "1", "middle": "2", "right": "3"}
        button_num = button_map.get(button, "1")
        
        # Try xdotool first
        try:
            process = await asyncio.create_subprocess_exec(
                "xdotool", "mousemove", str(x), str(y), "click", button_num,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await process.communicate()
            
            if process.returncode == 0:
                return
        except FileNotFoundError:
            pass
        
        # Fallback to xte
        try:
            move_cmd = f"mousemove {x} {y}"
            click_cmd = f"mouseclick {button_num}"
            
            for cmd in [move_cmd, click_cmd]:
                process = await asyncio.create_subprocess_exec(
                    "xte", cmd,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE
                )
                await process.communicate()
        except FileNotFoundError:
            await self._click_fallback(x, y, button)
    
    async def _click_windows(self, x: int, y: int, button: str) -> None:
        """Click using Windows tools"""
        button_map = {
            "left": "MOUSEEVENTF_LEFTDOWN | MOUSEEVENTF_LEFTUP",
            "right": "MOUSEEVENTF_RIGHTDOWN | MOUSEEVENTF_RIGHTUP", 
            "middle": "MOUSEEVENTF_MIDDLEDOWN | MOUSEEVENTF_MIDDLEUP"
        }
        
        script = f"""
Add-Type -AssemblyName System.Windows.Forms
[System.Windows.Forms.Cursor]::Position = New-Object System.Drawing.Point({x}, {y})
Add-Type -TypeDefinition '
using System;
using System.Runtime.InteropServices;
public class Mouse {{
    [DllImport("user32.dll")]
    public static extern void mouse_event(uint dwFlags, uint dx, uint dy, uint dwData, UIntPtr dwExtraInfo);
    public const uint MOUSEEVENTF_LEFTDOWN = 0x02;
    public const uint MOUSEEVENTF_LEFTUP = 0x04;
    public const uint MOUSEEVENTF_RIGHTDOWN = 0x08;
    public const uint MOUSEEVENTF_RIGHTUP = 0x10;
    public const uint MOUSEEVENTF_MIDDLEDOWN = 0x20;
    public const uint MOUSEEVENTF_MIDDLEUP = 0x40;
}}'
"""
        
        if button == "left":
            script += "[Mouse]::mouse_event([Mouse]::MOUSEEVENTF_LEFTDOWN -bor [Mouse]::MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)"
        elif button == "right":
            script += "[Mouse]::mouse_event([Mouse]::MOUSEEVENTF_RIGHTDOWN -bor [Mouse]::MOUSEEVENTF_RIGHTUP, 0, 0, 0, 0)"
        else:  # middle
            script += "[Mouse]::mouse_event([Mouse]::MOUSEEVENTF_MIDDLEDOWN -bor [Mouse]::MOUSEEVENTF_MIDDLEUP, 0, 0, 0, 0)"
        
        process = await asyncio.create_subprocess_exec(
            "powershell", "-Command", script,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        stdout, stderr = await process.communicate()
        
        if process.returncode != 0:
            await self._click_fallback(x, y, button)
    
    async def _click_fallback(self, x: int, y: int, button: str) -> None:
        """Fallback click using Python libraries"""
        try:
            import pyautogui
            pyautogui.click(x, y, button=button)
        except ImportError:
            try:
                from pynput.mouse import Button, Listener
                from pynput import mouse
                
                button_map = {
                    "left": Button.left,
                    "right": Button.right,
                    "middle": Button.middle
                }
                
                mouse_controller = mouse.Controller()
                mouse_controller.position = (x, y)
                mouse_controller.click(button_map.get(button, Button.left))
                
            except ImportError:
                raise RuntimeError("No mouse automation library available")
    
    async def double_click_at(self, x: int, y: int) -> None:
        """Double-click at coordinates"""
        await self.click_at(x, y)
        await asyncio.sleep(0.1)  # Short delay between clicks
        await self.click_at(x, y)
    
    async def drag_to(self, start_x: int, start_y: int, end_x: int, end_y: int) -> None:
        """Drag from start coordinates to end coordinates"""
        try:
            if self.platform == "darwin":
                await self._drag_macos(start_x, start_y, end_x, end_y)
            elif self.platform == "linux":
                await self._drag_linux(start_x, start_y, end_x, end_y)
            elif self.platform == "windows":
                await self._drag_windows(start_x, start_y, end_x, end_y)
            else:
                await self._drag_fallback(start_x, start_y, end_x, end_y)
                
            await asyncio.sleep(self.delay)
            logger.debug("Drag executed", start=(start_x, start_y), end=(end_x, end_y))
            
        except Exception as e:
            logger.error("Drag failed", error=str(e))
            raise RuntimeError(f"Drag failed: {e}")
    
    async def _drag_macos(self, start_x: int, start_y: int, end_x: int, end_y: int) -> None:
        """Drag using macOS tools"""
        try:
            # Use cliclick for smooth dragging
            process = await asyncio.create_subprocess_exec(
                "cliclick", f"dd:{start_x},{start_y}", f"du:{end_x},{end_y}",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            await process.communicate()
        except FileNotFoundError:
            # Fallback to AppleScript
            script = f"""
tell application "System Events"
    set startPoint to {{{start_x}, {start_y}}}
    set endPoint to {{{end_x}, {end_y}}}
    
    mouse down at startPoint
    delay 0.1
    mouse up at endPoint
end tell
"""
            process = await asyncio.create_subprocess_exec(
                "osascript", "-e", script,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            await process.communicate()
    
    async def _drag_linux(self, start_x: int, start_y: int, end_x: int, end_y: int) -> None:
        """Drag using Linux tools"""
        try:
            # Use xdotool
            commands = [
                ["xdotool", "mousemove", str(start_x), str(start_y)],
                ["xdotool", "mousedown", "1"],
                ["xdotool", "mousemove", str(end_x), str(end_y)],
                ["xdotool", "mouseup", "1"]
            ]
            
            for cmd in commands:
                process = await asyncio.create_subprocess_exec(
                    *cmd,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE
                )
                await process.communicate()
                await asyncio.sleep(0.05)  # Small delay between commands
                
        except FileNotFoundError:
            await self._drag_fallback(start_x, start_y, end_x, end_y)
    
    async def _drag_windows(self, start_x: int, start_y: int, end_x: int, end_y: int) -> None:
        """Drag using Windows tools"""
        script = f"""
Add-Type -AssemblyName System.Windows.Forms
Add-Type -TypeDefinition '
using System;
using System.Runtime.InteropServices;
public class Mouse {{
    [DllImport("user32.dll")]
    public static extern void mouse_event(uint dwFlags, uint dx, uint dy, uint dwData, UIntPtr dwExtraInfo);
    [DllImport("user32.dll")]
    public static extern bool SetCursorPos(int X, int Y);
    public const uint MOUSEEVENTF_LEFTDOWN = 0x02;
    public const uint MOUSEEVENTF_LEFTUP = 0x04;
}}'

[Mouse]::SetCursorPos({start_x}, {start_y})
[Mouse]::mouse_event([Mouse]::MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
Start-Sleep -Milliseconds 100
[Mouse]::SetCursorPos({end_x}, {end_y})
[Mouse]::mouse_event([Mouse]::MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
"""
        
        process = await asyncio.create_subprocess_exec(
            "powershell", "-Command", script,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        await process.communicate()
    
    async def _drag_fallback(self, start_x: int, start_y: int, end_x: int, end_y: int) -> None:
        """Fallback drag using Python libraries"""
        try:
            import pyautogui
            pyautogui.drag(end_x - start_x, end_y - start_y, 
                          duration=0.5, mouseDownUp=False)
        except ImportError:
            # Manual drag with pynput
            try:
                from pynput import mouse
                from pynput.mouse import Button
                
                mouse_controller = mouse.Controller()
                mouse_controller.position = (start_x, start_y)
                mouse_controller.press(Button.left)
                
                await asyncio.sleep(0.1)
                
                mouse_controller.position = (end_x, end_y)
                mouse_controller.release(Button.left)
                
            except ImportError:
                raise RuntimeError("No drag automation library available")
    
    async def type_text(self, text: str, delay_between_chars: float = 0.05) -> None:
        """
        Type text at current cursor position
        
        Args:
            text: Text to type
            delay_between_chars: Delay between each character
        """
        try:
            if self.platform == "darwin":
                await self._type_macos(text)
            elif self.platform == "linux":
                await self._type_linux(text)
            elif self.platform == "windows":
                await self._type_windows(text)
            else:
                await self._type_fallback(text, delay_between_chars)
                
            await asyncio.sleep(self.delay)
            logger.debug("Text typed", text=text[:50] + "..." if len(text) > 50 else text)
            
        except Exception as e:
            logger.error("Type text failed", error=str(e))
            raise RuntimeError(f"Type text failed: {e}")
    
    async def _type_macos(self, text: str) -> None:
        """Type text on macOS"""
        # Escape special characters for AppleScript
        escaped_text = text.replace('"', '\\"').replace('\\', '\\\\')
        script = f'tell application "System Events" to keystroke "{escaped_text}"'
        
        process = await asyncio.create_subprocess_exec(
            "osascript", "-e", script,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        stdout, stderr = await process.communicate()
        
        if process.returncode != 0:
            raise RuntimeError(f"AppleScript type failed: {stderr.decode()}")
    
    async def _type_linux(self, text: str) -> None:
        """Type text on Linux"""
        try:
            # Use xdotool
            process = await asyncio.create_subprocess_exec(
                "xdotool", "type", text,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await process.communicate()
            
            if process.returncode == 0:
                return
        except FileNotFoundError:
            pass
        
        # Fallback to xte
        try:
            # Escape text for xte
            escaped_text = text.replace("'", "\\'")
            process = await asyncio.create_subprocess_exec(
                "xte", f"str '{escaped_text}'",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            await process.communicate()
        except FileNotFoundError:
            await self._type_fallback(text, 0.05)
    
    async def _type_windows(self, text: str) -> None:
        """Type text on Windows"""
        # Use PowerShell with SendKeys
        escaped_text = text.replace("'", "''").replace("{", "{{").replace("}", "}}")
        script = f"""
Add-Type -AssemblyName System.Windows.Forms
[System.Windows.Forms.SendKeys]::SendWait('{escaped_text}')
"""
        
        process = await asyncio.create_subprocess_exec(
            "powershell", "-Command", script,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        stdout, stderr = await process.communicate()
        
        if process.returncode != 0:
            await self._type_fallback(text, 0.05)
    
    async def _type_fallback(self, text: str, delay: float) -> None:
        """Fallback typing using Python libraries"""
        try:
            import pyautogui
            pyautogui.typewrite(text, interval=delay)
        except ImportError:
            try:
                from pynput.keyboard import Key, Controller
                
                keyboard_controller = Controller()
                for char in text:
                    keyboard_controller.type(char)
                    await asyncio.sleep(delay)
                    
            except ImportError:
                raise RuntimeError("No keyboard automation library available")
    
    async def press_key(self, key: str) -> None:
        """
        Press a specific key
        
        Args:
            key: Key name (enter, tab, escape, space, etc.)
        """
        try:
            if self.platform == "darwin":
                await self._press_key_macos(key)
            elif self.platform == "linux":
                await self._press_key_linux(key)
            elif self.platform == "windows":
                await self._press_key_windows(key)
            else:
                await self._press_key_fallback(key)
                
            await asyncio.sleep(self.delay)
            logger.debug("Key pressed", key=key)
            
        except Exception as e:
            logger.error("Key press failed", error=str(e), key=key)
            raise RuntimeError(f"Key press failed for '{key}': {e}")
    
    async def _press_key_macos(self, key: str) -> None:
        """Press key on macOS"""
        # Map common keys to AppleScript key codes
        key_map = {
            'enter': 'return',
            'tab': 'tab',
            'escape': 'escape',
            'space': 'space',
            'backspace': 'delete',
            'delete': 'forward delete',
            'up': 'up arrow',
            'down': 'down arrow',
            'left': 'left arrow',
            'right': 'right arrow',
            'cmd': 'command',
            'ctrl': 'control',
            'alt': 'option',
            'shift': 'shift'
        }
        
        mapped_key = key_map.get(key.lower(), key)
        script = f'tell application "System Events" to key code (key code of "{mapped_key}")'
        
        process = await asyncio.create_subprocess_exec(
            "osascript", "-e", script,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        stdout, stderr = await process.communicate()
        
        if process.returncode != 0:
            raise RuntimeError(f"AppleScript key press failed: {stderr.decode()}")
    
    async def _press_key_linux(self, key: str) -> None:
        """Press key on Linux"""
        try:
            # Use xdotool
            process = await asyncio.create_subprocess_exec(
                "xdotool", "key", key,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await process.communicate()
            
            if process.returncode == 0:
                return
        except FileNotFoundError:
            pass
        
        await self._press_key_fallback(key)
    
    async def _press_key_windows(self, key: str) -> None:
        """Press key on Windows"""
        # Map keys for SendKeys
        key_map = {
            'enter': '{ENTER}',
            'tab': '{TAB}',
            'escape': '{ESC}',
            'space': ' ',
            'backspace': '{BACKSPACE}',
            'delete': '{DELETE}',
            'up': '{UP}',
            'down': '{DOWN}',
            'left': '{LEFT}',
            'right': '{RIGHT}',
            'ctrl': '^',
            'alt': '%',
            'shift': '+'
        }
        
        mapped_key = key_map.get(key.lower(), key)
        script = f"""
Add-Type -AssemblyName System.Windows.Forms
[System.Windows.Forms.SendKeys]::SendWait('{mapped_key}')
"""
        
        process = await asyncio.create_subprocess_exec(
            "powershell", "-Command", script,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        await process.communicate()
    
    async def _press_key_fallback(self, key: str) -> None:
        """Fallback key press using Python libraries"""
        try:
            import pyautogui
            pyautogui.press(key)
        except ImportError:
            try:
                from pynput.keyboard import Key, Controller
                
                # Map key names
                key_map = {
                    'enter': Key.enter,
                    'tab': Key.tab,
                    'escape': Key.esc,
                    'space': Key.space,
                    'backspace': Key.backspace,
                    'delete': Key.delete,
                    'up': Key.up,
                    'down': Key.down,
                    'left': Key.left,
                    'right': Key.right,
                    'ctrl': Key.ctrl,
                    'alt': Key.alt,
                    'shift': Key.shift,
                    'cmd': Key.cmd
                }
                
                keyboard_controller = Controller()
                mapped_key = key_map.get(key.lower(), key)
                keyboard_controller.press(mapped_key)
                keyboard_controller.release(mapped_key)
                
            except (ImportError, AttributeError):
                raise RuntimeError("No keyboard automation library available")
    
    async def send_key_combo(self, keys: List[str]) -> None:
        """
        Send key combination (e.g., ['cmd', 'c'] for copy)
        
        Args:
            keys: List of keys to press together
        """
        try:
            if self.platform == "darwin":
                await self._send_combo_macos(keys)
            elif self.platform == "linux":
                await self._send_combo_linux(keys)
            elif self.platform == "windows":
                await self._send_combo_windows(keys)
            else:
                await self._send_combo_fallback(keys)
                
            await asyncio.sleep(self.delay)
            logger.debug("Key combo sent", keys=keys)
            
        except Exception as e:
            logger.error("Key combo failed", error=str(e), keys=keys)
            raise RuntimeError(f"Key combo failed for {keys}: {e}")
    
    async def _send_combo_macos(self, keys: List[str]) -> None:
        """Send key combo on macOS"""
        key_list = ', '.join(f'"{key}"' for key in keys)
        script = f'tell application "System Events" to keystroke using {{{key_list}}}'
        
        process = await asyncio.create_subprocess_exec(
            "osascript", "-e", script,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        await process.communicate()
    
    async def _send_combo_linux(self, keys: List[str]) -> None:
        """Send key combo on Linux"""
        try:
            # Use xdotool
            key_combo = "+".join(keys)
            process = await asyncio.create_subprocess_exec(
                "xdotool", "key", key_combo,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            await process.communicate()
        except FileNotFoundError:
            await self._send_combo_fallback(keys)
    
    async def _send_combo_windows(self, keys: List[str]) -> None:
        """Send key combo on Windows"""
        # Convert to SendKeys format
        key_map = {
            'ctrl': '^',
            'alt': '%',
            'shift': '+',
            'cmd': '^'  # Windows key approximation
        }
        
        sendkeys_combo = ""
        for key in keys:
            if key.lower() in key_map:
                sendkeys_combo += key_map[key.lower()]
            else:
                sendkeys_combo += key
        
        script = f"""
Add-Type -AssemblyName System.Windows.Forms
[System.Windows.Forms.SendKeys]::SendWait('{sendkeys_combo}')
"""
        
        process = await asyncio.create_subprocess_exec(
            "powershell", "-Command", script,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        await process.communicate()
    
    async def _send_combo_fallback(self, keys: List[str]) -> None:
        """Fallback key combo using Python libraries"""
        try:
            import pyautogui
            pyautogui.hotkey(*keys)
        except ImportError:
            try:
                from pynput.keyboard import Key, Controller
                
                keyboard_controller = Controller()
                
                # Press all keys
                for key in keys:
                    keyboard_controller.press(getattr(Key, key.lower(), key))
                
                # Release all keys in reverse order
                for key in reversed(keys):
                    keyboard_controller.release(getattr(Key, key.lower(), key))
                    
            except (ImportError, AttributeError):
                raise RuntimeError("No keyboard automation library available")


# Convenience functions
async def click(x: int, y: int, button: str = "left") -> None:
    """Quick click function"""
    automation = Automation()
    await automation.click_at(x, y, button)

async def type_text(text: str) -> None:
    """Quick type function"""
    automation = Automation()
    await automation.type_text(text)

async def press_key(key: str) -> None:
    """Quick key press function"""
    automation = Automation()
    await automation.press_key(key)