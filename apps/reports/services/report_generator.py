from apps.cleaning.models import CleaningOperation
from apps.transformations.models import TransformationOperation
from apps.charts.models import ChartResult
from apps.profiling.models import ColumnProfile
from apps.ai_assistant.services.ai_provider import get_ai_provider
from .export_service import generate_export_file
from apps.core.services.dataframe_store import read_current_dataframe
from apps.profiling.services.advanced_profiler import run_advanced_profiling

def generate_final_report(session):
    cleaning_ops = CleaningOperation.objects.filter(analysis_session=session)
    transformation_ops = TransformationOperation.objects.filter(analysis_session=session)
    charts = ChartResult.objects.filter(analysis_session=session)
    total_ops = cleaning_ops.count() + transformation_ops.count()
    
    # Verinin özetini çıkar (Çok fazla kolon varsa prompt şişmesin diye ilk 10 kolonu alalım)
    try:
        df = read_current_dataframe(session.dataset)
        num_df = df.select_dtypes(include='number')
        cat_df = df.select_dtypes(exclude='number')
        
        num_summary = num_df.iloc[:, :10].describe().to_markdown() if not num_df.empty else "Sayısal kolon yok."
        cat_summary = cat_df.iloc[:, :10].describe().to_markdown() if not cat_df.empty else "Kategorik kolon yok."
    except Exception:
        num_summary = ""
        cat_summary = ""
    
    # Yapılan işlemlerin özetini oluştur
    ops_detail = ""
    for op in cleaning_ops[:5]:
        op_label = dict(CleaningOperation.OPERATION_TYPE_CHOICES).get(op.operation_type, op.operation_type)
        ops_detail += f"  - {op_label}"
        if op.column_name:
            ops_detail += f" ({op.column_name})"
        ops_detail += "\n"
    
    for op in transformation_ops[:5]:
        op_label = dict(TransformationOperation.OPERATION_TYPE_CHOICES).get(op.operation_type, op.operation_type)
        ops_detail += f"  - {op_label}"
        if op.column_name:
            ops_detail += f" ({op.column_name})"
        ops_detail += "\n"
    
    # Grafik sonuçlarının özeti
    chart_summary = ""
    for chart in charts[:10]:
        chart_summary += f"  - {chart.title} ({chart.chart_type})\n"
        chart_summary += f"    X Ekseni: {chart.x_column}, Y Ekseni: {chart.y_column}\n"
        if chart.y_column == 'adet':
            chart_summary += f"    (KRİTİK UYARI: Bu grafik işlem/satış ADEDİ gösterir. Kesinlikle ciro veya para geliri olarak YORUMLAMA.)\n"
        if chart.ai_comment:
            chart_summary += f"    Yorum: {chart.ai_comment}\n"
    
    # İleri düzey uyarıları al
    warning_summary = ""
    try:
        warnings = run_advanced_profiling(session, df)
        for w in warnings[:5]:
            warning_summary += f"  - [{w['type']}] {w['column']}: {w['message']}\n"
    except Exception:
        pass
    
    # AI prompt oluştur (Stratejik Danışman Odaklı Versiyon)
    prompt = f"""
Sen işletme sahiplerine, yöneticilere ve karar alıcılara veri odaklı stratejik içgörüler sunan kıdemli bir iş analisti ve ticari danışmansın.
Kullanıcı zaten hangi ürünün en çok sattığını veya hangi şehirde en çok ciro yapıldığını grafiklerde görüyor. Senin görevin ekrandaki sayıları tekrar etmek DEĞİL, bu sayıların işletme için "ne anlama geldiğini" ve "bundan sonra ne yapılması gerektiğini" anlatmaktır.

Hedef okuyucu teknik biri değildir (yazılımcı/veri bilimci değil). İşletmesinin karlılığını ve operasyonel verimliliğini artırmak isteyen bir patron veya yöneticidir. "Şirket" kelimesi yerine "İşletme" kelimesini kullan. "Bilinmiyor" veya eksik verileri ticari bir başarı/başarısızlık gibi yorumlama; bunları "veri kalitesi" veya "eksik kayıt problemi" olarak değerlendir.

[Veri Bağlamı]
- Dosya adı: {session.dataset.file_name}
- Kullanıcının açıklaması: {session.dataset.user_description or 'Belirtilmemiş'}
- Veri kategorisi: {session.dataset.get_data_category_display()}

[Analiz Verileri]
Aşağıdaki ham özetleri sadece çıkarım yapmak için kullan, verileri doğrudan rapora listeleme:

Sayısal Özet:
{num_summary}

Kategorik Özet:
{cat_summary}

Oluşturulan Grafikler ({charts.count()} adet):
{chart_summary if chart_summary else 'Grafik yok'}

Sistem Uyarıları (Kontrol Gerektiren Noktalar):
{warning_summary if warning_summary else 'Yok'}

Raporu yazarken "{session.dataset.get_data_category_display()}" kategorisine uygun bir başlık kullan (Örn: "Stok Analiz Raporu", "Satış ve Ciro Analizi", "İnsan Kaynakları Özeti"). "İşletme Stok Analiz Raporu" başlığını sadece stok verisiyse kullan.

Rapor Formatı:

# [Dinamik Kategori Başlığı]

## 1. Ticari Performans Özeti
Verinin genel gidişatını yorumla. "En çok satan X" yerine, "X ürünü satışların lokomotifi olmuş, bu durum şirketin karlılığını belirliyor" gibi büyük resmi gösteren ticari bir giriş yap.

## 2. Stratejik İçgörüler (Neden Önemli?)
Grafiklerde ve özetlerde gördüğün trendleri yorumla. Neden bir kategori diğerinden iyi? Düşük performans gösteren bölgeler/ürünler için sezonluk veya pazarlama eksikliği gibi varsayımlar sun. Verileri birbiriyle çaprazla (Örn: En çok satan ürün hangi şehirde popüler?).

## 3. Riskler ve Anomaliler
Sistem uyarılarında yer alan veya senin sayısal veride fark ettiğin riskleri açıkla. Hatalı girişler, negatif stok/tutar, aşırı maliyet dengesizlikleri veya tek bir ürüne/müşteriye aşırı bağımlılık gibi riskleri iş diliyle uyar.

## 4. Aksiyon Planı (Ne Yapılmalı?)
Somut, uygulanabilir ve ticari değeri olan tavsiyeler ver. 
(Örn: "Ankara'da satışlar çok iyi olduğu için oradaki lojistik ağınızı genişletmeyi düşünebilirsiniz", "En az satan kışlık ürünler için stok eritme kampanyaları planlanabilir", "Negatif görünen kayıtların iade/iptal veya sistemsel hata olup olmadığını muhasebe ile teyit edin").

Kesin kurallar:
- ASLA "Grafiğe göre en çok X satmış, en düşük Y satmış" gibi basit özetler yapma. Her bulguyu bir 'sebep' veya 'fırsat' ile ilişkilendir.
- Asla "genel olarak iyi bir görünüm", "kötü bir tablo var" gibi veriye dayanmayan soyut iddialarda bulunma. Bulgunu her zaman veriyle destekle (Örn: "Temmuz ayında ciro en yüksek seviyeye çıkmış; Web kanalı ciroda öne çıkıyor").
- Satış verisi raporunda metrik ve grafik önceliğin şu sırada olmalıdır: 1) Aylara/Zamana göre toplam ciro, 2) Satış kanalına göre ciro, 3) Ürünlere göre satış adedi, 4) Kategoriye göre toplam ciro, 5) Ödeme yöntemi dağılımı, 6) KDV/vergi grafikleri.
- KDV/Vergi grafikleri işletmenin ana ticari başarısı DEĞİLDİR. Eğer KDV yüksekse bunu başarı gibi değil, "KDV oranlarıyla uyumu kontrol edilebilir" şeklinde SADECE Riskler/Kontroller bölümünde kısaca belirt.
- Grafikleri yorumlarken Y ekseninin Adet mi (miktar/sayı) yoksa Tutar mı (ciro/gelir) olduğuna ÇOK DİKKAT ET. Adet grafiklerini ciroymuş gibi anlatma.
- Kullanıcıya neyi "görmesi gerektiğini" değil, o gördüğü şeyin "işletmesine nasıl para veya zaman kazandıracağını" anlat.
- "kolon", "aykırı değer", "eksik veri" gibi veri bilimi terimleri kullanma.
- Markdown formatında temiz, kısa paragraflarla yaz.
- CEVAP SADECE TÜRKÇE OLSUN. ASLA İngilizce, İspanyolca (örn: investigación), Çince, Japonca veya başka bir yabancı dilde kelime kullanma. Tamamen Türkçe iş dili kullan.
- Veride "maliyet", "gider" veya gerçek "kâr" kolonu yoksa "kârlı", "kârlılık", "kar ediyor", "kârlı görünüm" gibi ifadeleri KESİNLİKLE KULLANMA. Bunun yerine "ciro", "satış performansı", "satış hacmi" veya "gelir görünümü" gibi daha güvenli kelimeler kullan.
"""
    def _is_ai_failure_text(text: str) -> bool:
        if not text:
            return True

        lowered = text.lower()

        failure_phrases = [
            "ai kullanım limiti",
            "ai servisi",
            "api anahtarı",
            "yorum alınamadı",
            "ai yorumu şu anda",
            "groq kullanım limiti",
            "openrouter kullanım limiti",
            "kullanılamıyor",
            "quota",
            "resource_exhausted",
            "unavailable",
        ]

        return any(phrase in lowered for phrase in failure_phrases)

    fallback_summary = f"""
# Analiz Raporu

## Genel Özet

Veri seti başarıyla analiz edildi. Toplam {total_ops} temizlik/dönüşüm işlemi uygulandı ve {charts.count()} görselleştirme oluşturuldu.

## Yapılan İşlemler

{ops_detail if ops_detail else "- Bu analizde kaydedilmiş temizlik veya dönüşüm işlemi bulunmuyor."}

## Grafik Özeti

{chart_summary if chart_summary else "- Henüz oluşturulmuş grafik bulunmuyor."}

## Dikkat Edilmesi Gerekenler

{warning_summary if warning_summary else "- Kritik veri uyarısı bulunamadı veya ileri analiz sonucu üretilemedi."}

## Not

AI sağlayıcısından detaylı rapor alınamadığı için bu rapor sistem tarafından temel analiz özeti olarak oluşturuldu.
""".strip()

    try:
        ai_summary = get_ai_provider().generate_text(prompt)

        if _is_ai_failure_text(ai_summary):
            ai_summary = fallback_summary

    except Exception:
        ai_summary = fallback_summary
        
    import re
    # Remove CJK characters (Chinese, Japanese, Korean)
    ai_summary = re.sub(r'[\u4e00-\u9fff\u3040-\u309f\u30a0-\u30ff\uac00-\ud7af]', '', ai_summary)
    
    replacements = {
        "investigación": "araştırma",
        "稳": "dengeli",
        "必要": "gerekli"
    }
    for foreign_word, turkish_word in replacements.items():
        ai_summary = ai_summary.replace(foreign_word, turkish_word)

    
    # Export dosyasını oluştur (Excel olarak)
    export_path = generate_export_file(session.dataset)
    
    # Dosya saklama tercihlerine (storage_preference) göre temizlik yap
    import os
    dataset = session.dataset
    pref = dataset.storage_preference
    
    if pref in ['keep_results_only', 'temporary']:
        if dataset.original_file and os.path.isfile(dataset.original_file.path):
            os.remove(dataset.original_file.path)
            dataset.original_file = None
            dataset.is_original_deleted = True
            
    if pref == 'temporary':
        if dataset.cleaned_file and os.path.isfile(dataset.cleaned_file.path):
            os.remove(dataset.cleaned_file.path)
            dataset.cleaned_file = None
            
    dataset.save()
    
    return {
        "summary": ai_summary.strip(),
        "ops_count": total_ops,
        "export_path": export_path,
        "storage_preference": dataset.storage_preference,
    }
