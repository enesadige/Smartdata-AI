from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.http import FileResponse
from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated

from apps.ai_assistant.models import AISuggestion
from apps.ai_assistant.serializers import AISuggestionSerializer
from apps.ai_assistant.services.ai_provider import get_ai_provider
from apps.ai_assistant.services.prompt_builder import (
    build_profile_prompt,
    build_cleaning_comment_prompt,
    build_chart_comment_prompt,
)
from apps.charts.models import ChartResult
from apps.charts.serializers import ChartResultSerializer, GenerateChartSerializer
from apps.charts.services.chart_data_builder import ChartDataPreparationError, build_chart_data
from apps.charts.services.chart_recommender import generate_chart_suggestions
from apps.cleaning.models import CleaningOperation
from apps.cleaning.serializers import CleaningOperationSerializer, ApplyCleaningSerializer
from apps.cleaning.services.cleaning_engine import apply_cleaning_operation
from apps.cleaning.services.missing_value_service import generate_dataset_quality_suggestions
from apps.core.api import error_response, success_response
from apps.core.services.dataframe_store import read_current_dataframe
from apps.datasets.models import AnalysisSession
from apps.datasets.serializers import AnalysisSessionSerializer
from apps.profiling.models import ColumnProfile
from apps.profiling.serializers import ColumnProfileSerializer, BulkColumnConfirmSerializer
from apps.profiling.services.data_profiler import profile_dataset
from apps.transformations.models import TransformationOperation
from apps.transformations.serializers import TransformationOperationSerializer, ApplyTransformationSerializer
from apps.transformations.services.transformation_engine import apply_transformation_operation
from apps.reports.models import FinalReport
from apps.reports.serializers import FinalReportSerializer
from apps.reports.services.report_generator import generate_final_report
from drf_spectacular.utils import extend_schema


# ─── Helpers ───────────────────────────────────────────────────

def _get_session(request, session_id):
    return AnalysisSession.objects.get(id=session_id, user=request.user)


def _session_or_404(request, session_id):
    try:
        return _get_session(request, session_id)
    except AnalysisSession.DoesNotExist:
        return None


# ─── Session Status ───────────────────────────────────────────

@extend_schema(summary="Oturum Durumunu Getir", description="Bu uç nokta 'Oturum Durumunu Getir' işlemlerini gerçekleştirir. Frontend tarafında WizardPage içindeki analiz adımlarında kullanılır.")
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def session_status(request, session_id):
    session = _session_or_404(request, session_id)
    if not session:
        return error_response("Oturum bulunamadı.", status_code=status.HTTP_404_NOT_FOUND)
    return success_response(AnalysisSessionSerializer(session, context={"request": request}).data)


# ─── Profiling ────────────────────────────────────────────────

@extend_schema(summary="Veri Profilini Getir", description="Bu uç nokta 'Veri Profilini Getir' işlemlerini gerçekleştirir. Frontend tarafında WizardPage içindeki analiz adımlarında kullanılır.")
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def profile(request, session_id):
    session = _session_or_404(request, session_id)
    if not session:
        return error_response("Oturum bulunamadı.", status_code=status.HTTP_404_NOT_FOUND)

    profiles = ColumnProfile.objects.filter(analysis_session=session)
    if not profiles.exists() or request.query_params.get("refresh"):
        profiles = profile_dataset(session)
    return success_response(ColumnProfileSerializer(profiles, many=True).data)


@extend_schema(summary="Veri Önizlemesini Getir", description="Bu uç nokta 'Veri Önizlemesini Getir' işlemlerini gerçekleştirir. Frontend tarafında WizardPage içindeki analiz adımlarında kullanılır.")
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def preview(request, session_id):
    session = _session_or_404(request, session_id)
    if not session:
        return error_response("Oturum bulunamadı.", status_code=status.HTTP_404_NOT_FOUND)

    df = read_current_dataframe(session.dataset)
    return success_response({
        "columns": df.columns.tolist(),
        "data": df.head(20).where(df.notnull(), None).to_dict(orient="records"),
        "total_rows": len(df),
    })


@extend_schema(summary="Kolonları Doğrula", description="Bu uç nokta 'Kolonları Doğrula' işlemlerini gerçekleştirir. Frontend tarafında WizardPage içindeki analiz adımlarında kullanılır.")
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def confirm_columns(request, session_id):
    session = _session_or_404(request, session_id)
    if not session:
        return error_response("Oturum bulunamadı.", status_code=status.HTTP_404_NOT_FOUND)

    serializer = BulkColumnConfirmSerializer(data=request.data)
    if not serializer.is_valid():
        return error_response("Kolon doğrulama verisi geçersiz.", serializer.errors, status.HTTP_400_BAD_REQUEST)

    for col_data in serializer.validated_data["columns"]:
        ColumnProfile.objects.filter(
            analysis_session=session,
            column_name=col_data["column_name"],
        ).update(
            user_confirmed_type=col_data["user_confirmed_type"],
            is_important=col_data["is_important"],
            exclude_from_analysis=col_data["exclude_from_analysis"],
        )

    session.status = "cleaning"
    session.current_step = "columns_confirmed"
    session.save(update_fields=["status", "current_step", "updated_at"])
    return success_response(message="Kolonlar doğrulandı.")


