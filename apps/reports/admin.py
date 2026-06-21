from django.contrib import admin
from .models import FinalReport

@admin.register(FinalReport)
class FinalReportAdmin(admin.ModelAdmin):
    list_display = ('analysis_session', 'total_operations_applied', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('analysis_session__dataset__file_name',)
