#!/usr/bin/env python3
"""
Test the fixed screenshot functionality
"""
import asyncio
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from core.screenshot import ScreenCapture

async def test_screenshot():
    """Test screenshot capture"""
    print("🔧 Testing fixed screenshot functionality...")
    
    try:
        # Test screenshot capture
        capture = ScreenCapture()
        print(f"📱 Screen size: {capture.get_screen_size()}")
        
        # Take screenshot
        print("📸 Taking screenshot...")
        screenshot_path = await capture.take_screenshot()
        print(f"✅ Screenshot saved: {screenshot_path}")
        
        # Get image info
        info = await capture.get_image_info(screenshot_path)
        print(f"📊 Image info: {info['width']}x{info['height']}, {info['file_size']} bytes")
        
        # Test base64 conversion
        print("🔄 Converting to base64...")
        base64_data = await capture.get_base64(screenshot_path)
        print(f"✅ Base64 length: {len(base64_data)} characters")
        
        return True
        
    except Exception as e:
        print(f"❌ Screenshot test failed: {e}")
        return False

async def test_task_orchestrator():
    """Test task orchestrator screenshot integration"""
    print("\n🤖 Testing TaskOrchestrator integration...")
    
    try:
        from task_orchestrator import TaskOrchestrator
        
        orchestrator = TaskOrchestrator()
        
        # Test screen size
        width, height = await orchestrator.get_actual_screen_size()
        print(f"📱 Screen size from orchestrator: {width}x{height}")
        
        # Test screenshot
        print("📸 Taking screenshot via orchestrator...")
        screenshot_b64 = await orchestrator.take_screenshot()
        print(f"✅ Screenshot base64 length: {len(screenshot_b64)} characters")
        
        return True
        
    except Exception as e:
        print(f"❌ TaskOrchestrator test failed: {e}")
        return False

async def main():
    """Run all tests"""
    print("🚀 Testing AgentVISION Screenshot Fixes")
    print("=" * 50)
    
    # Test basic screenshot functionality
    screenshot_ok = await test_screenshot()
    
    # Test task orchestrator integration  
    orchestrator_ok = await test_task_orchestrator()
    
    print("\n" + "=" * 50)
    if screenshot_ok and orchestrator_ok:
        print("✅ All tests passed! Screenshot functionality is fixed.")
        print("📝 Ready to proceed with vision AI integration.")
    else:
        print("❌ Some tests failed. Need to debug further.")
        
    return screenshot_ok and orchestrator_ok

if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)