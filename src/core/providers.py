"""
Multi-Provider AI System for AgentVISION
Supports: Ollama (local), Z.ai (ZhipuAI GLM)

Dynamically loads available models and provides unified interface for vision tasks.
"""

import os
import sys
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional, Dict, List, Any, Tuple
from enum import Enum
import base64
import httpx


class ProviderType(Enum):
    OLLAMA = "ollama"
    ZHIPU = "zhipu"  # Z.ai / ZhipuAI GLM models


@dataclass
class ModelInfo:
    """Information about an available model"""
    id: str
    name: str
    provider: ProviderType
    supports_vision: bool
    supports_tools: bool
    context_window: int
    description: str = ""

    def __str__(self):
        vision_icon = "👁️" if self.supports_vision else "  "
        tools_icon = "🔧" if self.supports_tools else "  "
        return f"{vision_icon}{tools_icon} {self.name} ({self.id}) - {self.context_window:,} tokens"


@dataclass
class ProviderConfig:
    """Configuration for a provider"""
    provider_type: ProviderType
    api_key: Optional[str]
    base_url: Optional[str] = None

    @property
    def is_configured(self) -> bool:
        # Ollama doesn't need an API key
        if self.provider_type == ProviderType.OLLAMA:
            return True
        return bool(self.api_key)


