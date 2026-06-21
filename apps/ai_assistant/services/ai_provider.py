from django.conf import settings


class BaseAIProvider:
    def generate_text(self, prompt: str) -> str:
        raise NotImplementedError("Provider must implement generate_text method.")


class LocalFallbackProvider(BaseAIProvider):
    def generate_text(self, prompt: str) -> str:
        return (
            "AI yorumu şu anda gerçek bir modelden alınamadı. "
            "Ancak veri analizi işlemlerine AI olmadan devam edebilirsiniz."
        )


def get_ai_provider():
    """
    AI_PROVIDER değerine göre uygun AI provider döndürür.

    Desteklenen değerler:
    - gemini
    - groq
    - openrouter
    - auto
    - fallback

    auto modu:
    Groq -> OpenRouter -> Gemini -> Fallback sırasıyla denenecek.
    """

    provider = getattr(settings, "AI_PROVIDER", "fallback").lower().strip()

    if provider == "gemini":
        try:
            from .gemini_provider import GeminiProvider
            return GeminiProvider()
        except Exception:
            return LocalFallbackProvider()

    if provider == "groq":
        try:
            from .groq_provider import GroqProvider
            return GroqProvider()
        except Exception:
            return LocalFallbackProvider()

    if provider == "openrouter":
        try:
            from .openrouter_provider import OpenRouterProvider
            return OpenRouterProvider()
        except Exception:
            return LocalFallbackProvider()

    if provider == "auto":
        try:
            from .auto_provider import AutoAIProvider
            return AutoAIProvider()
        except Exception:
            return LocalFallbackProvider()

    return LocalFallbackProvider()
