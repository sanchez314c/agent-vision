#!/usr/bin/env python3
"""
AgentVISION - Working Voice-Controlled Computer Automation
Combines the best of self-operating-computer + Anthropic computer-use tools
"""

import asyncio
import os
import sys
import time
from pathlib import Path
from typing import Dict, Any, Optional

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from core.audio_ai import AudioAI
from tools.computer import ComputerTool20250124
from loop import sampling_loop, APIProvider
from tools.base import ToolResult
from operate.utils.screenshot import capture_screen_with_cursor

class AgentVISION:
    """Complete voice-controlled computer automation system"""
    
    def __init__(self, api_key: Optional[str] = None):
        """Initialize AgentVISION"""
        self.api_key = api_key or os.getenv('ANTHROPIC_API_KEY')
        if not self.api_key:
            raise ValueError("ANTHROPIC_API_KEY required")
            
        # Initialize components
        self.audio = AudioAI(use_csm=False, use_whisper=True, whisper_model="tiny")
        
        # Set screen dimensions for computer tool
        import pyautogui
        width, height = pyautogui.size()
        os.environ["WIDTH"] = str(width)
        os.environ["HEIGHT"] = str(height)
        
        self.computer_tool = ComputerTool20250124()
        
        print(f"🚀 AgentVISION initialized")
        print(f"   Screen: {width}x{height}")
        print(f"   Audio: STT={self.audio.use_whisper}, TTS={self.audio.use_csm}")
        print(f"   Computer Tool: {self.computer_tool.name}")
    
    async def process_voice_command(self, audio_file: str) -> Dict[str, Any]:
        """Process voice command end-to-end"""
        try:
            print(f"🎤 Processing voice command from: {audio_file}")
            
            # 1. Transcribe audio
            transcription = await self.audio.transcribe_audio(audio_file)
            command = transcription["text"]
            print(f"📝 Command: '{command}'")
            
            # 2. Execute with computer automation
            result = await self.execute_command(command)
            
            # 3. Generate speech response
            response_text = f"I completed your request: {command}"
            if result.get("success"):
                response_text = f"✅ Successfully executed: {command}"
            else:
                response_text = f"❌ Had trouble with: {command}"
                
            speech_file = await self.audio.generate_speech(response_text)
            
            return {
                "command": command,
                "result": result,
                "response_speech": speech_file,
                "success": True
            }
            
        except Exception as e:
            print(f"❌ Voice processing failed: {e}")
            return {
                "error": str(e),
                "success": False
            }
    
    async def execute_command(self, command: str) -> Dict[str, Any]:
        """Execute command using Anthropic's computer-use tools"""
        try:
            print(f"🤖 Executing command: {command}")
            
            # Take initial screenshot
            screenshot_path = "/tmp/agentVISION_screenshot.png"
            capture_screen_with_cursor(screenshot_path)
            
            # Prepare messages for Claude
            messages = [{
                "role": "user",
                "content": [{
                    "type": "text",
                    "text": f"Please complete this task: {command}\n\nFirst take a screenshot to see the current state, then proceed step by step."
                }]
            }]
            
            # Use Anthropic's sampling loop with computer tools
            def output_callback(content):
                if content.get("type") == "text":
                    print(f"🧠 Claude: {content.get('text', '')[:100]}...")
                elif content.get("type") == "tool_use":
                    print(f"🔧 Tool: {content.get('name')} - {str(content.get('input', {}))[:100]}...")
            
            def tool_output_callback(tool_result: ToolResult, tool_id: str):
                if tool_result.output:
                    print(f"📤 Tool output: {tool_result.output[:100]}...")
                if tool_result.error:
                    print(f"❌ Tool error: {tool_result.error}")
            
            def api_response_callback(request, response, error):
                if error:
                    print(f"❌ API error: {error}")
            
            # Run the sampling loop
            final_messages = await sampling_loop(
                model="claude-3-7-sonnet-20250219",
                provider=APIProvider.ANTHROPIC,
                system_prompt_suffix="You are controlling a Mac computer to complete user tasks. Be efficient and thorough.",
                messages=messages,
                output_callback=output_callback,
                tool_output_callback=tool_output_callback,
                api_response_callback=api_response_callback,
                api_key=self.api_key,
                max_tokens=4096,
                tool_version="computer_use_20250124"
            )
            
            print(f"✅ Command execution completed")
            return {
                "success": True,
                "messages": final_messages,
                "command": command
            }
            
        except Exception as e:
            print(f"❌ Command execution failed: {e}")
            return {
                "success": False,
                "error": str(e),
                "command": command
            }
    
    async def start_voice_session(self):
        """Start interactive voice session"""
        print("🎤 AgentVISION Voice Session Started")
        print("   Say 'exit' or 'quit' to end session")
        print("   Listening for commands...")
        
        session_count = 0
        
        while True:
            try:
                # Listen for voice command (placeholder - need actual mic input)
                print(f"\n📢 Session {session_count + 1}: Listening for voice command...")
                print("   (For demo, type command instead)")
                
                # For now, use text input instead of voice
                command = input("Command: ").strip()
                
                if command.lower() in ['exit', 'quit', 'stop']:
                    print("👋 Ending voice session")
                    break
                
                if not command:
                    continue
                    
                # Execute the command
                result = await self.execute_command(command)
                
                if result["success"]:
                    print(f"✅ Completed: {command}")
                else:
                    print(f"❌ Failed: {command} - {result.get('error', 'Unknown error')}")
                
                session_count += 1
                
                # Safety limit
                if session_count >= 10:
                    print("🛑 Session limit reached")
                    break
                    
            except KeyboardInterrupt:
                print("\n👋 Session interrupted by user")
                break
            except Exception as e:
                print(f"❌ Session error: {e}")
                break
    
    def get_status(self) -> Dict[str, Any]:
        """Get system status"""
        capabilities = self.audio.get_capabilities()
        
        return {
            "initialized": True,
            "screen_size": f"{os.getenv('WIDTH')}x{os.getenv('HEIGHT')}",
            "audio_capabilities": capabilities,
            "computer_tool": self.computer_tool.name,
            "api_configured": bool(self.api_key)
        }


