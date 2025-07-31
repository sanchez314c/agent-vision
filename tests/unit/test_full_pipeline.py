#!/usr/bin/env python3
"""
Test the complete STT → Vision → TTS pipeline
"""
import asyncio
import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from core.screenshot import ScreenCapture
from core.vision_ai import VisionAI
from core.audio_ai import AudioAI

async def test_vision_analysis():
    """Test vision analysis with a real screenshot"""
    print("🔍 Testing Vision Analysis...")
    
    try:
        # Take a screenshot
        capture = ScreenCapture()
        screenshot_path = await capture.take_screenshot()
        print(f"📸 Screenshot: {screenshot_path}")
        
        # Analyze with Claude
        vision = VisionAI(provider="anthropic")
        result = await vision.analyze_screenshot(
            screenshot_path,
            "What applications and UI elements are visible on this desktop? What can the user click on or interact with?"
        )
        
        print(f"🧠 Claude Analysis:")
        print(f"   Model: {result['model']}")
        print(f"   Tokens: {result['tokens_used']}")
        print(f"   Analysis: {result['analysis'][:200]}...")
        
        # Cleanup
        Path(screenshot_path).unlink(missing_ok=True)
        
        return True
        
    except Exception as e:
        print(f"❌ Vision analysis failed: {e}")
        return False

async def test_audio_capabilities():
    """Test audio AI capabilities"""
    print("\n🎤 Testing Audio AI Capabilities...")
    
    try:
        # Initialize Audio AI
        audio = AudioAI(use_csm=True, use_whisper=True, whisper_model="tiny")
        
        # Get capabilities
        capabilities = audio.get_capabilities()
        print(f"🔊 Audio Capabilities:")
        print(f"   Speech Recognition: {capabilities['speech_recognition']}")
        print(f"   Speech Generation: {capabilities['speech_generation']}")
        print(f"   Device: {capabilities['device']}")
        print(f"   Whisper Available: {capabilities['whisper_available']}")
        
        # Test speech generation (placeholder)
        print("🗣️ Testing speech generation...")
        speech_path = await audio.generate_speech(
            "Hello, I can see your desktop and I'm ready to help with automation tasks."
        )
        print(f"✅ Speech generated: {speech_path}")
        
        return True
        
    except Exception as e:
        print(f"❌ Audio test failed: {e}")
        return False

async def test_computer_action():
    """Test computer action planning with Claude"""
    print("\n🤖 Testing Computer Action Planning...")
    
    try:
        # Take screenshot
        capture = ScreenCapture()
        screenshot_path = await capture.take_screenshot()
        
        # Get computer action from Claude
        vision = VisionAI(provider="anthropic")
        
        # Test action planning
        result = await vision.get_computer_action(
            screenshot_path,
            "Take a screenshot and tell me what you see on the desktop",
            screen_width=capture.get_screen_size()[0],
            screen_height=capture.get_screen_size()[1]
        )
        
        print(f"🎯 Action Planning:")
        print(f"   Model: {result['model']}")
        print(f"   Task: {result['task']}")
        print(f"   Analysis: {result['analysis'][:200]}...")
        if result['tool_calls']:
            print(f"   Tool Calls: {len(result['tool_calls'])}")
            for tool in result['tool_calls']:
                print(f"     - {tool['name']}: {str(tool['input'])[:100]}...")
        
        # Cleanup
        Path(screenshot_path).unlink(missing_ok=True)
        
        return True
        
    except Exception as e:
        print(f"❌ Computer action test failed: {e}")
        return False

async def test_task_orchestration():
    """Test the task orchestrator"""
    print("\n🎭 Testing Task Orchestration...")
    
    try:
        from task_orchestrator import TaskOrchestrator
        
        orchestrator = TaskOrchestrator()
        
        # Test getting next action (but don't execute)
        print("🔄 Testing action planning...")
        action = await orchestrator.get_next_action("Take a screenshot and describe what you see", 1)
        
        print(f"🎯 Planned Action:")
        print(f"   Action Type: {action.get('action', 'unknown')}")
        if 'message' in action:
            print(f"   Message: {action['message']}")
        
        return True
        
    except Exception as e:
        print(f"❌ Task orchestration test failed: {e}")
        return False

async def main():
    """Run complete pipeline test"""
    print("🚀 Testing Complete AgentVISION Pipeline")
    print("=" * 60)
    
    # Check API key
    if not os.getenv('ANTHROPIC_API_KEY'):
        print("❌ ANTHROPIC_API_KEY not set!")
        print("   export ANTHROPIC_API_KEY='your-key-here'")
        return False
    
    # Test each component
    tests = [
        ("Vision Analysis", test_vision_analysis),
        ("Audio Capabilities", test_audio_capabilities), 
        ("Computer Action Planning", test_computer_action),
        ("Task Orchestration", test_task_orchestration)
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = await test_func()
            results.append(result)
            if result:
                print(f"✅ {test_name} - PASSED")
            else:
                print(f"❌ {test_name} - FAILED")
        except Exception as e:
            print(f"❌ {test_name} - ERROR: {e}")
            results.append(False)
    
    print("\n" + "=" * 60)
    passed = sum(results)
    total = len(results)
    
    if passed == total:
        print(f"🎉 ALL TESTS PASSED ({passed}/{total})")
        print("🚀 AgentVISION core pipeline is working!")
        print("📝 Ready for GUI and voice integration.")
    else:
        print(f"⚠️  PARTIAL SUCCESS ({passed}/{total} tests passed)")
        print("🔧 Some components need debugging.")
        
    return passed == total

if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)