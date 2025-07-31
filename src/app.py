#!/usr/bin/env python3
"""
AgentVISION - AI-Powered Desktop Automation
Multi-provider support with dynamic model selection

Usage:
    python src/app.py              # Interactive model selection
    python src/app.py --list       # List all available models
    python src/app.py --provider anthropic --model claude-sonnet-4-20250514
"""

import os
import sys
import asyncio
import argparse
import re
import platform
import subprocess
import tempfile
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from core.providers import (
    ProviderManager,
    ProviderType,
    AIProvider,
    ModelInfo,
    select_model_interactive,
)


class ScreenCapture:
    """Cross-platform screen capture"""

    def __init__(self):
        self._check_dependencies()

    def _check_dependencies(self):
        """Check required packages"""
        try:
            import mss
            from PIL import Image
        except ImportError as e:
            print(f"Missing dependency: {e}")
            print("Install with: pip install mss pillow")
            sys.exit(1)

    def capture(self, max_width: int = 1920, quality: int = 70) -> str:
        """Capture screen and return base64-encoded JPEG"""
        import mss
        from PIL import Image
        import io
        import base64

        with mss.mss() as sct:
            # Capture primary monitor (index 0 is all monitors combined)
            monitor = sct.monitors[1] if len(sct.monitors) > 1 else sct.monitors[0]
            screenshot = sct.grab(monitor)
            img = Image.frombytes("RGB", screenshot.size, screenshot.rgb)

            # Resize if too large
            if img.width > max_width:
                ratio = max_width / img.width
                new_height = int(img.height * ratio)
                img = img.resize((max_width, new_height), Image.Resampling.LANCZOS)

            # Encode to JPEG base64
            buffer = io.BytesIO()
            img.save(buffer, format='JPEG', quality=quality)
            return base64.b64encode(buffer.getvalue()).decode()


class Automation:
    """Cross-platform automation"""

    def __init__(self):
        self.platform = platform.system().lower()
        self._check_dependencies()

    def _check_dependencies(self):
        try:
            import pyautogui
            self.pyautogui = pyautogui
        except ImportError:
            print("Missing pyautogui. Install with: pip install pyautogui")
            sys.exit(1)

    def click(self, x: int, y: int):
        """Click at coordinates"""
        self.pyautogui.click(x, y)

    def type_text(self, text: str):
        """Type text"""
        self.pyautogui.write(text, interval=0.02)

    def press_key(self, key: str):
        """Press a key"""
        key_map = {
            'return': 'enter',
            'escape': 'esc',
        }
        self.pyautogui.press(key_map.get(key.lower(), key.lower()))

    def open_app(self, app_name: str):
        """Open an application"""
        try:
            if self.platform == "darwin":
                subprocess.run(['open', '-a', app_name], check=True)
            elif self.platform == "linux":
                subprocess.Popen([app_name], start_new_session=True)
            elif self.platform == "windows":
                subprocess.run(['start', app_name], shell=True, check=True)
        except Exception as e:
            print(f"Could not open {app_name}: {e}")