# CLI interface
async def main():
    """Main CLI interface"""
    import argparse
    
    parser = argparse.ArgumentParser(description="AgentVISION - Voice-Controlled Computer Automation")
    parser.add_argument("--command", "-c", help="Execute single command")
    parser.add_argument("--voice-session", "-v", action="store_true", help="Start interactive voice session")
    parser.add_argument("--status", "-s", action="store_true", help="Show system status")
    parser.add_argument("--test", "-t", action="store_true", help="Run system tests")
    
    args = parser.parse_args()
    
    # Initialize AgentVISION
    try:
        agent = AgentVISION()
    except Exception as e:
        print(f"❌ Failed to initialize AgentVISION: {e}")
        return
    
    if args.status:
        status = agent.get_status()
        print("🔍 AgentVISION Status:")
        for key, value in status.items():
            print(f"   {key}: {value}")
    
    elif args.test:
        print("🧪 Running AgentVISION tests...")
        # Take a test screenshot
        result = await agent.execute_command("Take a screenshot")
        if result["success"]:
            print("✅ Screenshot test passed")
        else:
            print("❌ Screenshot test failed")
    
    elif args.command:
        print(f"🎯 Executing single command: {args.command}")
        result = await agent.execute_command(args.command)
        if result["success"]:
            print("✅ Command completed successfully")
        else:
            print(f"❌ Command failed: {result.get('error')}")
    
    elif args.voice_session:
        await agent.start_voice_session()
    
    else:
        # Default: show help and run a quick test
        parser.print_help()
        print("\n🚀 Quick test - taking screenshot...")
        result = await agent.execute_command("Take a screenshot and tell me what you see")
        if result["success"]:
            print("✅ AgentVISION is working!")
        else:
            print("❌ AgentVISION has issues")


if __name__ == "__main__":
    asyncio.run(main())