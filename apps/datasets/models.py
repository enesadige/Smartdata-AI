from django.db import models
from django.contrib.auth.models import User

class Dataset(models.Model):
    STORAGE_CHOICES = [
        ('keep_all', 'Orijinal dosyayı ve analiz sonucunu sakla'),
        ('keep_results_only', 'Sadece analiz sonucunu sakla'),
        ('temporary', 'Sadece analiz için kullan, sonra sil'),
    ]
    CATEGORY_CHOICES = [
        ('sales', 'Satış verisi'),
        ('stock', 'Stok verisi'),
        ('purchase', 'Alış / tedarik verisi'),
        ('income_expense', 'Gelir-gider verisi'),
        ('customer', 'Müşteri verisi'),
        ('product', 'Ürün listesi'),
        ('invoice', 'Fatura / işlem verisi'),
        ('other', 'Diğer'),
        ('unknown', 'Bilmiyorum'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='datasets')
    original_file = models.FileField(upload_to='original_files/', blank=True, null=True)
    cleaned_file = models.FileField(upload_to='cleaned_files/', blank=True, null=True)
    file_name = models.CharField(max_length=255)
    file_type = models.CharField(max_length=20)
    file_size = models.PositiveIntegerField(default=0)
    row_count = models.PositiveIntegerField(default=0)
    column_count = models.PositiveIntegerField(default=0)
    data_category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='unknown')
    user_description = models.TextField(blank=True, null=True)
    storage_preference = models.CharField(max_length=50, choices=STORAGE_CHOICES, default='keep_all')
    is_original_deleted = models.BooleanField(default=False)
    is_deleted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.file_name

class AnalysisSession(models.Model):
    MODE_CHOICES = [
        ('ai', 'AI destekli mod'),
        ('manual', 'Manuel mod'),
    ]
    STATUS_CHOICES = [
        ('uploaded', 'Dosya yüklendi'),
        ('profiling', 'Profil çıkarılıyor'),
        ('profile_ready', 'Profil hazır'),
        ('cleaning', 'Temizleme aşaması'),
        ('transforming', 'Dönüştürme aşaması'),
        ('visualizing', 'Grafik aşaması'),
        ('reporting', 'Rapor aşaması'),
        ('completed', 'Tamamlandı'),
        ('failed', 'Hata oluştu'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='analysis_sessions')
    dataset = models.ForeignKey(Dataset, on_delete=models.CASCADE, related_name='analysis_sessions')
    mode = models.CharField(max_length=20, choices=MODE_CHOICES, default='ai')
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='uploaded')
    current_step = models.CharField(max_length=100, blank=True, null=True)
    error_message = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return f"{self.dataset.file_name} - {self.status}"