class AIProvider(ABC):
    """Abstract base class for AI providers"""

    def __init__(self, config: ProviderConfig):
        self.config = config
        self._client = None

    @property
    @abstractmethod
    def provider_type(self) -> ProviderType:
        pass

    @abstractmethod
    def list_models(self) -> List[ModelInfo]:
        """List available models from this provider"""
        pass

    @abstractmethod
    async def chat_with_vision(
        self,
        model: str,
        messages: List[Dict],
        image_base64: Optional[str] = None,
        image_media_type: str = "image/jpeg",
        max_tokens: int = 1024,
        system_prompt: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Send a chat message with optional vision capability"""
        pass

    def is_available(self) -> bool:
        """Check if provider is available (API key set, etc.)"""
        return self.config.is_configured


class OllamaProvider(AIProvider):
    """Ollama local models provider"""

    @property
    def provider_type(self) -> ProviderType:
        return ProviderType.OLLAMA

    def __init__(self, config: ProviderConfig):
        super().__init__(config)
        self.base_url = config.base_url or "http://localhost:11434"

    def list_models(self) -> List[ModelInfo]:
        """List models available in local Ollama instance"""
        try:
            response = httpx.get(f"{self.base_url}/api/tags", timeout=5.0)
            if response.status_code == 200:
                data = response.json()
                models = []
                for m in data.get("models", []):
                    name = m.get("name", "")
                    # Check if model likely supports vision (llava, bakllava, etc.)
                    supports_vision = any(v in name.lower() for v in ["llava", "vision", "minicpm-v"])
                    models.append(ModelInfo(
                        id=name,
                        name=name,
                        provider=ProviderType.OLLAMA,
                        supports_vision=supports_vision,
                        supports_tools=False,
                        context_window=8192,  # Default, varies by model
                        description="Local Ollama model"
                    ))
                return models
        except Exception:
            pass
        return []

    def is_available(self) -> bool:
        """Check if Ollama is running"""
        try:
            response = httpx.get(f"{self.base_url}/api/tags", timeout=2.0)
            return response.status_code == 200
        except Exception:
            return False

    async def chat_with_vision(
        self,
        model: str,
        messages: List[Dict],
        image_base64: Optional[str] = None,
        image_media_type: str = "image/jpeg",
        max_tokens: int = 1024,
        system_prompt: Optional[str] = None,
    ) -> Dict[str, Any]:

        formatted_messages = []

        if system_prompt:
            formatted_messages.append({"role": "system", "content": system_prompt})

        for msg in messages:
            formatted_msg = {"role": msg["role"], "content": msg["content"]}
            if msg["role"] == "user" and image_base64 and msg == messages[-1]:
                formatted_msg["images"] = [image_base64]
            formatted_messages.append(formatted_msg)

        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/api/chat",
                json={
                    "model": model,
                    "messages": formatted_messages,
                    "stream": False,
                    "options": {"num_predict": max_tokens}
                },
                timeout=120.0
            )

            if response.status_code == 200:
                data = response.json()
                return {
                    "text": data.get("message", {}).get("content", ""),
                    "model": model,
                    "usage": {
                        "input_tokens": data.get("prompt_eval_count", 0),
                        "output_tokens": data.get("eval_count", 0),
                    },
                    "stop_reason": "stop",
                }
            else:
                raise Exception(f"Ollama error: {response.text}")


class ZhipuProvider(AIProvider):
    """Z.ai / ZhipuAI GLM provider using Coding API"""

    # Coding API endpoint (vs General API at /api/paas/v4)
    BASE_URL = "https://api.z.ai/api/coding/paas/v4"

    KNOWN_MODELS = [
        ModelInfo(
            id="glm-4.6v",
            name="GLM 4.6V",
            provider=ProviderType.ZHIPU,
            supports_vision=True,
            supports_tools=True,
            context_window=128000,
            description="ZhipuAI GLM 4.6V - Vision-capable coding model"
        ),
        ModelInfo(
            id="glm-4-plus",
            name="GLM 4 Plus",
            provider=ProviderType.ZHIPU,
            supports_vision=False,
            supports_tools=True,
            context_window=128000,
            description="ZhipuAI GLM 4 Plus - Enhanced coding model"
        ),
        ModelInfo(
            id="glm-4-air",
            name="GLM 4 Air",
            provider=ProviderType.ZHIPU,
            supports_vision=False,
            supports_tools=True,
            context_window=128000,
            description="ZhipuAI GLM 4 Air - Fast lightweight model"
        ),
        ModelInfo(
            id="glm-4-flash",
            name="GLM 4 Flash",
            provider=ProviderType.ZHIPU,
            supports_vision=False,
            supports_tools=True,
            context_window=128000,
            description="ZhipuAI GLM 4 Flash - Ultra-fast model"
        ),
    ]

    @property
    def provider_type(self) -> ProviderType:
        return ProviderType.ZHIPU

    def list_models(self) -> List[ModelInfo]:
        """Return known Zhipu models"""
        return self.KNOWN_MODELS.copy()

    async def chat_with_vision(
        self,
        model: str,
        messages: List[Dict],
        image_base64: Optional[str] = None,
        image_media_type: str = "image/jpeg",
        max_tokens: int = 1024,
        system_prompt: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Send chat request to Z.ai Coding API (OpenAI-compatible format)"""

        formatted_messages = []

        if system_prompt:
            formatted_messages.append({"role": "system", "content": system_prompt})

        for msg in messages:
            if msg["role"] == "user" and image_base64 and msg == messages[-1]:
                # GLM-4V uses OpenAI-compatible image format
                content = [
                    {"type": "text", "text": msg["content"]},
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:{image_media_type};base64,{image_base64}"
                        }
                    }
                ]
                formatted_messages.append({"role": "user", "content": content})
            else:
                formatted_messages.append(msg)

        headers = {
            "Authorization": f"Bearer {self.config.api_key}",
            "Content-Type": "application/json",
        }

        payload = {
            "model": model,
            "messages": formatted_messages,
            "max_tokens": max_tokens,
        }

        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.BASE_URL}/chat/completions",
                headers=headers,
                json=payload,
                timeout=120.0
            )

            if response.status_code != 200:
                raise Exception(f"Z.ai API error ({response.status_code}): {response.text}")

            data = response.json()

            return {
                "text": data.get("choices", [{}])[0].get("message", {}).get("content", ""),
                "model": model,
                "usage": {
                    "input_tokens": data.get("usage", {}).get("prompt_tokens", 0),
                    "output_tokens": data.get("usage", {}).get("completion_tokens", 0),
                },
                "stop_reason": data.get("choices", [{}])[0].get("finish_reason"),
            }


