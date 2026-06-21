from django.db import models
from apps.datasets.models import AnalysisSession

class CleaningOperation(models.Model):
    OPERATION_TYPE_CHOICES = [
        ('fill_missing_mean', 'Eksik değerleri ortalama ile doldur'),
        ('fill_missing_median', 'Eksik değerleri medyan ile doldur'),
        ('fill_missing_mode', 'Eksik değerleri mod ile doldur'),
        ('fill_missing_zero', 'Eksik değerleri sıfır ile doldur'),
        ('fill_missing_custom', 'Eksik değerleri özel değerle doldur'),
        ('fill_missing_unknown', 'Eksik değerleri Bilinmiyor ile doldur'),
        ('drop_missing_rows', 'Eksik değerli satırları sil'),
        ('drop_empty_rows', 'Tamamen boş satırları sil'),
        ('drop_empty_columns', 'Tamamen boş kolonları sil'),
        ('drop_duplicate_rows', 'Tekrarlı satırları sil'),
        ('exclude_column', 'Kolonu analiz dışı bırak'),
        ('drop_column', 'Kolonu kaldır'),
    ]
    analysis_session = models.ForeignKey(AnalysisSession, on_delete=models.CASCADE, related_name='cleaning_operations')
    operation_type = models.CharField(max_length=50, choices=OPERATION_TYPE_CHOICES)
    column_name = models.CharField(max_length=255, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    parameters = models.JSONField(default=dict, blank=True)
    before_summary = models.JSONField(default=dict, blank=True)
    after_summary = models.JSONField(default=dict, blank=True)
    applied_by = models.CharField(max_length=50, default='user') # 'user' or 'ai'
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.operation_type} on {self.column_name or 'dataset'}"
