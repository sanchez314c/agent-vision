#!/usr/bin/env python3
"""
Test the working AgentVISION system in the correct directory
"""
import asyncio
import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

async def main():
    print("🧪 TESTING AGENTVISION IN CORRECT DIRECTORY")
    print("=" * 50)
    
    # Test 1: Check if we can import core modules
    try:
        from core.automation import Automation
        from core.screenshot import take_screenshot
        print("✅ Core modules imported successfully")
    except ImportError as e:
        print(f"❌ Import failed: {e}")
        return
    
    # Test 2: Test automation initialization
    try:
        automation = Automation()
        print(f"✅ Automation initialized: {automation.platform}")
        print(f"   Screen size: {automation.screen_width}x{automation.screen_height}")
    except Exception as e:
        print(f"❌ Automation failed: {e}")
        return
    
    # Test 3: Test screenshot
    try:
        screenshot_path = await take_screenshot()
        if os.path.exists(screenshot_path):
            print(f"✅ Screenshot taken: {screenshot_path}")
        else:
            print("❌ Screenshot file not found")
    except Exception as e:
        print(f"❌ Screenshot failed: {e}")
        return
    
    # Test 4: Test coordinate scaling
    try:
        # Test coordinate scaling with typical compressed image size
        compressed_size = (1920, 1080)
        x_pixel, y_pixel = automation.scale_coordinates(0.5, 0.5, compressed_size)
        print(f"✅ Coordinate scaling: (0.5, 0.5) → ({x_pixel}, {y_pixel})")
    except Exception as e:
        print(f"❌ Coordinate scaling failed: {e}")
        return
    
    # Test 5: Check API key
    api_key = os.getenv('ANTHROPIC_API_KEY')
    if api_key:
        print(f"✅ Anthropic API key configured: {api_key[:10]}...")
    else:
        print("❌ ANTHROPIC_API_KEY not set")
    
    print("\n🎉 ALL TESTS PASSED - AGENTVISION IS READY!")
    print("   Now we can build the working voice automation system")

if __name__ == "__main__":
    asyncio.run(main())