class ProviderManager:
    """Manages all AI providers and model selection"""

    ENV_KEYS = {
        ProviderType.OLLAMA: None,  # No key needed
        ProviderType.ZHIPU: "ZAI_API_KEY",  # Z.ai / ZhipuAI
    }

    def __init__(self):
        self._providers: Dict[ProviderType, AIProvider] = {}
        self._initialize_providers()

    def _initialize_providers(self):
        """Initialize all providers based on available API keys"""
        provider_classes = {
            ProviderType.OLLAMA: OllamaProvider,
            ProviderType.ZHIPU: ZhipuProvider,
        }

        for provider_type, provider_class in provider_classes.items():
            env_key = self.ENV_KEYS.get(provider_type)
            api_key = os.environ.get(env_key) if env_key else None

            config = ProviderConfig(
                provider_type=provider_type,
                api_key=api_key,
                base_url=os.environ.get("OLLAMA_BASE_URL") if provider_type == ProviderType.OLLAMA else None
            )

            self._providers[provider_type] = provider_class(config)

    def get_available_providers(self) -> List[Tuple[ProviderType, bool]]:
        """Get list of providers and their availability status"""
        result = []
        for provider_type, provider in self._providers.items():
            result.append((provider_type, provider.is_available()))
        return result

    def get_provider(self, provider_type: ProviderType) -> Optional[AIProvider]:
        """Get a specific provider"""
        return self._providers.get(provider_type)

    def list_all_models(self, vision_only: bool = False) -> List[ModelInfo]:
        """List all available models from all configured providers"""
        all_models = []

        for provider_type, provider in self._providers.items():
            if provider.is_available():
                try:
                    models = provider.list_models()
                    if vision_only:
                        models = [m for m in models if m.supports_vision]
                    all_models.extend(models)
                except Exception as e:
                    print(f"Warning: Could not list models for {provider_type.value}: {e}")

        return all_models

    def get_default_model(self, vision_required: bool = True) -> Optional[Tuple[ProviderType, ModelInfo]]:
        """Get the best available default model"""
        # Priority order for providers
        priority = [
            ProviderType.ZHIPU,  # Z.ai GLM models (preferred)
            ProviderType.OLLAMA,  # Local models
        ]

        for provider_type in priority:
            provider = self._providers.get(provider_type)
            if provider and provider.is_available():
                try:
                    models = provider.list_models()
                    for model in models:
                        if not vision_required or model.supports_vision:
                            return (provider_type, model)
                except Exception:
                    continue

        return None

    def print_status(self):
        """Print status of all providers"""
        print("\n" + "=" * 60)
        print("AI Provider Status")
        print("=" * 60)

        for provider_type, provider in self._providers.items():
            env_key = self.ENV_KEYS.get(provider_type, "N/A")
            available = provider.is_available()
            status = "READY" if available else "NOT CONFIGURED"
            icon = "✅" if available else "❌"

            print(f"{icon} {provider_type.value.upper():12} - {status}")
            if env_key and not available:
                print(f"   Set {env_key} to enable")

            if available:
                try:
                    models = provider.list_models()
                    vision_models = [m for m in models if m.supports_vision]
                    print(f"   {len(models)} models ({len(vision_models)} with vision)")
                except Exception as e:
                    print(f"   Could not list models: {e}")

        print("=" * 60 + "\n")


def select_model_interactive(manager: ProviderManager, vision_required: bool = True) -> Optional[Tuple[AIProvider, ModelInfo]]:
    """Interactive model selection"""
    models = manager.list_all_models(vision_only=vision_required)

    if not models:
        print("No models available. Please configure at least one API key:")
        for provider_type, env_key in manager.ENV_KEYS.items():
            if env_key:
                print(f"  export {env_key}='your-key'")
        return None

    print("\nAvailable Models:")
    print("-" * 60)

    # Group by provider
    by_provider: Dict[ProviderType, List[ModelInfo]] = {}
    for model in models:
        if model.provider not in by_provider:
            by_provider[model.provider] = []
        by_provider[model.provider].append(model)

    idx = 1
    model_map = {}

    for provider_type, provider_models in by_provider.items():
        print(f"\n{provider_type.value.upper()}:")
        for model in provider_models:
            print(f"  [{idx}] {model}")
            model_map[idx] = model
            idx += 1

    print("-" * 60)

    while True:
        try:
            choice = input(f"Select model [1-{len(model_map)}] (or 'q' to quit): ").strip()
            if choice.lower() == 'q':
                return None

            choice_idx = int(choice)
            if choice_idx in model_map:
                selected = model_map[choice_idx]
                provider = manager.get_provider(selected.provider)
                return (provider, selected)
            else:
                print(f"Invalid choice. Enter 1-{len(model_map)}")
        except ValueError:
            print("Please enter a number")


# Convenience function
def get_provider_manager() -> ProviderManager:
    """Get a configured provider manager"""
    return ProviderManager()
