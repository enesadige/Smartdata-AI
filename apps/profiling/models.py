from django.db import models
from apps.datasets.models import Dataset, AnalysisSession

class ColumnProfile(models.Model):
    COLUMN_TYPE_CHOICES = [
        ('numeric', 'Sayısal'),
        ('categorical', 'Kategorik'),
        ('datetime', 'Tarih'),
        ('id', 'ID / Kod'),
        ('text', 'Metin'),
        ('money', 'Para / Tutar'),
        ('boolean', 'Boolean'),
        ('unknown', 'Bilinmiyor'),
    ]
    dataset = models.ForeignKey(Dataset, on_delete=models.CASCADE, related_name='column_profiles')
    analysis_session = models.ForeignKey(AnalysisSession, on_delete=models.CASCADE, related_name='column_profiles')
    column_name = models.CharField(max_length=255)
    detected_type = models.CharField(max_length=30, choices=COLUMN_TYPE_CHOICES, default='unknown')
    user_confirmed_type = models.CharField(max_length=30, choices=COLUMN_TYPE_CHOICES, blank=True, null=True)
    missing_count = models.PositiveIntegerField(default=0)
    missing_ratio = models.FloatField(default=0)
    unique_count = models.PositiveIntegerField(default=0)
    unique_ratio = models.FloatField(default=0)
    sample_values = models.JSONField(default=list, blank=True)
    top_values = models.JSONField(default=list, blank=True)
    min_value = models.CharField(max_length=255, blank=True, null=True)
    max_value = models.CharField(max_length=255, blank=True, null=True)
    mean_value = models.FloatField(blank=True, null=True)
    median_value = models.FloatField(blank=True, null=True)
    mode_value = models.CharField(max_length=255, blank=True, null=True)
    confidence_score = models.FloatField(default=0)
    is_important = models.BooleanField(default=False)
    exclude_from_analysis = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.column_name} ({self.detected_type})"
