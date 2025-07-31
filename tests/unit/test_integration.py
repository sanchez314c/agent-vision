#!/usr/bin/env python3
"""
Integration test for complete AgentVISION functionality
"""
import asyncio
import sys
import os
from pathlib import Path
from typing import Dict, Any

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from core.screenshot import ScreenCapture
from core.simple_vision import SimpleVision
from core.audio_ai import AudioAI

class AgentVISION:
    """Complete AgentVISION integration"""
    
    def __init__(self):
        """Initialize all components"""
        self.capture = ScreenCapture()
        self.vision = SimpleVision()
        self.audio = AudioAI(use_csm=False, use_whisper=True, whisper_model="tiny")
        
    async def process_voice_command(self, command: str) -> Dict[str, Any]:
        """
        Process a voice command end-to-end
        
        Args:
            command: Voice command text
            
        Returns:
            Complete processing result
        """
        try:
            print(f"🎤 Processing command: '{command}'")
            
            # 1. Take screenshot
            print("📸 Taking screenshot...")
            screenshot_path = await self.capture.take_screenshot()
            
            # 2. Analyze with vision AI
            print("🔍 Analyzing desktop...")
            vision_result = await self.vision.plan_automation(screenshot_path, command)
            
            # 3. Generate speech response
            print("🗣️ Generating response...")
            response_text = f"I can see your desktop. {vision_result['analysis'][:200]}..."
            speech_path = await self.audio.generate_speech(response_text)
            
            # 4. Return complete result
            result = {
                "command": command,
                "screenshot": screenshot_path,
                "vision_analysis": vision_result,
                "response_text": response_text,
                "speech_file": speech_path,
                "success": True
            }
            
            # Cleanup screenshot
            Path(screenshot_path).unlink(missing_ok=True)
            
            return result
            
        except Exception as e:
            return {
                "command": command,
                "error": str(e),
                "success": False
            }

async def test_complete_integration():
    """Test the complete AgentVISION system"""
    print("🚀 Testing Complete AgentVISION Integration")
    print("=" * 60)
    
    # Check API key
    if not os.getenv('ANTHROPIC_API_KEY'):
        print("❌ ANTHROPIC_API_KEY not set!")
        return False
    
    try:
        # Initialize AgentVISION
        agent = AgentVISION()
        
        # Test voice commands
        test_commands = [
            "Take a screenshot and tell me what applications are open",
            "What can I click on to open a new file?",
            "Help me find the search function",
        ]
        
        for i, command in enumerate(test_commands, 1):
            print(f"\n📋 Test {i}: {command}")
            print("-" * 40)
            
            result = await agent.process_voice_command(command)
            
            if result["success"]:
                print(f"✅ Command processed successfully")
                print(f"🧠 Vision tokens: {result['vision_analysis'].get('tokens_used', 'N/A')}")
                print(f"🗣️ Speech file: {Path(result['speech_file']).name}")
                print(f"📝 Analysis preview: {result['vision_analysis']['analysis'][:150]}...")
            else:
                print(f"❌ Command failed: {result['error']}")
                return False
        
        print("\n" + "=" * 60)
        print("🎉 COMPLETE INTEGRATION TEST PASSED!")
        print("✅ Screenshot capture working")
        print("✅ Vision analysis working") 
        print("✅ Audio generation working")
        print("✅ End-to-end pipeline working")
        print("\n🚀 AgentVISION core functionality is ready!")
        print("📝 Next: Build GUI interface for voice control")
        
        return True
        
    except Exception as e:
        print(f"❌ Integration test failed: {e}")
        return False

async def demo_vision_commands():
    """Demo specific vision commands"""
    print("\n🎭 Demo: Vision Analysis Commands")
    print("=" * 40)
    
    agent = AgentVISION()
    
    # Take screenshot
    screenshot_path = await agent.capture.take_screenshot()
    
    # Different analysis types
    analyses = [
        ("Desktop Overview", "Describe all visible applications and windows"),
        ("Clickable Elements", "What buttons, menus, and clickable elements do you see?"),
        ("Text Content", "What text and information is visible on screen?"),
    ]
    
    for title, prompt in analyses:
        print(f"\n🔍 {title}:")
        result = await agent.vision.analyze_desktop(screenshot_path, prompt)
        print(f"   {result['analysis'][:200]}...")
    
    # Cleanup
    Path(screenshot_path).unlink(missing_ok=True)

if __name__ == "__main__":
    async def main():
        success = await test_complete_integration()
        await demo_vision_commands()
        return success
    
    success = asyncio.run(main())
    sys.exit(0 if success else 1)