# ─── Cleaning ────────────────────────────────────────────────

@extend_schema(summary="Temizlik Önerilerini Getir", description="Bu uç nokta 'Temizlik Önerilerini Getir' işlemlerini gerçekleştirir. Frontend tarafında WizardPage içindeki analiz adımlarında kullanılır.")
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def cleaning_suggestions(request, session_id):
    session = _session_or_404(request, session_id)
    if not session:
        return error_response("Oturum bulunamadı.", status_code=status.HTTP_404_NOT_FOUND)
    try:
        suggestions = generate_dataset_quality_suggestions(session)
        return success_response(suggestions)
    except Exception as e:
        return error_response("Temizlik önerileri alınırken hata oluştu.", {"detail": str(e)}, status.HTTP_500_INTERNAL_SERVER_ERROR)


@extend_schema(summary="AI Temizlik Yorumunu Getir", description="Bu uç nokta 'AI Temizlik Yorumunu Getir' işlemlerini gerçekleştirir. Frontend tarafında WizardPage içindeki analiz adımlarında kullanılır.")
@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def cleaning_comment(request, session_id):
    """Temizlik adımında AI asistanın yorum yapması için endpoint."""
    session = _session_or_404(request, session_id)
    if not session:
        return error_response("Oturum bulunamadı.", status_code=status.HTTP_404_NOT_FOUND)

    # 1. Önce cache kontrolü
    existing_suggestion = AISuggestion.objects.filter(
        analysis_session=session,
        step_name="cleaning"
    ).first()

    if existing_suggestion:
        return success_response(
            data={
                "comment": existing_suggestion.suggestion_text,
                "cached": True
            },
            message="AI yorumu cache üzerinden getirildi."
        )

    # Eğer istek GET ise ve cache yoksa
    if request.method == "GET":
        return success_response(
            data={
                "comment": None,
                "cached": False
            },
            message="Henüz AI yorumu oluşturulmamış."
        )

    # 2. İstek POST ise ve Cache yoksa AI'ya git
    try:
        quality_data = generate_dataset_quality_suggestions(session)
        prompt = build_cleaning_comment_prompt(session.dataset, quality_data)
        ai_text = get_ai_provider().generate_text(prompt)

        # Hata kontrolü
        failure_phrases = ["limit", "servis", "anahtar", "alınamadı", "şu anda"]
        is_failure = any(phrase.lower() in ai_text.lower() for phrase in failure_phrases)

        if not is_failure:
            AISuggestion.objects.create(
                analysis_session=session,
                step_name="cleaning",
                suggestion_text=ai_text,
                technical_reason="Temizlik önerileri üzerinden AI yorumu üretildi.",
                risk_level="low"
            )

        return success_response(
            data={
                "comment": ai_text,
                "cached": False
            },
            message="AI yorumu oluşturuldu."
        )
    except Exception as e:
        return error_response("AI yorumu alınamadı.", {"detail": str(e)}, status.HTTP_500_INTERNAL_SERVER_ERROR)


