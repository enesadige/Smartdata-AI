from django.conf import settings
from .ai_provider import BaseAIProvider


class GeminiProvider(BaseAIProvider):
    def __init__(self):
        self.api_key = getattr(settings, "GEMINI_API_KEY", "").strip()
        self.model_name = getattr(settings, "GEMINI_MODEL", "gemini-2.5-flash").strip()
        self.fallback_model = getattr(settings, "GEMINI_FALLBACK_MODEL", "gemini-2.0-flash").strip()

        self.client = None

        if not self.api_key:
            return

        try:
            from google import genai
            self.client = genai.Client(api_key=self.api_key)
        except Exception:
            self.client = None

    def _generate_with_model(self, prompt: str, model_name: str) -> str:
        response = self.client.models.generate_content(
            model=model_name,
            contents=prompt,
        )
        return response.text or ""

    def generate_text(self, prompt: str) -> str:
        if not self.client:
            return (
                "AI servisi kullanılamıyor. Gemini API anahtarı eksik olabilir "
                "veya google-genai paketi kurulu olmayabilir."
            )

        try:
            return self._generate_with_model(prompt, self.model_name)

        except Exception as first_error:
            error_text = str(first_error)

            # Free tier quota / rate limit
            if (
                "429" in error_text
                or "RESOURCE_EXHAUSTED" in error_text
                or "quota" in error_text.lower()
            ):
                return (
                    "AI kullanım limiti geçici olarak doldu. "
                    "Veri analizine AI yorumu olmadan devam edebilirsiniz."
                )

            # Model overload / temporary unavailable
            if (
                "503" in error_text
                or "UNAVAILABLE" in error_text
                or "high demand" in error_text.lower()
            ):
                # Önce fallback Gemini modelini dene
                try:
                    return self._generate_with_model(prompt, self.fallback_model)
                except Exception:
                    return (
                        "AI servisi şu anda yoğun olduğu için yorum alınamadı. "
                        "Veri analizine AI yorumu olmadan devam edebilirsiniz."
                    )

            # API key invalid / expired
            if (
                "API key" in error_text
                or "API_KEY_INVALID" in error_text
                or "expired" in error_text.lower()
            ):
                return (
                    "AI servisine bağlanılamadı. Gemini API anahtarı geçersiz "
                    "veya süresi dolmuş görünüyor."
                )

            return (
                "AI yorumu şu anda alınamadı. "
                "Veri analizine AI olmadan devam edebilirsiniz."
            )
