from types import SimpleNamespace
from unittest.mock import patch

import pandas as pd
from django.test import SimpleTestCase

from apps.charts.services.chart_data_builder import (
    ChartDataPreparationError,
    build_chart_data,
)
from apps.charts.services.chart_recommender import generate_chart_suggestions


@patch("apps.charts.services.chart_data_builder.ColumnProfile.objects")
class ChartDataBuilderTests(SimpleTestCase):
    def _session(self):
        return SimpleNamespace(id=1, dataset=SimpleNamespace())

    def _mock_no_excluded_columns(self, mock_profile_objects):
        mock_profile_objects.filter.return_value.values_list.return_value = []

    @patch("apps.charts.services.chart_data_builder.read_current_dataframe")
    def test_line_chart_converts_columns_and_drops_invalid_rows(self, mock_read_df, mock_profile_objects):
        self._mock_no_excluded_columns(mock_profile_objects)
        mock_read_df.return_value = pd.DataFrame(
            {
                "sale_date": ["2026-01-10", "not-a-date", "2026-02-05", "2026-02-20"],
                "amount": ["1.200,50 TL", "900", "bad-value", "300,25"],
            }
        )

        data = build_chart_data(
            self._session(),
            x_col="sale_date",
            y_col="amount",
            aggregation="sum",
            chart_type="line",
        )

        self.assertEqual(
            data,
            [
                {"sale_date": "2026-01", "amount": 1200.5},
                {"sale_date": "2026-02", "amount": 300.25},
            ],
        )

    @patch("apps.charts.services.chart_data_builder.read_current_dataframe")
    def test_line_chart_parses_mixed_date_formats_with_dayfirst_and_groups_monthly(self, mock_read_df, mock_profile_objects):
        self._mock_no_excluded_columns(mock_profile_objects)
        mock_read_df.return_value = pd.DataFrame(
            {
                "sale_date": ["2025-01-01", "2025/02/01", "18-02-2025", "01.03.2025", "bad-date"],
                "amount": ["100", "200", "300", "400", "500"],
            }
        )

        data = build_chart_data(
            self._session(),
            x_col="sale_date",
            y_col="amount",
            aggregation="sum",
            chart_type="line",
        )

        self.assertEqual(
            data,
            [
                {"sale_date": "2025-01", "amount": 100},
                {"sale_date": "2025-02", "amount": 500},
                {"sale_date": "2025-03", "amount": 400},
            ],
        )

    @patch("apps.charts.services.chart_data_builder.read_current_dataframe")
    def test_line_chart_raises_clear_error_when_not_enough_valid_rows_remain(self, mock_read_df, mock_profile_objects):
        self._mock_no_excluded_columns(mock_profile_objects)
        mock_read_df.return_value = pd.DataFrame(
            {
                "sale_date": ["2026-01-10", "invalid-date", None],
                "amount": ["100", "200", "300"],
            }
        )

        with self.assertRaisesRegex(
            ChartDataPreparationError,
            "tarih formatına çevrilemedi",
        ):
            build_chart_data(
                self._session(),
                x_col="sale_date",
                y_col="amount",
                aggregation="sum",
                chart_type="line",
            )

    @patch("apps.charts.services.chart_data_builder.read_current_dataframe")
    def test_bar_chart_uses_safe_numeric_series_before_sum(self, mock_read_df, mock_profile_objects):
        self._mock_no_excluded_columns(mock_profile_objects)
        mock_read_df.return_value = pd.DataFrame(
            {
                "category": ["A", "A", "B", "B"],
                "amount": ["₺1.200,50", "300 TL", "bad-value", "1,50"],
            }
        )

        data = build_chart_data(
            self._session(),
            x_col="category",
            y_col="amount",
            aggregation="sum",
            chart_type="bar",
        )

        self.assertEqual(
            data,
            [
                {"category": "A", "amount": 1500.5},
                {"category": "B", "amount": 1.5},
            ],
        )

    @patch("apps.charts.services.chart_data_builder.read_current_dataframe")
    def test_scatter_chart_drops_rows_that_cannot_be_converted_to_numeric(self, mock_read_df, mock_profile_objects):
        self._mock_no_excluded_columns(mock_profile_objects)
        mock_read_df.return_value = pd.DataFrame(
            {
                "price": ["₺1.200,50", "bad", "300 TL", "450 TL"],
                "quantity": ["2", "4", "3", "5"],
            }
        )

        data = build_chart_data(
            self._session(),
            x_col="price",
            y_col="quantity",
            aggregation="sum",
            chart_type="scatter",
        )

        self.assertEqual(
            data,
            [
                {"price": 1200.5, "quantity": 2.0},
                {"price": 300.0, "quantity": 3.0},
                {"price": 450.0, "quantity": 5.0},
            ],
        )

    @patch("apps.charts.services.chart_data_builder.read_current_dataframe")
    def test_histogram_uses_safe_numeric_series_for_x_column(self, mock_read_df, mock_profile_objects):
        self._mock_no_excluded_columns(mock_profile_objects)
        mock_read_df.return_value = pd.DataFrame(
            {
                "amount": ["₺1.200,50", "1.300,50 TL", "bad", "", "1400"],
                "count": [1, 1, 1, 1, 1],
            }
        )

        data = build_chart_data(
            self._session(),
            x_col="amount",
            y_col="count",
            aggregation="count",
            chart_type="histogram",
        )

        self.assertTrue(data)
        self.assertEqual(sum(row["count"] for row in data), 3)

    @patch("apps.charts.services.chart_data_builder.read_current_dataframe")
    def test_bar_chart_error_explains_numeric_conversion_failure(self, mock_read_df, mock_profile_objects):
        self._mock_no_excluded_columns(mock_profile_objects)
        mock_read_df.return_value = pd.DataFrame(
            {
                "category": ["A", "B", "C"],
                "amount": ["hatalı", "boş", None],
            }
        )

        with self.assertRaisesRegex(
            ChartDataPreparationError,
            "'amount' kolonu sayısal formata dönüştürülemedi",
        ):
            build_chart_data(
                self._session(),
                x_col="category",
                y_col="amount",
                aggregation="sum",
                chart_type="bar",
            )

    @patch("apps.charts.services.chart_data_builder.read_current_dataframe")
    def test_scatter_chart_error_explains_pairwise_numeric_conversion_failure(self, mock_read_df, mock_profile_objects):
        self._mock_no_excluded_columns(mock_profile_objects)
        mock_read_df.return_value = pd.DataFrame(
            {
                "price": ["100", "hatalı", "300"],
                "quantity": ["boş", "2", "adet"],
            }
        )

        with self.assertRaisesRegex(
            ChartDataPreparationError,
            "ikisi de geçerli sayıya dönüşen 0 satır kaldı",
        ):
            build_chart_data(
                self._session(),
                x_col="price",
                y_col="quantity",
                aggregation="sum",
                chart_type="scatter",
            )

    @patch("apps.charts.services.chart_data_builder.read_current_dataframe")
    def test_chart_data_builder_rejects_excluded_columns(self, mock_read_df, mock_profile_objects):
        mock_read_df.return_value = pd.DataFrame(
            {
                "category": ["A", "B"],
                "secret_amount": [100, 200],
            }
        )
        mock_profile_objects.filter.return_value.values_list.return_value = ["secret_amount"]

        with self.assertRaisesRegex(
            ChartDataPreparationError,
            "Analiz dışı bırakılmış kolonlar",
        ):
            build_chart_data(
                self._session(),
                x_col="category",
                y_col="secret_amount",
                aggregation="sum",
                chart_type="bar",
            )

    @patch("apps.charts.services.chart_data_builder.read_current_dataframe")
    def test_line_chart_requires_at_least_two_monthly_periods(self, mock_read_df, mock_profile_objects):
        self._mock_no_excluded_columns(mock_profile_objects)
        mock_read_df.return_value = pd.DataFrame(
            {
                "sale_date": ["2026-01-01", "2026-01-15", "2026-01-20"],
                "amount": ["100", "200", "300"],
            }
        )

        with self.assertRaisesRegex(
            ChartDataPreparationError,
            "Line chart için en az 2 farklı tarih/period gerekir",
        ):
            build_chart_data(
                self._session(),
                x_col="sale_date",
                y_col="amount",
                aggregation="sum",
                chart_type="line",
            )

    @patch("apps.charts.services.chart_data_builder.read_current_dataframe")
    def test_bar_chart_requires_at_least_two_categories(self, mock_read_df, mock_profile_objects):
        self._mock_no_excluded_columns(mock_profile_objects)
        mock_read_df.return_value = pd.DataFrame(
            {
                "category": ["A", "A", "A"],
                "amount": ["100", "200", "300"],
            }
        )

        with self.assertRaisesRegex(
            ChartDataPreparationError,
            "bar grafik için en az 2 farklı kategori gerekir",
        ):
            build_chart_data(
                self._session(),
                x_col="category",
                y_col="amount",
                aggregation="sum",
                chart_type="bar",
            )

    @patch("apps.charts.services.chart_data_builder.read_current_dataframe")
    def test_scatter_chart_requires_at_least_three_valid_pairs(self, mock_read_df, mock_profile_objects):
        self._mock_no_excluded_columns(mock_profile_objects)
        mock_read_df.return_value = pd.DataFrame(
            {
                "price": ["100", "bad", "300"],
                "quantity": ["1", "2", "3"],
            }
        )

        with self.assertRaisesRegex(
            ChartDataPreparationError,
            "En az 3 geçerli x-y çifti gerekir",
        ):
            build_chart_data(
                self._session(),
                x_col="price",
                y_col="quantity",
                aggregation="sum",
                chart_type="scatter",
            )


