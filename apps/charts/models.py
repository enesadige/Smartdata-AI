from django.db import models
from apps.datasets.models import AnalysisSession

class ChartResult(models.Model):
    CHART_TYPE_CHOICES = [
        ('bar', 'Bar Chart'),
        ('line', 'Line Chart'),
        ('pie', 'Pie Chart'),
        ('donut', 'Donut Chart'),
        ('histogram', 'Histogram'),
        ('boxplot', 'Boxplot'),
        ('scatter', 'Scatter Plot'),
        ('heatmap', 'Heatmap'),
        ('kpi', 'KPI Card'),
    ]
    analysis_session = models.ForeignKey(AnalysisSession, on_delete=models.CASCADE, related_name='charts')
    chart_type = models.CharField(max_length=30, choices=CHART_TYPE_CHOICES)
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    x_column = models.CharField(max_length=255, blank=True, null=True)
    y_column = models.CharField(max_length=255, blank=True, null=True)
    group_by = models.CharField(max_length=255, blank=True, null=True)
    aggregation = models.CharField(max_length=50, blank=True, null=True) # sum, mean, count
    chart_data_json = models.JSONField(default=dict, blank=True)
    quality_score = models.FloatField(default=0)
    ai_comment = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} ({self.chart_type})"
