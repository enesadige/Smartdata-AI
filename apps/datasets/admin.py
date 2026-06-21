from django.contrib import admin
from .models import Dataset, AnalysisSession

@admin.register(Dataset)
class DatasetAdmin(admin.ModelAdmin):
    list_display = ('file_name', 'user', 'data_category', 'storage_preference', 'is_deleted', 'created_at')
    list_filter = ('data_category', 'storage_preference', 'is_deleted', 'created_at')
    search_fields = ('file_name', 'user__username', 'user_description')

@admin.register(AnalysisSession)
class AnalysisSessionAdmin(admin.ModelAdmin):
    list_display = ('dataset', 'user', 'status', 'current_step', 'mode', 'created_at')
    list_filter = ('status', 'mode', 'created_at')
    search_fields = ('dataset__file_name', 'user__username')
