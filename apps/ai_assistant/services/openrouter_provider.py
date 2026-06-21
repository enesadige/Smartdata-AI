import requests
from django.conf import settings
from .ai_provider import BaseAIProvider


class OpenRouterProvider(BaseAIProvider):
    def __init__(self):
        self.api_key = getattr(settings, "OPENROUTER_API_KEY", "").strip()
        self.model_name = getattr(
            settings,
            "OPENROUTER_MODEL",
            "openrouter/free"
        ).strip()

        self.site_url = getattr(
            settings,
            "OPENROUTER_SITE_URL",
            "http://localhost:8000"
        ).strip()

        self.app_name = getattr(
            settings,
            "OPENROUTER_APP_NAME",
            "SmartData AI"
        ).strip()

        self.api_url = "https://openrouter.ai/api/v1/chat/completions"

    def generate_text(self, prompt: str) -> str:
        if not self.api_key:
            return (
                "OpenRouter API anahtarı bulunamadı. "
                "OPENROUTER_API_KEY değerini .env dosyasına ekleyin."
            )

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": self.site_url,
            "X-Title": self.app_name,
        }

        payload = {
            "model": self.model_name,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "Sen teknik bilgisi olmayan kullanıcılara veri analizi "
                        "sonuçlarını sade Türkçe ile açıklayan bir asistansın. "
                        "Kısa, anlaşılır ve güvenli öneriler ver."
                    ),
                },
                {
                    "role": "user",
                    "content": prompt,
                },
            ],
            "temperature": 0.3,
            "max_tokens": 800,
        }

        try:
            response = requests.post(
                self.api_url,
                headers=headers,
                json=payload,
                timeout=30,
            )

            if response.status_code == 429:
                return (
                    "OpenRouter kullanım limiti geçici olarak doldu. "
                    "Veri analizine AI yorumu olmadan devam edebilirsiniz."
                )

            if response.status_code in [500, 502, 503, 504]:
                return (
                    "OpenRouter servisi şu anda yoğun veya geçici olarak kullanılamıyor. "
                    "Veri analizine AI yorumu olmadan devam edebilirsiniz."
                )

            if response.status_code in [401, 403]:
                return (
                    "OpenRouter API anahtarı geçersiz görünüyor. "
                    "Lütfen OPENROUTER_API_KEY değerini kontrol edin."
                )

            response.raise_for_status()
            data = response.json()

            return data["choices"][0]["message"]["content"].strip()

        except Exception:
            return (
                "OpenRouter üzerinden AI yorumu alınamadı. "
                "Veri analizine AI yorumu olmadan devam edebilirsiniz."
            )
