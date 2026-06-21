from django.db import models
from apps.datasets.models import AnalysisSession

class TransformationOperation(models.Model):
    OPERATION_TYPE_CHOICES = [
        ('parse_datetime', 'Tarih formatı düzelt'),
        ('extract_date_parts', 'Tarihi yıl/ay/gün olarak ayır'),
        ('parse_money', 'Para formatını düzelt'),
        ('strip_text', 'Metin boşluklarını temizle'),
        ('normalize_case', 'Büyük/küçük harf düzenle'),
        ('standardize_categories', 'Kategorileri standartlaştır'),
        ('rename_column', 'Kolon adını değiştir'),
        ('convert_numeric', 'Sayısala dönüştür'),
    ]
    analysis_session = models.ForeignKey(AnalysisSession, on_delete=models.CASCADE, related_name='transformation_operations')
    operation_type = models.CharField(max_length=50, choices=OPERATION_TYPE_CHOICES)
    column_name = models.CharField(max_length=255, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    parameters = models.JSONField(default=dict, blank=True)
    before_summary = models.JSONField(default=dict, blank=True)
    after_summary = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.operation_type} on {self.column_name}"