class ChartRecommenderTests(SimpleTestCase):
    def _profile(self, column_name, detected_type, unique_count=10, missing_ratio=0, exclude_from_analysis=False):
        return SimpleNamespace(
            column_name=column_name,
            detected_type=detected_type,
            user_confirmed_type=None,
            unique_count=unique_count,
            missing_ratio=missing_ratio,
            exclude_from_analysis=exclude_from_analysis,
        )

    @patch("apps.charts.services.chart_recommender.ColumnProfile.objects")
    def test_sales_line_chart_suggestions_prioritize_real_sales_metrics(self, mock_objects):
        session = SimpleNamespace(dataset=SimpleNamespace(data_category="sales"))
        mock_objects.filter.return_value = [
            self._profile("tarih", "datetime"),
            self._profile("toplam_tutar", "money"),
            self._profile("adet", "numeric"),
            self._profile("birim_fiyat", "money"),
            self._profile("maliyet", "money"),
            self._profile("indirim_orani", "numeric"),
            self._profile("kategori", "categorical", unique_count=4),
        ]

        suggestions = generate_chart_suggestions(session)
        titles = {suggestion["title"] for suggestion in suggestions}
        line_y_columns = {
            suggestion["y_column"]
            for suggestion in suggestions
            if suggestion["chart_type"] == "line"
        }

        self.assertIn("Aylara Göre Toplam Satış", titles)
        self.assertIn("Kategoriye Göre Toplam Gelir", titles)
        self.assertIn("toplam_tutar", line_y_columns)
        self.assertIn("adet", line_y_columns)
        self.assertNotIn("birim_fiyat", line_y_columns)
        self.assertNotIn("maliyet", line_y_columns)
        self.assertNotIn("indirim_orani", line_y_columns)

    @patch("apps.charts.services.chart_recommender.ColumnProfile.objects")
    def test_stock_category_uses_stock_specific_chart_rules(self, mock_objects):
        session = SimpleNamespace(dataset=SimpleNamespace(data_category="stock"))
        mock_objects.filter.return_value = [
            self._profile("urun_adi", "categorical"),
            self._profile("stok_miktari", "numeric"),
            self._profile("depo", "categorical"),
            self._profile("kategori", "categorical"),
        ]

        suggestions = generate_chart_suggestions(session)
        titles = {suggestion["title"] for suggestion in suggestions}

        self.assertIn("Ürünlere Göre Stok Miktarı", titles)
        self.assertIn("Kategoriye Göre Stok", titles)
        self.assertIn("Depoya Göre Stok", titles)

    @patch("apps.charts.services.chart_recommender.ColumnProfile.objects")
    def test_customer_category_uses_customer_specific_chart_rules(self, mock_objects):
        session = SimpleNamespace(dataset=SimpleNamespace(data_category="customer"))
        mock_objects.filter.return_value = [
            self._profile("kayit_tarihi", "datetime"),
            self._profile("musteri_adi", "categorical"),
            self._profile("sehir", "categorical"),
            self._profile("segment", "categorical"),
        ]

        suggestions = generate_chart_suggestions(session)
        titles = {suggestion["title"] for suggestion in suggestions}

        self.assertIn("Şehre Göre Müşteri Sayısı", titles)
        self.assertIn("Müşteri Segment Dağılımı", titles)
        self.assertIn("Aylara Göre Yeni Müşteri", titles)

    @patch("apps.charts.services.chart_recommender.ColumnProfile.objects")
    def test_identifier_like_columns_are_excluded_from_chart_suggestions(self, mock_objects):
        session = SimpleNamespace(dataset=SimpleNamespace(data_category="sales"))
        mock_objects.filter.return_value = [
            self._profile("satis_id", "numeric"),
            self._profile("urun_kodu", "categorical"),
            self._profile("fatura_no", "numeric"),
            self._profile("musteri_id", "numeric"),
            self._profile("tarih", "datetime"),
            self._profile("toplam_tutar", "money"),
            self._profile("urun_adi", "categorical"),
            self._profile("adet", "numeric"),
        ]

        suggestions = generate_chart_suggestions(session)
        used_columns = {
            column
            for suggestion in suggestions
            for column in (suggestion["x_column"], suggestion["y_column"])
        }

        self.assertNotIn("satis_id", used_columns)
        self.assertNotIn("urun_kodu", used_columns)
        self.assertNotIn("fatura_no", used_columns)
        self.assertNotIn("musteri_id", used_columns)

    @patch("apps.charts.services.chart_recommender.ColumnProfile.objects")
    def test_sparse_note_and_description_columns_are_excluded_from_auto_suggestions(self, mock_objects):
        session = SimpleNamespace(dataset=SimpleNamespace(data_category="sales"))
        mock_objects.filter.return_value = [
            self._profile("tarih", "datetime"),
            self._profile("toplam_tutar", "money"),
            self._profile("urun_adi", "categorical"),
            self._profile("adet", "numeric"),
            self._profile("depo_notu", "text", unique_count=50),
            self._profile("satis_notu", "text", unique_count=40),
            self._profile("açıklama", "text", unique_count=45),
            self._profile("description", "text", unique_count=60),
            self._profile("kampanya", "categorical", unique_count=3, missing_ratio=0.85),
        ]

        suggestions = generate_chart_suggestions(session)
        used_columns = {
            column
            for suggestion in suggestions
            for column in (suggestion["x_column"], suggestion["y_column"])
        }

        self.assertNotIn("depo_notu", used_columns)
        self.assertNotIn("satis_notu", used_columns)
        self.assertNotIn("açıklama", used_columns)
        self.assertNotIn("description", used_columns)
        self.assertNotIn("kampanya", used_columns)

    @patch("apps.charts.services.chart_recommender.ColumnProfile.objects")
    def test_chart_suggestions_are_quality_scored_filtered_and_limited(self, mock_objects):
        session = SimpleNamespace(dataset=SimpleNamespace(data_category="sales"))
        mock_objects.filter.return_value = [
            self._profile("tarih", "datetime", missing_ratio=0.02),
            self._profile("toplam_tutar", "money", missing_ratio=0.01),
            self._profile("adet", "numeric", missing_ratio=0.05),
            self._profile("urun_adi", "categorical", unique_count=12, missing_ratio=0.02),
            self._profile("kategori", "categorical", unique_count=5, missing_ratio=0.01),
            self._profile("kanal", "categorical", unique_count=4, missing_ratio=0.02),
            self._profile("odeme_tipi", "categorical", unique_count=3, missing_ratio=0.01),
            self._profile("sehir", "categorical", unique_count=10, missing_ratio=0.03),
            self._profile("birim_fiyat", "money", missing_ratio=0.01),
            self._profile("satis_notu", "text", unique_count=80, missing_ratio=0.1),
            self._profile("kampanya", "categorical", unique_count=3, missing_ratio=0.8),
        ]

        suggestions = generate_chart_suggestions(session)
        used_columns = {
            column
            for suggestion in suggestions
            for column in (suggestion["x_column"], suggestion["y_column"])
        }

        self.assertLessEqual(len(suggestions), 6)
        self.assertGreaterEqual(len(suggestions), 3)
        self.assertTrue(all(suggestion["quality_score"] >= 0.72 for suggestion in suggestions))
        self.assertEqual(
            [suggestion["quality_score"] for suggestion in suggestions],
            sorted([suggestion["quality_score"] for suggestion in suggestions], reverse=True),
        )
        self.assertNotIn("birim_fiyat", used_columns)
        self.assertNotIn("satis_notu", used_columns)
        self.assertNotIn("kampanya", used_columns)

    @patch("apps.charts.services.chart_recommender.ColumnProfile.objects")
    def test_excluded_columns_are_not_used_in_chart_suggestions(self, mock_objects):
        session = SimpleNamespace(dataset=SimpleNamespace(data_category="sales"))
        mock_objects.filter.return_value = [
            self._profile("tarih", "datetime"),
            self._profile("toplam_tutar", "money", exclude_from_analysis=True),
            self._profile("urun_adi", "categorical"),
            self._profile("adet", "numeric"),
        ]

        suggestions = generate_chart_suggestions(session)
        used_columns = {
            column
            for suggestion in suggestions
            for column in (suggestion["x_column"], suggestion["y_column"])
        }

        self.assertNotIn("toplam_tutar", used_columns)
