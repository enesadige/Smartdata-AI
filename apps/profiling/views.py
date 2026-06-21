from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from apps.datasets.models import AnalysisSession
from .models import ColumnProfile
from .serializers import ColumnProfileSerializer, BulkColumnConfirmSerializer
from .services.data_profiler import profile_dataset
from .services.file_reader import read_dataset_file
from apps.core.api import success_response, error_response

class ProfilingViewSet(viewsets.ViewSet):
    permission_classes = [permissions.IsAuthenticated]

    def _get_session(self, request, pk):
        return AnalysisSession.objects.get(pk=pk, user=request.user)

    @action(detail=True, methods=['get'])
    def profile(self, request, pk=None):
        try:
            session = self._get_session(request, pk)
        except AnalysisSession.DoesNotExist:
            return error_response("Oturum bulunamadı.", status_code=status.HTTP_404_NOT_FOUND)

        # Eğer profil daha önce çıkarılmadıysa veya zorunluysa çıkar
        profiles = ColumnProfile.objects.filter(analysis_session=session)
        if not profiles.exists() or request.query_params.get('refresh'):
            profiles = profile_dataset(session)
        
        serializer = ColumnProfileSerializer(profiles, many=True)
        return success_response(serializer.data)

    @action(detail=True, methods=['get'])
    def preview(self, request, pk=None):
        try:
            session = self._get_session(request, pk)
        except AnalysisSession.DoesNotExist:
            return error_response("Oturum bulunamadı.", status_code=status.HTTP_404_NOT_FOUND)

        df = read_dataset_file(session.dataset)
        preview_data = df.head(20).to_dict(orient='records')
        return success_response({
            "columns": df.columns.tolist(),
            "data": preview_data,
            "total_rows": len(df)
        })

    @action(detail=True, methods=['post'], url_path='confirm-columns')
    def confirm_columns(self, request, pk=None):
        try:
            session = self._get_session(request, pk)
        except AnalysisSession.DoesNotExist:
            return error_response("Oturum bulunamadı.", status_code=status.HTTP_404_NOT_FOUND)

        serializer = BulkColumnConfirmSerializer(data=request.data)
        if serializer.is_valid():
            for col_data in serializer.validated_data['columns']:
                ColumnProfile.objects.filter(
                    analysis_session=session,
                    column_name=col_data['column_name']
                ).update(
                    user_confirmed_type=col_data['user_confirmed_type'],
                    is_important=col_data['is_important'],
                    exclude_from_analysis=col_data['exclude_from_analysis']
                )
            
            session.status = 'cleaning'
            session.current_step = 'columns_confirmed'
            session.save()
            return success_response(message="Kolonlar doğrulandı.")
        return error_response("Kolon doğrulama verisi geçersiz.", serializer.errors, status.HTTP_400_BAD_REQUEST)
