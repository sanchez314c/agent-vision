#!/usr/bin/env python3
"""
ACTUALLY test if automation works by doing something visible
"""
import asyncio
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

async def test_real_actions():
    print("🚨 TESTING REAL AUTOMATION - WATCH YOUR SCREEN!")
    print("=" * 50)
    
    # Test 1: Open Spotlight (should be visible)
    print("1. Opening Spotlight with Cmd+Space...")
    try:
        subprocess.run(['cliclick', 'kd:cmd', 'kp:space', 'ku:cmd'], check=True)
        await asyncio.sleep(2)
        print("   ✅ Spotlight command sent")
    except Exception as e:
        print(f"   ❌ Spotlight failed: {e}")
        return False
    
    # Test 2: Type something visible
    print("2. Typing 'TESTING AUTOMATION'...")
    try:
        subprocess.run(['cliclick', 't:TESTING AUTOMATION'], check=True)
        await asyncio.sleep(1)
        print("   ✅ Text typed")
    except Exception as e:
        print(f"   ❌ Typing failed: {e}")
        return False
    
    # Test 3: Press Escape to close Spotlight
    print("3. Pressing Escape to close...")
    try:
        subprocess.run(['cliclick', 'kp:escape'], check=True)
        await asyncio.sleep(1)
        print("   ✅ Escape pressed")
    except Exception as e:
        print(f"   ❌ Escape failed: {e}")
        return False
    
    # Test 4: Open Calculator and actually click
    print("4. Opening Calculator...")
    try:
        subprocess.run(['open', '-a', 'Calculator'], check=True)
        await asyncio.sleep(3)
        print("   ✅ Calculator opened")
    except Exception as e:
        print(f"   ❌ Calculator failed: {e}")
        return False
    
    # Test 5: Click the number 2 button (hardcoded coordinates)
    print("5. Clicking number 2 button...")
    try:
        # These are approximate coordinates for Calculator's "2" button
        subprocess.run(['cliclick', 'c:1280,900'], check=True)
        await asyncio.sleep(1)
        print("   ✅ Click sent to Calculator")
    except Exception as e:
        print(f"   ❌ Click failed: {e}")
        return False
    
    print("\n🎯 REAL TEST COMPLETE!")
    print("   Did you see:")
    print("   - Spotlight open with 'TESTING AUTOMATION' typed?")
    print("   - Calculator open?") 
    print("   - Number '2' appear in Calculator?")
    
    user_response = input("\nDid automation actually work? (y/n): ").strip().lower()
    
    if user_response == 'y':
        print("🎉 AUTOMATION IS ACTUALLY WORKING!")
        return True
    else:
        print("❌ AUTOMATION IS NOT WORKING")
        return False

async def main():
    success = await test_real_actions()
    
    if success:
        print("\n✅ AgentVISION automation is functional")
    else:
        print("\n❌ AgentVISION automation is broken - need to debug")

if __name__ == "__main__":
    asyncio.run(main())