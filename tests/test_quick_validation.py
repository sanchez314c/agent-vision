#!/usr/bin/env python3
"""
SIMPLE FUCKING TEST - NO BULLSHIT
"""

import os
import sys
import subprocess

# API key from environment - NEVER hardcode keys
assert os.getenv('ANTHROPIC_API_KEY'), "ANTHROPIC_API_KEY environment variable must be set"

sys.path.insert(0, 'src')

def test_command(command):
    """Test a single fucking command"""
    print(f"\n" + "="*50)
    print(f"🧪 TESTING: '{command}'")
    print("="*50)
    
    import asyncio
    from agentvision_voice import AgentVISION
    
    async def run_test():
        agent = AgentVISION()
        result = await agent.execute_command(command)
        return result
    
    result = asyncio.run(run_test())
    
    if result["success"]:
        print("✅ FUCKING WORKED!")
    else:
        print("❌ FUCKING FAILED!")
        print(f"Error: {result.get('error', 'Unknown')}")
    
    return result

if __name__ == "__main__":
    print("🔥 TESTING AGENTVISION - NO BULLSHIT")
    print("="*60)
    
    # Test these fucking commands
    commands = [
        "open calculator",
        "close calculator", 
        "type hello world",
        "open safari"
    ]
    
    for cmd in commands:
        result = test_command(cmd)
        input("\nPress Enter to continue to next test...")
    
    print("\n🏁 TESTS COMPLETE")
    print("Now run the actual fucking app:")
    print("./scripts/run-source.sh")