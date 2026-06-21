from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase, TestCase
from unittest.mock import patch
import os
import tempfile

import pandas as pd
from rest_framework.test import APIClient

from apps.charts.services.chart_data_builder import ChartDataPreparationError
from apps.core.api import error_response
from apps.core.services.dataframe_store import read_current_dataframe
from apps.core.utils.dataframe_utils import safe_numeric_series
from apps.datasets.models import AnalysisSession


class AnalysisWorkflowApiTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="owner", password="pass12345")
        self.other_user = User.objects.create_user(username="other", password="pass12345")
        self.client = APIClient()
        self.client.force_authenticate(self.user)

    def _upload_dataset(self):
        file_obj = SimpleUploadedFile(
            "sales.csv",
            b"tarih,urun,tutar\n2026-01-01,Kalem,120\n2026-01-02,Defter,80\n",
            content_type="text/csv",
        )
        response = self.client.post(
            "/api/datasets/",
            {
                "original_file": file_obj,
                "data_category": "sales",
                "user_description": "Kirtasiye satis verisi",
                "storage_preference": "keep_all",
            },
            format="multipart",
        )
        self.assertEqual(response.status_code, 201)
        self.assertTrue(response.data["success"])
        return response.data["data"]["analysis_session"]["id"]

    def test_upload_creates_analysis_session_and_profile_endpoint_works(self):
        session_id = self._upload_dataset()

        response = self.client.get(f"/api/analysis/{session_id}/profile/")

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data["success"])
        self.assertEqual(len(response.data["data"]), 3)

    def test_analysis_endpoints_are_scoped_to_owner(self):
        session_id = self._upload_dataset()
        self.client.force_authenticate(self.other_user)

        response = self.client.get(f"/api/analysis/{session_id}/preview/")

        self.assertEqual(response.status_code, 404)
        self.assertFalse(response.data["success"])
        self.assertEqual(AnalysisSession.objects.count(), 1)

    @patch("apps.core.analysis_views.build_chart_data")
    def test_generate_chart_returns_error_reason_when_chart_data_cannot_be_built(self, mock_build_chart_data):
        session_id = self._upload_dataset()
        mock_build_chart_data.side_effect = ChartDataPreparationError(
            "'toplam_tutar' kolonu sayısal formata dönüştürülemedi"
        )

        response = self.client.post(
            f"/api/analysis/{session_id}/generate-chart/",
            {
                "chart_type": "bar",
                "title": "Tutar grafiği",
                "x_column": "urun",
                "y_column": "toplam_tutar",
                "aggregation": "sum",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertFalse(response.data["success"])
        self.assertEqual(
            response.data["error_reason"],
            "'toplam_tutar' kolonu sayısal formata dönüştürülemedi",
        )

class DataFrameUtilsTests(SimpleTestCase):
    def test_safe_numeric_series_normalizes_common_csv_excel_number_formats(self):
        series = pd.Series(
            [
                "₺1.200,50",
                "1.200,50 TL",
                "1200 TL",
                "1,50",
                "",
                None,
                "hatalı",
                "1,200.50",
                "1.200",
            ]
        )

        result = safe_numeric_series(series)

        self.assertEqual(result.iloc[0], 1200.50)
        self.assertEqual(result.iloc[1], 1200.50)
        self.assertEqual(result.iloc[2], 1200)
        self.assertEqual(result.iloc[3], 1.50)
        self.assertTrue(pd.isna(result.iloc[4]))
        self.assertTrue(pd.isna(result.iloc[5]))
        self.assertTrue(pd.isna(result.iloc[6]))
        self.assertEqual(result.iloc[7], 1200.50)
        self.assertEqual(result.iloc[8], 1200)


class DataFrameStoreTests(SimpleTestCase):
    def test_read_current_dataframe_prefers_cleaned_file_over_original_file(self):
        original_path = None
        cleaned_path = None
        try:
            with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as original_file:
                original_path = original_file.name
                original_file.write("urun,tutar\nKalem,100\n")
            with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as cleaned_file:
                cleaned_path = cleaned_file.name
                cleaned_file.write("urun,tutar\nDefter,250\n")

            dataset = type(
                "DatasetLike",
                (),
                {
                    "file_type": "csv",
                    "original_file": type("FileLike", (), {"path": original_path})(),
                    "cleaned_file": type("FileLike", (), {"path": cleaned_path})(),
                },
            )()

            df = read_current_dataframe(dataset)

            self.assertEqual(df.to_dict(orient="records"), [{"urun": "Defter", "tutar": 250}])
        finally:
            for path in (original_path, cleaned_path):
                if path and os.path.exists(path):
                    os.remove(path)


class ApiResponseTests(SimpleTestCase):
    def test_error_response_exposes_error_reason_at_top_level(self):
        response = error_response("Grafik verisi üretilemedi.", {"error_reason": "Yeterli veri kalmadı."})

        self.assertFalse(response.data["success"])
        self.assertEqual(response.data["error_reason"], "Yeterli veri kalmadı.")
        self.assertEqual(response.data["errors"]["error_reason"], "Yeterli veri kalmadı.")
