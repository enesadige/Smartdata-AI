from rest_framework import viewsets, status, parsers, permissions
from rest_framework.decorators import action
from .models import Dataset, AnalysisSession
from .serializers import DatasetSerializer, AnalysisSessionSerializer
from apps.core.api import success_response, error_response
from apps.profiling.services.file_reader import read_uploaded_file
from drf_spectacular.utils import extend_schema_view, extend_schema

@extend_schema_view(
    list=extend_schema(summary="Veri Setlerini Listele", description="Kullanıcının yüklediği veri setlerini listeler. Frontend: DashboardPage.jsx ve ReportsPage.jsx"),
    create=extend_schema(summary="Yeni Veri Seti Yükle", description="Sisteme yeni bir CSV/XLSX veri seti yükler. Frontend: WizardPage.jsx (Dosya Yükleme adımı)"),
    retrieve=extend_schema(summary="Veri Seti Detayı", description="Tek bir veri setinin detaylarını getirir."),
    destroy=extend_schema(summary="Veri Setini Sil", description="Kullanıcının veri setini siler (soft delete).")
)
class DatasetViewSet(viewsets.ModelViewSet):
    serializer_class = DatasetSerializer
    parser_classes = (parsers.MultiPartParser, parsers.FormParser)
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Dataset.objects.filter(user=self.request.user, is_deleted=False).order_by('-created_at')

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        file_obj = serializer.validated_data.get('original_file')
        if not file_obj:
            return error_response("Dosya zorunludur.", status_code=status.HTTP_400_BAD_REQUEST)

        file_name = file_obj.name
        file_type = file_name.rsplit('.', 1)[-1].lower() if '.' in file_name else ''
        if file_type not in {'csv', 'xlsx', 'xls'}:
            return error_response("Sadece CSV, XLSX ve XLS dosyaları desteklenir.", status_code=status.HTTP_400_BAD_REQUEST)
            
        MAX_UPLOAD_SIZE = 10 * 1024 * 1024  # 10 MB
        if file_obj.size > MAX_UPLOAD_SIZE:
            return error_response("Dosya boyutu 10 MB'ı aşamaz.", status_code=status.HTTP_400_BAD_REQUEST)

        try:
            df = read_uploaded_file(file_obj, file_type)
        except Exception as e:
            return error_response("Dosya okunamadı.", {"detail": str(e)}, status.HTTP_400_BAD_REQUEST)

        file_obj.seek(0)
        dataset = serializer.save(
            user=request.user,
            file_name=file_name,
            file_type=file_type,
            file_size=file_obj.size,
            row_count=len(df),
            column_count=len(df.columns),
        )

        session = AnalysisSession.objects.create(
            user=request.user,
            dataset=dataset,
            mode=request.data.get('mode', 'ai'),
            status='uploaded',
            current_step='uploaded',
        )

        return success_response(
            {
                "dataset": DatasetSerializer(dataset, context={"request": request}).data,
                "analysis_session": AnalysisSessionSerializer(session, context={"request": request}).data,
            },
            message="Dosya yüklendi ve analiz oturumu oluşturuldu.",
            status_code=status.HTTP_201_CREATED,
        )

    @action(detail=True, methods=['post'], url_path='start-analysis')
    def start_analysis(self, request, pk=None):
        dataset = self.get_object()
        mode = request.data.get('mode', 'ai')
        
        session = AnalysisSession.objects.create(
            user=request.user,
            dataset=dataset,
            mode=mode,
            status='uploaded',
            current_step='uploaded',
        )
        return success_response(
            AnalysisSessionSerializer(session, context={"request": request}).data,
            message="Analiz oturumu başlatıldı.",
            status_code=status.HTTP_201_CREATED,
        )

    def destroy(self, request, *args, **kwargs):
        import os
        dataset = self.get_object()

        # Disk üzerindeki dosyaları sil
        for field in [dataset.original_file, dataset.cleaned_file]:
            if field:
                try:
                    if os.path.isfile(field.path):
                        os.remove(field.path)
                except Exception:
                    pass

        # Soft-delete: listelerden gizle, DB kaydı kalsın (ilişkili raporlar bozulmasın)
        dataset.is_deleted = True
        dataset.original_file = None
        dataset.cleaned_file = None
        dataset.save(update_fields=['is_deleted', 'original_file', 'cleaned_file'])

        return success_response(message="Veri seti silindi.", status_code=status.HTTP_200_OK)
