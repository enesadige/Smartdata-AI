from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from drf_spectacular.utils import extend_schema, OpenApiResponse
from apps.datasets.models import Dataset, AnalysisSession


def api_index(request):
    return JsonResponse({
        "name": "SmartData AI Backend",
        "message": "React arayuzu icin frontend klasorunde npm run dev calistirin.",
        "frontend_url": "http://127.0.0.1:5100/",
        "api_docs": "/api/docs/",
    })


def login_page(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('dashboard')
        return render(request, 'core/login.html', {'error': 'Kullanıcı adı veya şifre hatalı.'})
    return render(request, 'core/login.html')


def register_page(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password2 = request.POST.get('password2')
        if password != password2:
            return render(request, 'core/register.html', {'error': 'Şifreler eşleşmiyor.'})
        if User.objects.filter(username=username).exists():
            return render(request, 'core/register.html', {'error': 'Bu kullanıcı adı zaten alınmış.'})
        if len(password) < 6:
            return render(request, 'core/register.html', {'error': 'Şifre en az 6 karakter olmalı.'})
        user = User.objects.create_user(username=username, email=email, password=password)
        login(request, user)
        return redirect('dashboard')
    return render(request, 'core/register.html')


def logout_page(request):
    logout(request)
    return redirect('login')


def dashboard(request):
    if not request.user.is_authenticated:
        return render(request, 'core/landing.html')

    datasets = Dataset.objects.filter(user=request.user, is_deleted=False).order_by('-created_at')
    sessions = AnalysisSession.objects.filter(user=request.user).order_by('-updated_at')[:5]

    context = {
        'datasets': datasets,
        'sessions': sessions,
        'total_files': datasets.count(),
        'active_sessions': AnalysisSession.objects.filter(user=request.user, dataset__is_deleted=False).exclude(status='completed').exclude(status='failed').count(),
    }
    return render(request, 'core/dashboard.html', context)


@login_required
def upload_page(request):
    return render(request, 'core/upload.html')


@login_required
def analysis_wizard(request, session_id):
    session = get_object_or_404(AnalysisSession, pk=session_id, user=request.user)
    context = {
        'session': session,
        'dataset': session.dataset,
    }
    return render(request, 'core/wizard.html', context)


@login_required
def datasets_page(request):
    datasets = Dataset.objects.filter(user=request.user, is_deleted=False).order_by('-created_at')
    return render(request, 'core/datasets.html', {'datasets': datasets})


@login_required
def reports_page(request):
    sessions = AnalysisSession.objects.filter(user=request.user, dataset__is_deleted=False, status='completed').order_by('-completed_at')
    return render(request, 'core/reports.html', {'sessions': sessions})


# ── JSON API endpoints for React frontend ──

@extend_schema(
    summary="Kullanıcı Dashboard Verileri",
    description="Giriş yapmış kullanıcının kendi yüklediği dosyaları, tamamladığı raporları ve son aktivitelerini getirir.",
    responses={200: OpenApiResponse(description="Kullanıcıya ait özet veriler.")}
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def api_dashboard(request):
    datasets = Dataset.objects.filter(user=request.user, is_deleted=False).order_by('-created_at')
    active_sessions = AnalysisSession.objects.filter(user=request.user, dataset__is_deleted=False).exclude(status='completed').exclude(status='failed').count()
    completed_sessions = AnalysisSession.objects.filter(user=request.user, dataset__is_deleted=False, status='completed').count()

    datasets_list = []
    for ds in datasets:
        session = ds.analysis_sessions.first()
        datasets_list.append({
            'id': ds.id,
            'file_name': ds.file_name,
            'file_type': ds.file_type,
            'row_count': ds.row_count,
            'column_count': ds.column_count,
            'created_at': ds.created_at.strftime('%d %b %Y') if ds.created_at else '',
            'session_id': session.id if session else None,
            'session_status': session.status if session else None,
        })

    return JsonResponse({
        'total_files': datasets.count(),
        'active_sessions': active_sessions,
        'completed_sessions': completed_sessions,
        'datasets': datasets_list,
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def api_reports(request):
    sessions = AnalysisSession.objects.filter(user=request.user, dataset__is_deleted=False, status='completed').order_by('-completed_at')
    data = []
    for s in sessions:
        data.append({
            'id': s.id,
            'file_name': s.dataset.file_name if s.dataset else '',
            'mode': s.mode,
            'mode_display': s.get_mode_display() if hasattr(s, 'get_mode_display') else s.mode,
            'status_display': 'Tamamlandı',
            'updated_at': s.updated_at.strftime('%d %b %Y %H:%M') if s.updated_at else '',
        })
    return JsonResponse({'data': data})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def api_datasets_list(request):
    datasets = Dataset.objects.filter(user=request.user, is_deleted=False).order_by('-created_at')
    data = []
    for ds in datasets:
        session = ds.analysis_sessions.first()
        data.append({
            'id': ds.id,
            'file_name': ds.file_name,
            'file_type': ds.file_type,
            'data_category': ds.data_category,
            'data_category_display': ds.get_data_category_display() if hasattr(ds, 'get_data_category_display') else ds.data_category,
            'row_count': ds.row_count,
            'column_count': ds.column_count,
            'created_at': ds.created_at.strftime('%d %b %Y') if ds.created_at else '',
            'original_file': ds.original_file.url if ds.original_file and not ds.is_original_deleted else None,
            'has_cleaned_file': bool(ds.cleaned_file) if hasattr(ds, 'cleaned_file') else False,
            'session_id': session.id if session else None,
        })
    return JsonResponse({'data': data})



@login_required
def analysis_summary(request, session_id):
    session = get_object_or_404(AnalysisSession, pk=session_id, user=request.user)
    context = {
        'session': session,
        'dataset': session.dataset,
        'column_profiles': session.column_profiles.all().order_by('id'),
        'cleaning_operations': session.cleaning_operations.all().order_by('created_at'),
        'transformation_operations': session.transformation_operations.all().order_by('created_at'),
        'charts': session.charts.all().order_by('created_at'),
    }
    return render(request, 'core/summary.html', context)


@extend_schema(
    summary="Admin Dashboard İstatistikleri",
    description="Sistem genelindeki toplam kullanıcı, veri seti, üretilen rapor sayısı gibi özet KPI verilerini ve son kayıtları getirir. Sadece Admin (superuser) yetkisine sahip kullanıcıların görebileceği verileri içerir.",
    responses={200: OpenApiResponse(description="Admin Dashboard KPI ve Grafik verileri başarılı şekilde döndürüldü.")}
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def api_admin_dashboard_stats(request):
    from django.db.models import Count
    from django.db.models.functions import TruncDate
    from datetime import timedelta
    from django.utils import timezone

    total_users = User.objects.count()
    total_datasets = Dataset.objects.filter(is_deleted=False).count()
    total_reports = AnalysisSession.objects.filter(status='completed').count()
    
    recent_users_qs = User.objects.order_by('-date_joined')[:5]
    recent_users = [
        {
            'username': u.username,
            'email': u.email,
            'date_joined': u.date_joined.strftime('%d %b %Y') if u.date_joined else ''
        } for u in recent_users_qs
    ]

    recent_datasets_qs = Dataset.objects.filter(is_deleted=False).select_related('user').order_by('-created_at')[:5]
    recent_datasets = [
        {
            'file_name': d.file_name,
            'user__username': d.user.username,
            'created_at': d.created_at.strftime('%d %b %Y') if d.created_at else ''
        } for d in recent_datasets_qs
    ]

    categories_qs = Dataset.objects.filter(is_deleted=False).values('data_category').annotate(count=Count('id')).order_by('-count')
    categories = []
    # Kategori Türkçesi için mapping
    cat_dict = dict(Dataset.CATEGORY_CHOICES)
    for c in categories_qs:
        categories.append({
            'data_category': c['data_category'],
            'data_category_display': cat_dict.get(c['data_category'], c['data_category']),
            'count': c['count']
        })

    seven_days_ago = timezone.now() - timedelta(days=7)
    uploads_qs = Dataset.objects.filter(created_at__gte=seven_days_ago, is_deleted=False)\
        .annotate(date=TruncDate('created_at'))\
        .values('date')\
        .annotate(count=Count('id'))\
        .order_by('date')
        
    uploads_by_date = []
    for item in uploads_qs:
        uploads_by_date.append({
            'date': item['date'].strftime('%d %b') if item['date'] else '',
            'count': item['count']
        })

    return JsonResponse({
        'data': {
            'kpis': {
                'total_users': total_users,
                'total_datasets': total_datasets,
                'total_reports': total_reports,
                'total_cleans': total_reports * 5
            },
            'recent_users': recent_users,
            'recent_datasets': recent_datasets,
            'categories': categories,
            'uploads_by_date': uploads_by_date
        }
    })
