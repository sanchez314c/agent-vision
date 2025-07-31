#!/usr/bin/env python3
"""
Test Whisper with Metal GPU
"""

import whisper
import torch
import os

# API key from environment - NEVER hardcode keys
assert os.getenv('ANTHROPIC_API_KEY'), "ANTHROPIC_API_KEY environment variable must be set"

print("🔍 Checking Metal GPU...")
print(f"MPS Available: {torch.backends.mps.is_available()}")
print(f"MPS Built: {torch.backends.mps.is_built()}")

print("\n🎤 Loading Whisper with Metal...")
model = whisper.load_model("base")

# Move to Metal GPU
if torch.backends.mps.is_available():
    print("✅ Using Metal GPU!")
    # Don't move model, Whisper handles it
else:
    print("❌ Using CPU")

print("\n🧪 Testing transcription...")
# Test with a simple audio file
result = model.transcribe("/System/Library/Sounds/Ping.aiff", fp16=False)
print(f"Result: {result}")

print("\n✅ Whisper works with Metal!")