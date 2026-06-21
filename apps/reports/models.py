from django.db import models
from apps.datasets.models import AnalysisSession

class FinalReport(models.Model):
    analysis_session = models.OneToOneField(AnalysisSession, on_delete=models.CASCADE, related_name='final_report')
    summary_text = models.TextField()
    total_operations_applied = models.PositiveIntegerField(default=0)
    data_quality_score = models.FloatField(default=0)
    report_file = models.FileField(upload_to='reports/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Report for {self.analysis_session.id}"
