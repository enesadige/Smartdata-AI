from django.urls import path
from . import analysis_views as v

urlpatterns = [
    # Session status
    path("<int:session_id>/status/", v.session_status, name="analysis_status"),
    # Profiling
    path("<int:session_id>/profile/", v.profile, name="analysis_profile"),
    path("<int:session_id>/preview/", v.preview, name="analysis_preview"),
    path("<int:session_id>/confirm-columns/", v.confirm_columns, name="analysis_confirm_columns"),
    # Cleaning
    path("<int:session_id>/cleaning-suggestions/", v.cleaning_suggestions, name="analysis_cleaning_suggestions"),
    path("<int:session_id>/cleaning-comment/", v.cleaning_comment, name="analysis_cleaning_comment"),
    path("<int:session_id>/auto-clean/", v.auto_clean, name="analysis_auto_clean"),
    path("<int:session_id>/manual-clean/", v.manual_clean, name="analysis_manual_clean"),
    path("<int:session_id>/apply-cleaning-operation/", v.apply_cleaning_operation_view, name="analysis_apply_cleaning"),
    path("<int:session_id>/operations/", v.list_operations, name="analysis_operations"),
    # Transformations
    path("<int:session_id>/transformation-suggestions/", v.transformation_suggestions, name="analysis_transformation_suggestions"),
    path("<int:session_id>/apply-transformation/", v.apply_transformation, name="analysis_apply_transformation"),
    path("<int:session_id>/transformations/", v.list_transformations, name="analysis_transformations"),
    # Charts
    path("<int:session_id>/chart-suggestions/", v.chart_suggestions, name="analysis_chart_suggestions"),
    path("<int:session_id>/generate-chart/", v.generate_chart, name="analysis_generate_chart"),
    path("<int:session_id>/single-chart-comment/", v.single_chart_comment, name="analysis_single_chart_comment"),
    path("<int:session_id>/charts/", v.list_charts, name="analysis_charts"),
    # AI
    path("<int:session_id>/profile-comment/", v.profile_comment, name="analysis_profile_comment"),
    path("<int:session_id>/chart-comment/", v.chart_comment, name="analysis_chart_comment"),
    # Report
    path("<int:session_id>/generate-report/", v.generate_report, name="analysis_generate_report"),
    path("<int:session_id>/report/", v.get_report, name="analysis_get_report"),
    # Downloads
    path("<int:session_id>/download-cleaned-file/", v.download_cleaned_file, name="analysis_download_cleaned"),
]
