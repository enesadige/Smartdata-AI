from django.contrib import admin
from .models import TransformationOperation

@admin.register(TransformationOperation)
class TransformationOperationAdmin(admin.ModelAdmin):
    list_display = ('operation_type', 'column_name', 'analysis_session', 'created_at')
    list_filter = ('operation_type', 'created_at')
    search_fields = ('column_name', 'analysis_session__dataset__file_name')
