"""AI client factory for different LLM providers."""

import os
import logging
from typing import Optional, Any
from openai import OpenAI
from azure.ai.inference import ChatCompletionsClient
from azure.core.credentials import AzureKeyCredential

logger = logging.getLogger(__name__)


class AIClientFactory:
    """Factory for creating AI clients for different providers."""

    @staticmethod
    def create_client(provider: str = "auto") -> Optional[Any]:
        """
        Create an AI client based on environment configuration.

        Args:
            provider: The AI provider to use ('openai', 'azure', 'lmstudio', 'auto')

        Returns:
            Configured AI client or None if not configured
        """
        if provider == "auto":
            provider = AIClientFactory._detect_provider()

        if provider == "openai":
            return AIClientFactory._create_openai_client()
        elif provider == "azure":
            return AIClientFactory._create_azure_client()
        elif provider == "lmstudio":
            return AIClientFactory._create_lmstudio_client()
        else:
            logger.warning(f"Unknown provider: {provider}")
            return None

    @staticmethod
    def _detect_provider() -> str:
        """Auto-detect which AI provider is configured."""
        # Check for LM Studio first (local)
        if os.getenv("LM_STUDIO_BASE_URL"):
            return "lmstudio"
        # Check for Azure
        elif os.getenv("AZURE_OPENAI_API_KEY"):
            return "azure"
        # Check for OpenAI
        elif os.getenv("OPENAI_API_KEY"):
            return "openai"
        # Check for GitHub Models
        elif os.getenv("GITHUB_TOKEN"):
            return "openai"  # GitHub Models uses OpenAI client
        else:
            return "openai"  # Default fallback

    @staticmethod
    def _create_openai_client() -> Optional[OpenAI]:
        """Create OpenAI client."""
        api_key = os.getenv("OPENAI_API_KEY") or os.getenv("GITHUB_TOKEN")
        if not api_key:
            return None

        base_url = None
        if os.getenv("GITHUB_TOKEN"):
            base_url = "https://models.inference.ai.azure.com"

        try:
            client = OpenAI(
                api_key=api_key,
                base_url=base_url
            )
            return client
        except Exception as e:
            logger.error(f"Failed to create OpenAI client: {e}")
            return None

    @staticmethod
    def _create_azure_client() -> Optional[ChatCompletionsClient]:
        """Create Azure OpenAI client."""
        api_key = os.getenv("AZURE_OPENAI_API_KEY")
        endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")

        if not api_key or not endpoint:
            return None

        try:
            client = ChatCompletionsClient(
                endpoint=endpoint,
                credential=AzureKeyCredential(api_key)
            )
            return client
        except Exception as e:
            logger.error(f"Failed to create Azure client: {e}")
            return None

    @staticmethod
    def _create_lmstudio_client() -> Optional[OpenAI]:
        """Create LM Studio client (OpenAI-compatible)."""
        base_url = os.getenv("LM_STUDIO_BASE_URL")
        if not base_url:
            return None

        try:
            # LM Studio doesn't require an API key for local usage
            client = OpenAI(
                api_key="lm-studio",  # Dummy key for LM Studio
                base_url=base_url
            )
            return client
        except Exception as e:
            logger.error(f"Failed to create LM Studio client: {e}")
            return None


class AIClientWrapper:
    """Wrapper class to provide unified interface for different AI clients."""

    def __init__(self, client: Any, provider: str = "auto"):
        """
        Initialize the AI client wrapper.

        Args:
            client: The underlying AI client
            provider: The provider type ('openai', 'azure', 'lmstudio')
        """
        self.client = client
        self.provider = provider or self._detect_provider()
        self.max_tokens = int(os.getenv("MAX_TOKENS", "2000"))
        self.temperature = float(os.getenv("TEMPERATURE", "0.7"))

    def _detect_provider(self) -> str:
        """Detect provider from client type."""
        if hasattr(self.client, 'chat'):
            return "azure"
        else:
            return "openai"  # OpenAI or LM Studio

    def generate(self, prompt: str) -> str:
        """
        Generate text using the AI client.

        Args:
            prompt: The prompt to send to the AI

        Returns:
            Generated text response
        """
        try:
            if self.provider == "azure":
                # Azure AI Inference client
                response = self.client.complete(
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=self.max_tokens,
                    temperature=self.temperature
                )
                return response.choices[0].message.content

            else:
                # OpenAI-compatible client (OpenAI, GitHub Models, LM Studio)
                response = self.client.chat.completions.create(
                    model=self._get_model_name(),
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=self.max_tokens,
                    temperature=self.temperature
                )
                raw_response = response.choices[0].message.content
                logger.info(f"Raw AI response length: {len(raw_response)}")
                logger.debug(f"Raw AI response: {raw_response}")
                return raw_response

        except Exception as e:
            logger.error(f"AI generation failed: {e}")
            raise

    def _get_model_name(self) -> str:
        """Get the appropriate model name for the provider."""
        if self.provider == "lmstudio":
            return os.getenv("LM_STUDIO_MODEL", "local-model")
        elif os.getenv("GITHUB_TOKEN"):
            return os.getenv("GITHUB_MODEL", "gpt-4o")
        else:
            return os.getenv("OPENAI_MODEL", "gpt-4")