@extend_schema(summary="Otomatik Temizleme İşlemini Başlat", description="Bu uç nokta 'Otomatik Temizleme İşlemini Başlat' işlemlerini gerçekleştirir. Frontend tarafında WizardPage içindeki analiz adımlarında kullanılır.")
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def auto_clean(request, session_id):
    session = _session_or_404(request, session_id)
    if not session:
        return error_response("Oturum bulunamadı.", status_code=status.HTTP_404_NOT_FOUND)
        
    try:
        applied_ops_count = 0
        applied_operations = []
        skipped_operations = []

        # 0. Güvenli Ön Temizlik İşlemleri (Format Düzeltmeleri)
        safe_pre_clean_operations = [
            {
                "type": "trim_text_columns",
                "label": "Metin boşluklarını temizle",
                "reason": "Metin alanlarının başındaki ve sonundaki gereksiz boşluklar temizlendi."
            },
            {
                "type": "normalize_money_columns",
                "label": "Para ve sayı formatlarını standartlaştır",
                "reason": "Para, tutar, maliyet ve benzeri alanlar analiz için standart sayısal formata getirildi."
            },
            {
                "type": "calculate_derived_fields",
                "label": "Hesaplanabilir eksik değerleri tamamla",
                "reason": "Bazı eksik değerler, diğer kolonlardaki bilgiler kullanılarak formülle tamamlandı."
            },
            {
                "type": "normalize_date_columns",
                "label": "Tarih formatlarını standartlaştır",
                "reason": "Tarih alanları mümkün olduğunca standart tarih formatına getirildi."
            },
            {
                "type": "drop_empty_rows",
                "label": "Tamamen boş satırları kaldır",
                "reason": "Hiç bilgi içermeyen tamamen boş satırlar kaldırıldı."
            },
        ]

        for op in safe_pre_clean_operations:
            result_summary = apply_cleaning_operation(
                session,
                op["type"],
                None,
                {}
            )

            changed_count = (
                result_summary.get("changed_column_count", 0)
                or result_summary.get("dropped_rows", 0)
                or result_summary.get("filled_cell_count", 0)
            )

            # Eğer değişen kayıt varsa veya bu işlem başarılı olduysa (bazen changed_count 0 olsa da raporlanmalı)
            # Fakat hiç değişmeyen normalize_date_columns falan kalabalık yapmasın diye changed_count > 0 şartını tutuyoruz.
            # Ancak hesaplanabilir alanlarda sorun olmasın diye changed_count None gelirse diye güvenli kontrol edelim
            if changed_count is not None and changed_count > 0:
                applied_ops_count += 1
                applied_operations.append({
                    "column_name": None,
                    "operation_type": op["type"],
                    "label": op["label"],
                    "risk_level": "safe",
                    "reason": op["reason"],
                    "summary": result_summary,
                })

        # Güvenli temizliklerden sonra asıl önerileri oluştur
        suggestions = generate_dataset_quality_suggestions(session)
        processed_columns = set()

        # 1. Tamamen / Çok Boş Kolonlar (ÖNCE YAPILMALI)
        for empty_col in suggestions.get("empty_columns", []):
            operation_type = empty_col["suggestion"]
            column_name = empty_col["column_name"]

            apply_cleaning_operation(
                session,
                operation_type,
                column_name,
                {}
            )
            applied_ops_count += 1
            applied_operations.append({
                "column_name": column_name,
                "operation_type": operation_type,
                "label": "Çok boş kolonu kaldır / analiz dışı bırak",
                "risk_level": "safe",
                "reason": f"Kolonun %{round(empty_col.get('missing_ratio', 0) * 100, 1)} kadarı boş."
            })
            processed_columns.add(column_name)

        # 2. Eksik Veriler (Boş kolonlar işlendikten sonra)
        for missing_col in suggestions.get("missing_values", []):
            column_name = missing_col["column_name"]
            
            if column_name in processed_columns:
                continue

            recommended_op = next(
                (op for op in missing_col["options"] if op.get("is_recommended")),
                None
            )

            if recommended_op:
                apply_cleaning_operation(
                    session,
                    recommended_op["type"],
                    column_name,
                    {}
                )
                applied_ops_count += 1

                applied_operations.append({
                    "column_name": column_name,
                    "operation_type": recommended_op["type"],
                    "label": recommended_op.get("label"),
                    "risk_level": recommended_op.get("risk_level"),
                    "reason": recommended_op.get("reason"),
                })
            else:
                # Hiç otomatik güvenli öneri yoksa kullanıcıya gösterilecek skip özeti üret
                options = missing_col.get("options", [])
                highest_risk = "medium"
                reason = "Bu kolon için güvenli otomatik temizlik önerisi bulunamadı."

                if options:
                    # Öncelik high > medium > safe gibi değil; burada ilk opsiyonun reason'ını göstermek yeterli
                    highest_risk = options[0].get("risk_level", "medium")
                    reason = options[0].get("reason") or reason

                skipped_operations.append({
                    "column_name": column_name,
                    "problem": "missing_values",
                    "missing_count": missing_col.get("missing_count"),
                    "missing_ratio": missing_col.get("missing_ratio"),
                    "detected_type": missing_col.get("detected_type"),
                    "risk_level": highest_risk,
                    "reason": reason,
                    "message": "Bu kolon otomatik temizlenmedi; kullanıcı kontrolü önerilir."
                })

        # 3. Tekrar Eden Satırlar
        dup_info = suggestions.get("duplicates", {})
        if dup_info.get("suggestion"):
            apply_cleaning_operation(
                session,
                dup_info["suggestion"],
                None,
                {}
            )
            applied_ops_count += 1
            applied_operations.append({
                "column_name": None,
                "operation_type": dup_info["suggestion"],
                "label": "Tekrar eden satırları kaldır",
                "risk_level": "safe",
                "reason": f"{dup_info.get('count', 0)} tekrar eden satır bulundu."
            })

        response_payload = {
            "applied_count": applied_ops_count,
            "skipped_count": len(skipped_operations),
            "applied_operations": applied_operations,
            "skipped_operations": skipped_operations,
            "data_category": session.dataset.data_category,
        }

        return success_response(
            response_payload,
            f"{applied_ops_count} güvenli temizlik işlemi uygulandı. {len(skipped_operations)} işlem kullanıcı kontrolüne bırakıldı."
        )

    except Exception as e:
        return error_response(
            "Otomatik temizlik sırasında hata oluştu.",
            {"detail": str(e)},
            status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@extend_schema(summary="Manuel Temizleme İşlemi Yap", description="Bu uç nokta 'Manuel Temizleme İşlemi Yap' işlemlerini gerçekleştirir. Frontend tarafında WizardPage içindeki analiz adımlarında kullanılır.")
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def manual_clean(request, session_id):
    session = _session_or_404(request, session_id)

    if not session:
        return error_response(
            "Oturum bulunamadı.",
            status_code=status.HTTP_404_NOT_FOUND
        )

    operations = request.data.get("operations", [])

    if not isinstance(operations, list):
        return error_response(
            "Geçersiz işlem listesi.",
            {"detail": "operations alanı liste olmalıdır."},
            status.HTTP_400_BAD_REQUEST
        )

    allowed_operations = {
        "fill_missing_unknown",
        "fill_missing_custom",
        "drop_missing_rows",
        "exclude_column",
        "leave_empty",
    }

    applied_operations = []
    skipped_operations = []

    try:
        for item in operations:
            column_name = item.get("column_name")
            operation_type = item.get("operation_type")
            value = item.get("value")

            if not column_name:
                skipped_operations.append({
                    "column_name": column_name,
                    "operation_type": operation_type,
                    "reason": "Kolon adı eksik olduğu için işlem uygulanmadı."
                })
                continue

            if operation_type not in allowed_operations:
                skipped_operations.append({
                    "column_name": column_name,
                    "operation_type": operation_type,
                    "reason": "Bu işlem manuel temizlik için izinli değil."
                })
                continue

            # Boş bırak seçeneği bilinçli no-op: veri değiştirmez, sadece kullanıcı tercihi olarak döner.
            if operation_type == "leave_empty":
                skipped_operations.append({
                    "column_name": column_name,
                    "operation_type": operation_type,
                    "reason": "Kullanıcı bu alanı boş bırakmayı seçti. Veri değiştirilmedi."
                })
                continue

            params = {}

            if operation_type == "fill_missing_custom":
                if value is None or str(value).strip() == "":
                    skipped_operations.append({
                        "column_name": column_name,
                        "operation_type": operation_type,
                        "reason": "Özel değer girilmediği için işlem uygulanmadı."
                    })
                    continue

                params["value"] = value

            result_summary = apply_cleaning_operation(
                session,
                operation_type,
                column_name,
                params
            )

            applied_operations.append({
                "column_name": column_name,
                "operation_type": operation_type,
                "value": value,
                "summary": result_summary,
            })

        response_payload = {
            "applied_count": len(applied_operations),
            "skipped_count": len(skipped_operations),
            "applied_operations": applied_operations,
            "skipped_operations": skipped_operations,
        }

        return success_response(
            response_payload,
            f"{len(applied_operations)} manuel temizlik işlemi uygulandı. {len(skipped_operations)} işlem atlandı veya boş bırakıldı."
        )

    except Exception as e:
        return error_response(
            "Manuel temizlik sırasında hata oluştu.",
            {"detail": str(e)},
            status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@extend_schema(summary="Tekil Temizlik İşlemi Uygula", description="Bu uç nokta 'Tekil Temizlik İşlemi Uygula' işlemlerini gerçekleştirir. Frontend tarafında WizardPage içindeki analiz adımlarında kullanılır.")
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def apply_cleaning_operation_view(request, session_id):
    session = _session_or_404(request, session_id)
    if not session:
        return error_response("Oturum bulunamadı.", status_code=status.HTTP_404_NOT_FOUND)

    serializer = ApplyCleaningSerializer(data=request.data)
    if not serializer.is_valid():
        return error_response("Temizlik işlemi verisi geçersiz.", serializer.errors, status.HTTP_400_BAD_REQUEST)

    try:
        summary = apply_cleaning_operation(
            session,
            serializer.validated_data["operation_type"],
            serializer.validated_data.get("column_name"),
            serializer.validated_data.get("params"),
        )
    except Exception as e:
        return error_response("Temizlik işlemi uygulanamadı.", {"detail": str(e)}, status.HTTP_400_BAD_REQUEST)
    return success_response({"summary": summary}, "Temizlik işlemi uygulandı.")


@extend_schema(summary="Yapılan Temizlik İşlemlerini Listele", description="Bu uç nokta 'Yapılan Temizlik İşlemlerini Listele' işlemlerini gerçekleştirir. Frontend tarafında WizardPage içindeki analiz adımlarında kullanılır.")
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def list_operations(request, session_id):
    session = _session_or_404(request, session_id)
    if not session:
        return error_response("Oturum bulunamadı.", status_code=status.HTTP_404_NOT_FOUND)
    ops = CleaningOperation.objects.filter(analysis_session=session).order_by('-created_at')
    return success_response(CleaningOperationSerializer(ops, many=True).data)


# ─── Transformations ─────────────────────────────────────────

@extend_schema(summary="Veri Dönüşüm Önerilerini Getir", description="Bu uç nokta 'Veri Dönüşüm Önerilerini Getir' işlemlerini gerçekleştirir. Frontend tarafında WizardPage içindeki analiz adımlarında kullanılır.")
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def transformation_suggestions(request, session_id):
    session = _session_or_404(request, session_id)
    if not session:
        return error_response("Oturum bulunamadı.", status_code=status.HTTP_404_NOT_FOUND)

    # Önceden uygulanmış dönüşümleri al
    applied_ops = TransformationOperation.objects.filter(analysis_session=session).values_list('column_name', 'operation_type')
    applied_set = set(applied_ops)

    suggestions = []
    for p in ColumnProfile.objects.filter(analysis_session=session, exclude_from_analysis=False):
        col_type = p.user_confirmed_type or p.detected_type
        
        # Helper: Öneriyi her zaman göster, uygulandıysa frontend butonu pasif çizer.
        def add_suggestion(op_type, label, reason):
            suggestions.append({
                "column_name": p.column_name,
                "operation_type": op_type,
                "label": label,
                "reason": reason,
                "applied": (p.column_name, op_type) in applied_set
            })

        if col_type == "datetime":
            add_suggestion("parse_datetime", "Tarih formatı düzelt", "Bu kolon tarih gibi görünüyor, standart formata çevrilebilir.")
            add_suggestion("extract_date_parts", "Yıl/Ay/Gün olarak ayır", "Tarih kolonunu ayrı parçalara bölerek zamana göre analiz kolaylaşır.")
        elif col_type == "money":
            add_suggestion("parse_money", "Para formatını düzelt", "Para sembollerini ve virgül/nokta karışıklığını temizler.")
        elif col_type in {"text", "categorical"}:
            add_suggestion("strip_text", "Boşlukları temizle", "Baştaki ve sondaki gereksiz boşlukları kaldırır.")
            add_suggestion("normalize_case", "Harf düzenle", "Büyük/küçük harf tutarsızlıklarını giderir.")
            
    return success_response(suggestions)


@extend_schema(summary="Dönüşüm İşlemi Uygula", description="Bu uç nokta 'Dönüşüm İşlemi Uygula' işlemlerini gerçekleştirir. Frontend tarafında WizardPage içindeki analiz adımlarında kullanılır.")
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def apply_transformation(request, session_id):
    session = _session_or_404(request, session_id)
    if not session:
        return error_response("Oturum bulunamadı.", status_code=status.HTTP_404_NOT_FOUND)

    serializer = ApplyTransformationSerializer(data=request.data)
    if not serializer.is_valid():
        return error_response("Dönüşüm verisi geçersiz.", serializer.errors, status.HTTP_400_BAD_REQUEST)

    try:
        summary = apply_transformation_operation(
            session,
            serializer.validated_data["operation_type"],
            serializer.validated_data["column_name"],
            serializer.validated_data.get("params"),
        )
    except Exception as e:
        return error_response("Dönüşüm uygulanamadı.", {"detail": str(e)}, status.HTTP_400_BAD_REQUEST)
    return success_response({"summary": summary}, "Dönüşüm uygulandı.")


@extend_schema(summary="Yapılan Dönüşümleri Listele", description="Bu uç nokta 'Yapılan Dönüşümleri Listele' işlemlerini gerçekleştirir. Frontend tarafında WizardPage içindeki analiz adımlarında kullanılır.")
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def list_transformations(request, session_id):
    session = _session_or_404(request, session_id)
    if not session:
        return error_response("Oturum bulunamadı.", status_code=status.HTTP_404_NOT_FOUND)
    ops = TransformationOperation.objects.filter(analysis_session=session).order_by('-created_at')
    return success_response(TransformationOperationSerializer(ops, many=True).data)


# ─── Charts ──────────────────────────────────────────────────

@extend_schema(summary="Grafik Önerilerini Getir", description="Bu uç nokta 'Grafik Önerilerini Getir' işlemlerini gerçekleştirir. Frontend tarafında WizardPage içindeki analiz adımlarında kullanılır.")
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def chart_suggestions(request, session_id):
    session = _session_or_404(request, session_id)
    if not session:
        return error_response("Oturum bulunamadı.", status_code=status.HTTP_404_NOT_FOUND)

    suggestions = generate_chart_suggestions(session)
    generated_charts = {}

    for chart in ChartResult.objects.filter(analysis_session=session).order_by("-created_at"):
        chart_key = (
            chart.chart_type,
            chart.x_column,
            chart.y_column,
            chart.aggregation or "sum",
        )
        generated_charts.setdefault(chart_key, ChartResultSerializer(chart).data)

    for suggestion in suggestions:
        chart_key = (
            suggestion.get("chart_type"),
            suggestion.get("x_column"),
            suggestion.get("y_column"),
            suggestion.get("aggregation", "sum"),
        )
        generated_chart = generated_charts.get(chart_key)
        suggestion["generated"] = bool(generated_chart)
        if generated_chart:
            suggestion["generated_chart"] = generated_chart

    return success_response(suggestions)


@extend_schema(summary="Yeni Grafik Üret", description="Bu uç nokta 'Yeni Grafik Üret' işlemlerini gerçekleştirir. Frontend tarafında WizardPage içindeki analiz adımlarında kullanılır.")
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def generate_chart(request, session_id):
    session = _session_or_404(request, session_id)
    if not session:
        return error_response("Oturum bulunamadı.", status_code=status.HTTP_404_NOT_FOUND)

    serializer = GenerateChartSerializer(data=request.data)
    if not serializer.is_valid():
        return error_response("Grafik isteği geçersiz.", serializer.errors, status.HTTP_400_BAD_REQUEST)

    try:
        req_x = serializer.validated_data["x_column"]
        req_y = serializer.validated_data["y_column"]
        req_agg = serializer.validated_data.get("aggregation", "sum")
        
        # Count grafikleri için x ve y aynıysa y'yi adet yap
        if req_agg == "count" and req_x == req_y:
            req_y = "adet"
            
        chart_data = build_chart_data(
            session,
            req_x,
            req_y,
            req_agg,
            serializer.validated_data["chart_type"],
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

    chart = ChartResult.objects.create(
        analysis_session=session,
        chart_type=serializer.validated_data["chart_type"],
        title=serializer.validated_data["title"],
        x_column=req_x,
        y_column=req_y,
        aggregation=req_agg,
        chart_data_json=chart_data,
        ai_comment=None,
    )
    return success_response(ChartResultSerializer(chart).data, "Grafik verisi üretildi.", status.HTTP_201_CREATED)


@extend_schema(summary="Üretilen Grafikleri Listele", description="Bu uç nokta 'Üretilen Grafikleri Listele' işlemlerini gerçekleştirir. Frontend tarafında WizardPage içindeki analiz adımlarında kullanılır.")
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def list_charts(request, session_id):
    session = _session_or_404(request, session_id)
    if not session:
        return error_response("Oturum bulunamadı.", status_code=status.HTTP_404_NOT_FOUND)
    charts = ChartResult.objects.filter(analysis_session=session).order_by('-created_at')
    return success_response(ChartResultSerializer(charts, many=True).data)


# ─── AI ──────────────────────────────────────────────────────

@extend_schema(summary="Veri Profili Üzerine AI Yorumu", description="Bu uç nokta 'Veri Profili Üzerine AI Yorumu' işlemlerini gerçekleştirir. Frontend tarafında WizardPage içindeki analiz adımlarında kullanılır.")
@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def profile_comment(request, session_id):
    session = _session_or_404(request, session_id)
    if not session:
        return error_response("Oturum bulunamadı.", status_code=status.HTTP_404_NOT_FOUND)

    # 1. Önce veritabanında bu session için profile yorumu var mı bak
    existing_suggestion = AISuggestion.objects.filter(
        analysis_session=session,
        step_name="profile"
    ).first()

    if existing_suggestion:
        return success_response(
            data={
                "comment": existing_suggestion.suggestion_text,
                "cached": True
            },
            message="AI yorumu cache üzerinden getirildi."
        )

    # Eğer istek GET ise ve cache yoksa
    if request.method == "GET":
        return success_response(
            data={
                "comment": None,
                "cached": False
            },
            message="Henüz AI yorumu oluşturulmamış."
        )

    # 2. İstek POST ise ve Cache yoksa AI provider'a git
    prompt = build_profile_prompt(session.dataset, ColumnProfile.objects.filter(analysis_session=session))
    provider = get_ai_provider()
    ai_text = provider.generate_text(prompt)

    # 3. Eğer ai_text fallback/hata mesajıysa bunu cache'e kaydetmeyelim
    failure_phrases = [
        "AI kullanım limiti",
        "AI servisi",
        "API anahtarı",
        "yorum alınamadı",
        "AI yorumu şu anda",
        "Groq kullanım limiti",
        "OpenRouter kullanım limiti",
    ]

    is_failure = any(phrase.lower() in ai_text.lower() for phrase in failure_phrases)

    if not is_failure:
        AISuggestion.objects.create(
            analysis_session=session,
            step_name="profile",
            suggestion_text=ai_text,
            technical_reason="Veri profili üzerinden oluşturulan AI yorumu.",
            risk_level="low"
        )

    return success_response(
        data={
            "comment": ai_text,
            "cached": False
        },
        message="AI yorumu oluşturuldu."
    )


# ─── Report ──────────────────────────────────────────────────

@extend_schema(summary="Nihai Raporu Oluştur", description="Bu uç nokta 'Nihai Raporu Oluştur' işlemlerini gerçekleştirir. Frontend tarafında WizardPage içindeki analiz adımlarında kullanılır.")
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def generate_report(request, session_id):
    session = _session_or_404(request, session_id)
    if not session:
        return error_response("Oturum bulunamadı.", status_code=status.HTTP_404_NOT_FOUND)

    report_data = generate_final_report(session)
    report, _ = FinalReport.objects.update_or_create(
        analysis_session=session,
        defaults={
            "summary_text": report_data["summary"],
            "total_operations_applied": report_data["ops_count"],
            "report_file": report_data.get("export_path"),
        },
    )
    # Görev 7: completed_at zamanını set et
    session.status = "completed"
    session.current_step = "completed"
    session.completed_at = timezone.now()
    session.save(update_fields=["status", "current_step", "updated_at", "completed_at"])

    # Görev 2: storage_preference bilgisini response'a ekle
    response_data = FinalReportSerializer(report).data
    response_data["storage_preference"] = session.dataset.storage_preference
    return success_response(response_data, "Final rapor oluşturuldu.")


@extend_schema(summary="Nihai Raporu Getir", description="Bu uç nokta 'Nihai Raporu Getir' işlemlerini gerçekleştirir. Frontend tarafında WizardPage içindeki analiz adımlarında kullanılır.")
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def get_report(request, session_id):
    session = _session_or_404(request, session_id)
    if not session:
        return error_response("Oturum bulunamadı.", status_code=status.HTTP_404_NOT_FOUND)
    try:
        report = FinalReport.objects.get(analysis_session=session)
        response_data = FinalReportSerializer(report).data
        response_data["storage_preference"] = session.dataset.storage_preference
        return success_response(response_data)
    except FinalReport.DoesNotExist:
        return error_response("Rapor henüz oluşturulmadı.", status_code=status.HTTP_404_NOT_FOUND)


# ─── Downloads ───────────────────────────────────────────────

@extend_schema(summary="Temizlenmiş Veri Setini İndir", description="Bu uç nokta 'Temizlenmiş Veri Setini İndir' işlemlerini gerçekleştirir. Frontend tarafında WizardPage içindeki analiz adımlarında kullanılır.")
@api_view(["GET"])
@permission_classes([IsAuthenticated])
def download_cleaned_file(request, session_id):
    session = _session_or_404(request, session_id)
    if not session:
        return error_response("Oturum bulunamadı.", status_code=status.HTTP_404_NOT_FOUND)

    # Görev 2: Temporary storage kontrolü
    if session.dataset.storage_preference == 'temporary':
        return error_response(
            "Bu veri seti 'geçici' olarak işaretlenmiş. Analiz tamamlandığında dosyalar otomatik silindi.",
            status_code=status.HTTP_410_GONE,
        )

    if not session.dataset.cleaned_file:
        return error_response("Temizlenmiş dosya henüz yok.", status_code=status.HTTP_404_NOT_FOUND)

    return FileResponse(
        open(session.dataset.cleaned_file.path, "rb"),
        as_attachment=True,
        filename=f"temizlenmis_{session.dataset.file_name}",
    )
@extend_schema(summary="Genel Grafikler Üzerine AI Yorumu", description="Bu uç nokta 'Genel Grafikler Üzerine AI Yorumu' işlemlerini gerçekleştirir. Frontend tarafında WizardPage içindeki analiz adımlarında kullanılır.")
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def chart_comment(request, session_id):
    session = get_object_or_404(
        AnalysisSession,
        id=session_id,
        user=request.user
    )

    existing_suggestion = AISuggestion.objects.filter(
        analysis_session=session,
        step_name="chart"
    ).first()

    if existing_suggestion:
        return Response({
            "success": True,
            "message": "Grafik AI yorumu cache üzerinden getirildi.",
            "data": {
                "comment": existing_suggestion.suggestion_text,
                "cached": True
            }
        })

    charts = ChartResult.objects.filter(
        analysis_session=session
    ).order_by("-created_at")[:6]

    if charts.exists():
        chart_lines = []
        for chart in charts:
            chart_lines.append(
                f"- Grafik başlığı: {chart.title}\n"
                f"  Grafik tipi: {chart.chart_type}\n"
                f"  X kolonu: {chart.x_column or '-'}\n"
                f"  Y kolonu: {chart.y_column or '-'}\n"
                f"  Hesaplama: {chart.aggregation or '-'}"
            )
        chart_summary = "\n".join(chart_lines)
    else:
        chart_summary = (
            "Henüz oluşturulmuş grafik yok. "
            "Sistemin önerdiği grafikler üzerinden genel yorum yap."
        )

    dataset = session.dataset

    prompt = f"""
Sen teknik bilgisi olmayan kullanıcılara veri görselleştirme sonuçlarını sade Türkçe ile açıklayan bir asistansın.

Kullanıcının veri açıklaması:
{dataset.user_description or "Belirtilmemiş"}

Veri kategorisi:
{dataset.data_category or "Belirtilmemiş"}

Grafik bilgileri:
{chart_summary}

Görevin:
1. Bu grafiklerin kullanıcıya ne anlatabileceğini sade Türkçe ile açıkla.
2. Teknik terimleri mümkün olduğunca kullanma.
3. Kesin finansal karar verme; sadece dikkat edilmesi gereken noktaları belirt.
4. Cevabı 1 kısa paragraf ve 3 madde halinde yaz.
5. Eğer henüz grafik oluşturulmamışsa, önerilen grafiklerin ne işe yarayacağını genel olarak açıkla.
"""

    provider = get_ai_provider()
    ai_text = provider.generate_text(prompt)

    failure_phrases = [
        "AI kullanım limiti",
        "AI servisi",
        "API anahtarı",
        "yorum alınamadı",
        "AI yorumu şu anda",
        "Groq kullanım limiti",
        "OpenRouter kullanım limiti",
        "kullanılamıyor",
    ]

    is_failure = any(
        phrase.lower() in ai_text.lower()
        for phrase in failure_phrases
    )

    if not is_failure:
        AISuggestion.objects.create(
            analysis_session=session,
            step_name="chart",
            suggestion_text=ai_text,
            technical_reason="Grafik önerileri ve oluşturulan grafikler üzerinden AI yorumu.",
            risk_level="low"
        )

    return Response({
        "success": True,
        "message": "Grafik AI yorumu oluşturuldu.",
        "data": {
            "comment": ai_text,
            "cached": False
        }
    })


@extend_schema(summary="Tekil Grafik İçin AI Yorumu Üret", description="Bu uç nokta 'Tekil Grafik İçin AI Yorumu Üret' işlemlerini gerçekleştirir. Frontend tarafında WizardPage içindeki analiz adımlarında kullanılır.")
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def single_chart_comment(request, session_id):
    """
    Belirli bir grafik sonucu için AI yorumu oluşturur veya mevcut olanı döner.
    """
    session = _session_or_404(request, session_id)
    if not session:
        return error_response("Oturum bulunamadı.", status_code=status.HTTP_404_NOT_FOUND)

    chart_id = request.data.get("chart_id")
    if not chart_id:
        return error_response("Grafik ID belirtilmedi.", status_code=status.HTTP_400_BAD_REQUEST)

    chart = get_object_or_404(ChartResult, id=chart_id, analysis_session=session)

    # Eğer zaten yorum varsa cache'den döndür
    if chart.ai_comment:
        return success_response({"comment": chart.ai_comment, "cached": True})

    try:
        prompt = build_chart_comment_prompt(
            session.dataset,
            chart.title,
            chart.chart_type,
            chart.x_column,
            chart.y_column,
            chart.chart_data_json,
        )
        ai_comment = get_ai_provider().generate_text(prompt)

        # Hata kontrolü
        failure_phrases = ["AI kullanım limiti", "AI servisi", "API anahtarı", "yorum alınamadı", "kullanılamıyor"]
        is_failure = any(phrase.lower() in ai_comment.lower() for phrase in failure_phrases)

        if not is_failure:
            chart.ai_comment = ai_comment
            chart.save()

        return success_response({"comment": ai_comment, "cached": False})
    except Exception as e:
        return error_response("AI yorumu oluşturulamadı.", {"detail": str(e)}, status.HTTP_500_INTERNAL_SERVER_ERROR)