class AgentVisionApp:
    """Main AgentVISION application"""

    SYSTEM_PROMPT = """You are an intelligent AI assistant that can see and control this computer.

You have the ability to:
- See the current screen through screenshots
- Click anywhere on screen (provide x,y pixel coordinates)
- Type text
- Press keys (return, escape, tab, space, etc.)
- Open applications

When performing actions, include them in your response using this format:
[ACTION: click(x, y)]
[ACTION: type("text to type")]
[ACTION: key("keyname")]
[ACTION: open("AppName")]

Be conversational and explain what you're doing. Look at the screenshot to understand the current state before taking action.

Multiple actions can be included in a single response - they will be executed in order.

When asked to complete a task:
1. Analyze what's currently on screen
2. Plan the steps needed
3. Execute the necessary actions
4. Verify the result"""

    def __init__(self, provider: AIProvider, model: ModelInfo):
        self.provider = provider
        self.model = model
        self.screen = ScreenCapture()
        self.automation = Automation()
        self.conversation_history = []

    def parse_actions(self, text: str) -> list:
        """Parse actions from response text"""
        # Pattern: [ACTION: name(params)]
        pattern = r'\[ACTION:\s*(\w+)\(([^)]*)\)\]'
        matches = re.findall(pattern, text, re.IGNORECASE)
        return matches

    def execute_action(self, action_type: str, params: str):
        """Execute a single action"""
        action_type = action_type.lower()
        params = params.strip().strip('"\'')

        try:
            if action_type == "click":
                # Parse x, y from params
                coords = params.split(',')
                if len(coords) >= 2:
                    x = int(coords[0].strip())
                    y = int(coords[1].strip())
                    print(f"  -> Clicking at ({x}, {y})")
                    self.automation.click(x, y)

            elif action_type == "type":
                print(f"  -> Typing: {params[:50]}{'...' if len(params) > 50 else ''}")
                self.automation.type_text(params)

            elif action_type == "key":
                print(f"  -> Pressing key: {params}")
                self.automation.press_key(params)

            elif action_type == "open":
                print(f"  -> Opening: {params}")
                self.automation.open_app(params)

            else:
                print(f"  -> Unknown action: {action_type}")

        except Exception as e:
            print(f"  -> Action failed: {e}")

    async def process_message(self, user_input: str) -> str:
        """Process a user message and return response"""

        # Take screenshot
        print("  Taking screenshot...")
        screenshot = self.screen.capture()

        # Add to conversation
        self.conversation_history.append({
            "role": "user",
            "content": user_input
        })

        # Keep history manageable
        if len(self.conversation_history) > 20:
            self.conversation_history = self.conversation_history[-20:]

        # Get AI response
        print(f"  Thinking ({self.model.name})...")
        try:
            response = await self.provider.chat_with_vision(
                model=self.model.id,
                messages=self.conversation_history,
                image_base64=screenshot,
                max_tokens=1500,
                system_prompt=self.SYSTEM_PROMPT,
            )

            response_text = response.get("text", "")

            # Add to history
            self.conversation_history.append({
                "role": "assistant",
                "content": response_text
            })

            # Execute any actions
            actions = self.parse_actions(response_text)
            if actions:
                print(f"\n  Executing {len(actions)} action(s):")
                for action_type, params in actions:
                    self.execute_action(action_type, params)
                    await asyncio.sleep(0.3)  # Small delay between actions

            # Clean response for display (remove action tags)
            clean_response = re.sub(r'\[ACTION:[^\]]+\]', '', response_text).strip()
            return clean_response

        except Exception as e:
            return f"Error: {e}"

    async def run_interactive(self):
        """Run interactive chat loop"""
        print("\n" + "=" * 60)
        print("AgentVISION - AI Desktop Assistant")
        print("=" * 60)
        print(f"Provider: {self.provider.provider_type.value.upper()}")
        print(f"Model: {self.model.name}")
        print("-" * 60)
        print("I can see your screen and control your computer.")
        print("Tell me what you'd like me to do!")
        print("Type 'quit' or 'exit' to stop.")
        print("=" * 60)

        while True:
            try:
                user_input = input("\nYou: ").strip()

                if not user_input:
                    continue

                if user_input.lower() in ['quit', 'exit', 'bye', 'q']:
                    print("\nGoodbye!")
                    break

                response = await self.process_message(user_input)
                print(f"\nAssistant: {response}")

            except KeyboardInterrupt:
                print("\n\nInterrupted. Goodbye!")
                break
            except EOFError:
                break


def main():
    parser = argparse.ArgumentParser(description="AgentVISION - AI Desktop Automation")
    parser.add_argument('--list', action='store_true', help='List all available models')
    parser.add_argument('--status', action='store_true', help='Show provider status')
    parser.add_argument('--provider', type=str, help='Provider to use (anthropic, openai, google, ollama, groq)')
    parser.add_argument('--model', type=str, help='Model ID to use')
    args = parser.parse_args()

    # Initialize provider manager
    manager = ProviderManager()

    # Show status if requested
    if args.status:
        manager.print_status()
        return

    # List models if requested
    if args.list:
        manager.print_status()
        print("\nAll Available Models (with vision support):")
        print("-" * 60)
        models = manager.list_all_models(vision_only=True)
        if not models:
            print("No models available. Configure API keys first.")
        for model in models:
            print(f"  {model}")
        return

    # Select provider and model
    provider = None
    model = None

    if args.provider and args.model:
        # Use specified provider and model
        try:
            provider_type = ProviderType(args.provider.lower())
            provider = manager.get_provider(provider_type)
            if not provider or not provider.is_available():
                print(f"Provider {args.provider} is not available. Check API key.")
                manager.print_status()
                sys.exit(1)

            # Find the model
            models = provider.list_models()
            for m in models:
                if m.id == args.model:
                    model = m
                    break

            if not model:
                print(f"Model {args.model} not found for provider {args.provider}")
                print("Available models:")
                for m in models:
                    print(f"  {m.id}")
                sys.exit(1)

        except ValueError:
            print(f"Unknown provider: {args.provider}")
            print("Valid providers: anthropic, openai, google, ollama, groq")
            sys.exit(1)
    else:
        # Interactive selection
        result = select_model_interactive(manager, vision_required=True)
        if not result:
            print("No model selected. Exiting.")
            sys.exit(0)
        provider, model = result

    # Create and run app
    app = AgentVisionApp(provider, model)
    asyncio.run(app.run_interactive())


if __name__ == "__main__":
    main()
