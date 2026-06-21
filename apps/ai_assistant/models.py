from django.db import models
from apps.datasets.models import AnalysisSession

class AISuggestion(models.Model):
    STEP_CHOICES = [
        ('profile', 'Veri profili'),
        ('cleaning', 'Veri temizleme'),
        ('simplification', 'Veri sadeleştirme'),
        ('transformation', 'Veri dönüşümü'),
        ('chart', 'Grafik yorumu'),
        ('report', 'Final rapor'),
    ]
    ACTION_CHOICES = [
        ('pending', 'Bekliyor'),
        ('accepted', 'Kabul edildi'),
        ('rejected', 'Reddedildi'),
        ('skipped', 'Atlandı'),
    ]
    analysis_session = models.ForeignKey(AnalysisSession, on_delete=models.CASCADE, related_name='ai_suggestions')
    step_name = models.CharField(max_length=50, choices=STEP_CHOICES)
    suggestion_text = models.TextField()
    technical_reason = models.TextField(blank=True, null=True)
    risk_level = models.CharField(max_length=20, default='low')
    related_column = models.CharField(max_length=255, blank=True, null=True)
    recommended_operation = models.JSONField(default=dict, blank=True)
    user_action = models.CharField(max_length=20, choices=ACTION_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.step_name} suggestion for {self.analysis_session.id}"
