from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from apps.datasets.models import AnalysisSession
from .models import CleaningOperation
from .serializers import CleaningOperationSerializer, ApplyCleaningSerializer
from .services.missing_value_service import generate_dataset_quality_suggestions
from .services.cleaning_engine import apply_cleaning_operation
from apps.core.api import success_response, error_response

class CleaningViewSet(viewsets.ViewSet):
    permission_classes = [permissions.IsAuthenticated]

    def _get_session(self, request, pk):
        return AnalysisSession.objects.get(pk=pk, user=request.user)

    @action(detail=True, methods=['get'])
    def suggestions(self, request, pk=None):
        try:
            session = self._get_session(request, pk)
        except AnalysisSession.DoesNotExist:
            return error_response("Oturum bulunamadı.", status_code=status.HTTP_404_NOT_FOUND)

        return success_response(generate_dataset_quality_suggestions(session))

    @action(detail=True, methods=['post'], url_path='apply-operation')
    def apply_op(self, request, pk=None):
        try:
            session = self._get_session(request, pk)
        except AnalysisSession.DoesNotExist:
            return error_response("Oturum bulunamadı.", status_code=status.HTTP_404_NOT_FOUND)

        serializer = ApplyCleaningSerializer(data=request.data)
        if serializer.is_valid():
            try:
                after_summary = apply_cleaning_operation(
                    session,
                    operation_type=serializer.validated_data['operation_type'],
                    column_name=serializer.validated_data.get('column_name'),
                    params=serializer.validated_data.get('params')
                )
                return success_response({"summary": after_summary}, "İşlem başarıyla uygulandı.")
            except Exception as e:
                return error_response("Temizlik işlemi uygulanamadı.", {"detail": str(e)}, status.HTTP_400_BAD_REQUEST)
        return error_response("Temizlik işlemi verisi geçersiz.", serializer.errors, status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['get'])
    def operations(self, request, pk=None):
        try:
            self._get_session(request, pk)
        except AnalysisSession.DoesNotExist:
            return error_response("Oturum bulunamadı.", status_code=status.HTTP_404_NOT_FOUND)
        ops = CleaningOperation.objects.filter(analysis_session_id=pk).order_by('-created_at')
        serializer = CleaningOperationSerializer(ops, many=True)
        return success_response(serializer.data)
