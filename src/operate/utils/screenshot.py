import os
import platform
import subprocess
import pyautogui
from PIL import Image, ImageDraw, ImageGrab
try:
    import Xlib.display
    import Xlib.X
    import Xlib.Xutil  # not sure if Xutil is necessary
except ImportError:
    pass  # Xlib not available on macOS
import logging

# Set up logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)


def capture_screen_with_cursor(file_path):
    logger.info(f"=== SCREENSHOT CAPTURE START ===")
    logger.info(f"Target file path: {file_path}")
    logger.info(f"Absolute path: {os.path.abspath(file_path)}")
    
    user_platform = platform.system()
    logger.info(f"Platform: {user_platform}")

    if user_platform == "Windows":
        screenshot = pyautogui.screenshot()
        screenshot.save(file_path)
    elif user_platform == "Linux":
        # Use xlib to prevent scrot dependency for Linux
        try:
            screen = Xlib.display.Display().screen()
            size = screen.width_in_pixels, screen.height_in_pixels
            screenshot = ImageGrab.grab(bbox=(0, 0, size[0], size[1]))
            screenshot.save(file_path)
        except NameError:
            # Xlib not available, fallback to ImageGrab
            screenshot = ImageGrab.grab()
            screenshot.save(file_path)
    elif user_platform == "Darwin":  # (Mac OS)
        logger.info("macOS detected - ensuring desktop is visible first")
        # Force desktop to be visible and hide all windows using AppleScript
        try:
            logger.info("Running AppleScript to show desktop...")
            desktop_script = '''
            tell application "System Events"
                set dockHidden to autohide of dock preferences
                if dockHidden is false then
                    set autohide of dock preferences to true
                    delay 0.5
                    set autohide of dock preferences to false
                end if
            end tell
            
            tell application "Finder"
                activate
                set desktop visible to true
            end tell
            
            delay 1
            '''
            subprocess.run(['osascript', '-e', desktop_script], capture_output=True, text=True)
            logger.info("Desktop should now be visible")
        except Exception as script_error:
            logger.warning(f"AppleScript failed: {script_error}")
        
        # Use PyAutoGUI for macOS to avoid subprocess permission issues
        try:
            # Ensure the directory exists first
            dir_path = os.path.dirname(file_path)
            logger.info(f"Creating directory: {dir_path}")
            os.makedirs(dir_path, exist_ok=True)
            logger.info("Taking screenshot with PyAutoGUI...")
            screenshot = pyautogui.screenshot()
            logger.info(f"PyAutoGUI screenshot size: {screenshot.size}")
            logger.info(f"Saving to: {file_path}")
            screenshot.save(file_path)
            logger.info("PyAutoGUI screenshot saved successfully!")
            
            # Verify file was created
            if os.path.exists(file_path):
                file_size = os.path.getsize(file_path)
                logger.info(f"File exists! Size: {file_size} bytes")
            else:
                logger.error("File was not created!")
                
        except Exception as e:
            logger.error(f"PyAutoGUI failed: {e}")
            print(f"PyAutoGUI failed, trying screencapture: {e}")
            # Fallback to screencapture utility with better error handling
            try:
                logger.info("Trying screencapture command...")
                # Try without cursor first, then with different flags
                result = subprocess.run(["screencapture", "-x", file_path], 
                                      capture_output=True, text=True, check=True)
                logger.info(f"Screencapture result: {result}")
                
                # Verify file was created
                if os.path.exists(file_path):
                    file_size = os.path.getsize(file_path)
                    logger.info(f"Screencapture file exists! Size: {file_size} bytes")
                else:
                    logger.error("Screencapture did not create file!")
                    
            except subprocess.CalledProcessError as se:
                logger.error(f"Screencapture failed: {se}")
                print(f"Screencapture failed: {se}")
                # Final fallback using ImageGrab with explicit format
                logger.info("Trying ImageGrab fallback...")
                try:
                    from PIL import ImageGrab
                    screenshot = ImageGrab.grab()
                    logger.info(f"ImageGrab screenshot size: {screenshot.size}")
                    # Ensure we save as PNG with proper format
                    screenshot.save(file_path, "PNG")
                    logger.info(f"ImageGrab saved screenshot to: {file_path}")
                except Exception as ig_error:
                    logger.error(f"ImageGrab failed: {ig_error}")
                    # Final fallback: try mss library
                    logger.info("Trying MSS library fallback...")
                    try:
                        import mss
                        with mss.mss() as sct:
                            # Get the first monitor (main screen)
                            monitor = sct.monitors[1]
                            screenshot = sct.grab(monitor)
                            # Convert to PIL Image
                            from PIL import Image
                            img = Image.frombytes("RGB", screenshot.size, screenshot.rgb)
                            
                            # Resize to reduce bandwidth - max width 1920px
                            if img.width > 1920:
                                ratio = 1920 / img.width
                                new_height = int(img.height * ratio)
                                img = img.resize((1920, new_height), Image.Resampling.LANCZOS)
                                logger.info(f"Resized from {screenshot.size} to {img.size}")
                            
                            # Save as JPEG with compression to reduce file size
                            img.save(file_path.replace('.png', '.jpg'), "JPEG", quality=75, optimize=True)
                            # Also save a PNG version for compatibility but smaller
                            img.save(file_path, "PNG", optimize=True, compress_level=6)
                            logger.info(f"MSS saved compressed screenshot to: {file_path}")
                    except Exception as mss_error:
                        logger.error(f"MSS failed: {mss_error}")
                        logger.error("All screenshot methods failed!")
                
                # Verify file was created
                if os.path.exists(file_path):
                    file_size = os.path.getsize(file_path)
                    logger.info(f"ImageGrab file exists! Size: {file_size} bytes")
                else:
                    logger.error("ImageGrab did not create file!")
    else:
        logger.error(f"Platform not supported: {user_platform}")
        print(f"The platform you're using ({user_platform}) is not currently supported")
    
    logger.info(f"=== SCREENSHOT CAPTURE END ===")
    
    # Final verification
    if os.path.exists(file_path):
        final_size = os.path.getsize(file_path)
        logger.info(f"FINAL: File exists with size {final_size} bytes")
        return True
    else:
        logger.error("FINAL: No file was created!")
        return False


def compress_screenshot(raw_screenshot_filename, screenshot_filename):
    with Image.open(raw_screenshot_filename) as img:
        # Check if the image has an alpha channel (transparency)
        if img.mode in ('RGBA', 'LA') or (img.mode == 'P' and 'transparency' in img.info):
            # Create a white background image
            background = Image.new('RGB', img.size, (255, 255, 255))
            # Paste the image onto the background, using the alpha channel as mask
            background.paste(img, mask=img.split()[3])  # 3 is the alpha channel
            # Save the result as JPEG
            background.save(screenshot_filename, 'JPEG', quality=85)  # Adjust quality as needed
        else:
            # If no alpha channel, simply convert and save
            img.convert('RGB').save(screenshot_filename, 'JPEG', quality=85)
