import pandas as pd
from django.test import SimpleTestCase

from apps.profiling.services.column_detector import detect_column_type


class ColumnDetectorTests(SimpleTestCase):
    def test_identifier_name_patterns_are_detected_as_id_even_when_numeric(self):
        for column_name in ["satis_id", "urun_kodu", "fatura_no", "musteri_id", "uuid"]:
            detected_type, confidence = detect_column_type(
                pd.Series([1001, 1002, 1003, 1004]),
                column_name,
            )

            self.assertEqual(detected_type, "id")
            self.assertGreaterEqual(confidence, 0.85)
