from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from apps.datasets.models import AnalysisSession
from .models import FinalReport
from .serializers import FinalReportSerializer
from .services.report_generator import generate_final_report
from apps.core.api import success_response, error_response

class ReportsViewSet(viewsets.ViewSet):
    permission_classes = [permissions.IsAuthenticated]

    def _get_session(self, request, pk):
        return AnalysisSession.objects.get(pk=pk, user=request.user)

    @action(detail=True, methods=['post'])
    def generate(self, request, pk=None):
        try:
            session = self._get_session(request, pk)
        except AnalysisSession.DoesNotExist:
            return error_response("Oturum bulunamadı.", status_code=status.HTTP_404_NOT_FOUND)

        report_data = generate_final_report(session)
        
        report, created = FinalReport.objects.update_or_create(
            analysis_session=session,
            defaults={
                "summary_text": report_data['summary'],
                "total_operations_applied": report_data['ops_count'],
                "report_file": report_data['export_path']
            }
        )
        
        session.status = 'completed'
        session.current_step = 'completed'
        session.save(update_fields=['status', 'current_step', 'updated_at'])
        
        return success_response(FinalReportSerializer(report).data, "Final rapor oluşturuldu.")

    @action(detail=True, methods=['get'])
    def get_report(self, request, pk=None):
        try:
            self._get_session(request, pk)
            report = FinalReport.objects.get(analysis_session_id=pk)
            return success_response(FinalReportSerializer(report).data)
        except FinalReport.DoesNotExist:
            return error_response("Rapor henüz oluşturulmadı.", status_code=status.HTTP_404_NOT_FOUND)
        except AnalysisSession.DoesNotExist:
            return error_response("Oturum bulunamadı.", status_code=status.HTTP_404_NOT_FOUND)
