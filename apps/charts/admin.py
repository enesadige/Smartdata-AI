from django.contrib import admin
from .models import ChartResult

@admin.register(ChartResult)
class ChartResultAdmin(admin.ModelAdmin):
    list_display = ('title', 'chart_type', 'x_column', 'y_column', 'analysis_session', 'created_at')
    list_filter = ('chart_type', 'created_at')
    search_fields = ('title', 'x_column', 'y_column', 'analysis_session__dataset__file_name')
