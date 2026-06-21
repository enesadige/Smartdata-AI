from types import SimpleNamespace
from unittest.mock import patch

from django.test import SimpleTestCase, override_settings

from apps.ai_assistant.services.ai_provider import (
    get_ai_provider,
    reset_ai_provider_cache_for_tests,
)
from apps.ai_assistant.services.prompt_builder import build_chart_comment_prompt


class PromptBuilderTests(SimpleTestCase):
    @patch("apps.profiling.models.ColumnProfile.objects")
    def test_chart_comment_prompt_rejects_excluded_columns(self, mock_profile_objects):
        mock_profile_objects.filter.return_value.values_list.return_value = ["secret_amount"]
        dataset = SimpleNamespace(
            file_name="sales.csv",
            get_data_category_display=lambda: "Satış verisi",
        )

        with self.assertRaisesRegex(ValueError, "Analiz dışı bırakılmış kolonlar"):
            build_chart_comment_prompt(
                dataset,
                chart_title="Gizli tutar",
                chart_type="bar",
                x_col="category",
                y_col="secret_amount",
                chart_data=[{"category": "A", "secret_amount": 100}],
            )


class ProviderRouterTests(SimpleTestCase):
    def setUp(self):
        reset_ai_provider_cache_for_tests()

    def tearDown(self):
        reset_ai_provider_cache_for_tests()

    @override_settings(AI_PROVIDER="gemini", GEMINI_API_KEY="gemini-key", GROQ_API_KEY="groq-key")
    def test_router_prefers_gemini_when_available(self):
        class FakeGemini:
            provider_name = "gemini"

            def is_configured(self):
                return True

            def health_check(self):
                return None

            def generate_text(self, prompt):
                return "gemini-ok"

        class FakeGroq:
            provider_name = "groq"

            def is_configured(self):
                return True

            def health_check(self):
                return None

            def generate_text(self, prompt):
                return "groq-ok"

        with patch("apps.ai_assistant.services.gemini_provider.GeminiProvider", FakeGemini), patch(
            "apps.ai_assistant.services.groq_provider.GroqProvider", FakeGroq
        ):
            provider = get_ai_provider()
            self.assertEqual(provider.generate_text("test"), "gemini-ok")

    @override_settings(AI_PROVIDER="gemini", GEMINI_API_KEY="gemini-key", GROQ_API_KEY="groq-key")
    def test_router_falls_back_to_groq_when_gemini_health_check_fails(self):
        class FakeGemini:
            provider_name = "gemini"

            def is_configured(self):
                return True

            def health_check(self):
                raise RuntimeError("quota exceeded")

            def generate_text(self, prompt):
                raise RuntimeError("quota exceeded")

        class FakeGroq:
            provider_name = "groq"

            def is_configured(self):
                return True

            def health_check(self):
                return None

            def generate_text(self, prompt):
                return "groq-ok"

        with patch("apps.ai_assistant.services.gemini_provider.GeminiProvider", FakeGemini), patch(
            "apps.ai_assistant.services.groq_provider.GroqProvider", FakeGroq
        ):
            provider = get_ai_provider()
            self.assertEqual(provider.generate_text("test"), "groq-ok")

    @override_settings(AI_PROVIDER="fallback", GEMINI_API_KEY="", GROQ_API_KEY="")
    def test_router_returns_local_fallback_when_no_provider_available(self):
        provider = get_ai_provider()
        response = provider.generate_text("test")
        self.assertIn("AI sağlayıcısı", response)
