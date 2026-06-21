from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from apps.datasets.models import AnalysisSession
from .models import ChartResult
from .serializers import ChartResultSerializer, GenerateChartSerializer
from .services.chart_recommender import generate_chart_suggestions
from .services.chart_data_builder import ChartDataPreparationError, build_chart_data
from apps.core.api import success_response, error_response

class ChartsViewSet(viewsets.ViewSet):
    permission_classes = [permissions.IsAuthenticated]

    def _get_session(self, request, pk):
        return AnalysisSession.objects.get(pk=pk, user=request.user)

    @action(detail=True, methods=['get'])
    def suggestions(self, request, pk=None):
        try:
            session = self._get_session(request, pk)
        except AnalysisSession.DoesNotExist:
            return error_response("Oturum bulunamadı.", status_code=status.HTTP_404_NOT_FOUND)

        suggestions = generate_chart_suggestions(session)
        return success_response(suggestions)

    @action(detail=True, methods=['post'], url_path='generate-chart')
    def generate_chart(self, request, pk=None):
        try:
            session = self._get_session(request, pk)
        except AnalysisSession.DoesNotExist:
            return error_response("Oturum bulunamadı.", status_code=status.HTTP_404_NOT_FOUND)

        serializer = GenerateChartSerializer(data=request.data)
        if serializer.is_valid():
            try:
                chart_data = build_chart_data(
                    session,
                    x_col=serializer.validated_data['x_column'],
                    y_col=serializer.validated_data['y_column'],
                    aggregation=serializer.validated_data.get('aggregation', 'sum'),
                    chart_type=serializer.validated_data['chart_type']
                )
            except ChartDataPreparationError as e:
                return error_response(
                    "Grafik verisi üretilemedi.",
                    {"error_reason": str(e)},
                    status.HTTP_400_BAD_REQUEST,
                )
            except Exception as e:
                return error_response(
                    "Grafik verisi üretilemedi.",
                    {"error_reason": str(e), "detail": str(e)},
                    status.HTTP_400_BAD_REQUEST,
                )
            
            chart_result = ChartResult.objects.create(
                analysis_session=session,
                chart_type=serializer.validated_data['chart_type'],
                title=serializer.validated_data['title'],
                x_column=serializer.validated_data['x_column'],
                y_column=serializer.validated_data['y_column'],
                aggregation=serializer.validated_data.get('aggregation', 'sum'),
                chart_data_json=chart_data
            )
            
            session.status = 'visualizing'
            session.current_step = 'chart_generated'
            session.save(update_fields=['status', 'current_step', 'updated_at'])
            return success_response(ChartResultSerializer(chart_result).data, "Grafik verisi üretildi.", status.HTTP_201_CREATED)
        return error_response("Grafik isteği geçersiz.", serializer.errors, status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['get'])
    def list_charts(self, request, pk=None):
        try:
            self._get_session(request, pk)
        except AnalysisSession.DoesNotExist:
            return error_response("Oturum bulunamadı.", status_code=status.HTTP_404_NOT_FOUND)
        charts = ChartResult.objects.filter(analysis_session_id=pk).order_by('-created_at')
        serializer = ChartResultSerializer(charts, many=True)
        return success_response(serializer.data)
