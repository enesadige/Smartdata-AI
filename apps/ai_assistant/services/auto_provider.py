from .ai_provider import BaseAIProvider, LocalFallbackProvider


class AutoAIProvider(BaseAIProvider):
    """
    Provider sırası:
    1. Groq
    2. OpenRouter
    3. Gemini
    4. LocalFallback

    Amaç:
    Bir provider kota, yoğunluk veya key hatası verirse sıradaki provider'a geçmek.
    """

    def __init__(self):
        self.providers = []

        try:
            from .groq_provider import GroqProvider
            self.providers.append(GroqProvider())
        except Exception:
            pass

        try:
            from .openrouter_provider import OpenRouterProvider
            self.providers.append(OpenRouterProvider())
        except Exception:
            pass

        try:
            from .gemini_provider import GeminiProvider
            self.providers.append(GeminiProvider())
        except Exception:
            pass

        self.providers.append(LocalFallbackProvider())

    def _is_failure_message(self, text: str) -> bool:
        """
        Provider hata fırlatmak yerine kullanıcı dostu hata mesajı döndürebilir.
        Bu mesajları başarısız kabul edip sıradaki provider'a geçiyoruz.
        """
        if not text:
            return True

        lowered = text.lower()

        failure_keywords = [
            "api anahtarı bulunamadı",
            "api anahtarı geçersiz",
            "kullanım limiti",
            "limit",
            "quota",
            "yoğun",
            "unavailable",
            "resource_exhausted",
            "ai servisi kullanılamıyor",
            "ai yorumu şu anda alınamadı",
            "üzerinden ai yorumu alınamadı",
            "yorum alınamadı",
        ]

        return any(keyword in lowered for keyword in failure_keywords)

    def generate_text(self, prompt: str) -> str:
        last_message = None

        for provider in self.providers:
            try:
                result = provider.generate_text(prompt)
                last_message = result

                if not self._is_failure_message(result):
                    return result

            except Exception as e:
                last_message = str(e)
                continue

        return (
            "AI yorumu şu anda hiçbir sağlayıcıdan alınamadı. "
            "Veri analizine AI olmadan devam edebilirsiniz."
        )
