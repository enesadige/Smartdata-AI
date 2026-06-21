from django.contrib import admin
from .models import ColumnProfile

@admin.register(ColumnProfile)
class ColumnProfileAdmin(admin.ModelAdmin):
    list_display = ('column_name', 'analysis_session', 'detected_type', 'user_confirmed_type', 'is_important', 'exclude_from_analysis')
    list_filter = ('detected_type', 'user_confirmed_type', 'is_important', 'exclude_from_analysis')
    search_fields = ('column_name', 'analysis_session__dataset__file_name')
