def build_profile_prompt(dataset, profiles):
    """Veri profili hakkında AI yorumu üretmek için prompt."""
    # Analiz dışı bırakılan kolonları filtrele
    active_profiles = [p for p in profiles if not p.exclude_from_analysis]
    
    profile_summary = ""
    for p in active_profiles:
        profile_summary += f"- {p.column_name}: {p.detected_type}, %{p.missing_ratio*100:.1f} eksik\n"

    prompt = f"""
Sen teknik bilgisi olmayan kullanıcılara veri temizleme konusunda yardımcı olan sade dilli bir asistansın.
Kullanıcı açıklaması: {dataset.user_description}
Veri kategorisi: {dataset.data_category}

Veri Özeti:
{profile_summary}

Görevin:
1. Bu verinin neyle ilgili olduğunu ve genel yapısını sade bir Türkçe ile açıkla.
2. Tespit edilen kolon tipleri mantıklı mı yorumla.
3. Kullanıcıya bir sonraki adım için güven ver.
Kısa ve öz ol. Teknik terimlerden kaçın.
"""
    return prompt.strip()


def build_cleaning_prompt(dataset, suggestions):
    """Temizlik önerileri hakkında AI açıklaması üretmek için prompt."""
    prompt = f"""
Verideki şu eksiklikleri tespit ettim:
{suggestions}

Bu eksiklikleri nasıl gidermeliyiz? Her bir sorun için nedenini açıklayarak sade bir öneri sun. 
Kullanıcıya "şunu yapalım mı?" diye sor.
"""
    return prompt.strip()


def build_cleaning_comment_prompt(dataset, quality_data):
    """Temizlik adımında AI asistanın kullanıcıya göstereceği yorum promptu."""
    missing_info = ""
    for mv in quality_data.get("missing_values", []):
        missing_info += f"  - {mv['column_name']} ({mv['detected_type']}): {mv['missing_count']} eksik değer\n"
    
    dup_count = quality_data.get("duplicates", {}).get("count", 0)
    empty_cols = quality_data.get("empty_columns", [])
    warnings = quality_data.get("advanced_warnings", [])
    
    warning_info = ""
    for w in warnings:
        warning_info += f"  - {w['column']}: {w['message']}\n"

    category_specific_note = (
        "Satış verisi olduğu için 'stok' kelimesini KESİNLİKLE kullanma. 'Riskli alanlar otomatik doldurulmadı. Bu sayede sistem sipariş ID, adet, fiyat, KDV ve net tutar gibi önemli bilgileri yanlış tahmin ederek veriyi bozmaz.' şeklinde belirt."
        if dataset.data_category == 'sales'
        else "Kritik kolonlarda (parasal tutarlar, oranlar, adetler veya serbest metinler) eksik değer varsa, bunun otomatik olarak uydurma verilerle doldurulmadığını, analizin doğruluğu için kullanıcı kontrolüne veya analiz dışına bırakıldığını vurgula."
    )

    prompt = f"""
Sen teknik bilgisi olmayan kullanıcılara yardımcı olan dikkatli ve profesyonel bir veri asistanısın.
Kullanıcının verisi: "{dataset.file_name}" ({dataset.get_data_category_display()})
Amacı: {dataset.user_description or 'Belirtilmemiş'}

Tespit edilen veri kalitesi sorunları:
- Eksik değerli kolonlar:
{missing_info if missing_info else '  Yok — belirgin eksik değer problemi görünmüyor.'}
- Tekrarlı satır sayısı: {dup_count}
- Neredeyse tamamen boş kolon sayısı: {len(empty_cols)}

{f'İleri düzey uyarılar:{chr(10)}{warning_info}' if warning_info else ''}

Görevin:
1. Kullanıcıya veride ne tür sorunlar bulunduğunu sade Türkçe ile açıkla.
2. Eksik değer, tekrar eden satır, boş kolon ve aykırı değer varsa bunları ayrı ayrı belirt.
3. "AI Otomatik Temizlesin" (veya "Güvenli Temizlik Yap") butonunun; tarih, para ve metin formatlarını düzelteceğini, hesaplanabilir eksikleri formülle tamamlayacağını, güvenli kategorik eksikleri "Bilinmiyor" olarak işaretleyeceğini ve riskli alanları otomatik değiştirmeden kullanıcı kontrolüne bırakacağını açıkla.
4. {category_specific_note}
5. Kesin garanti verme. "Her şeyi düzeltirim", "sorun yok", "merak etmeyin hepsini çözerim" gibi ifadeler kullanma.
6. Kullanıcıyı korkutmadan, ama temkinli bir dille yönlendir.

Kurallar:
- Cevabın tamamen Türkçe olsun.
- Emoji kullanma.
- Teknik terim kullanırsan hemen yanında basit açıklamasını ver.
- 1 kısa paragraf ve en fazla 4 madde yaz.
- Son cümlede kullanıcıya otomatik temizlikten sonra sonucu kontrol etmesini öner.
"""
    return prompt.strip()


def build_chart_comment_prompt(dataset, chart_title, chart_type, x_col, y_col, chart_data):
    """Oluşturulan grafik hakkında AI yorumu üretmek için prompt."""
    from apps.profiling.models import ColumnProfile

    excluded_columns = set(
        ColumnProfile.objects.filter(
            dataset=dataset,
            column_name__in={x_col, y_col},
            exclude_from_analysis=True,
        ).values_list("column_name", flat=True)
    )
    if excluded_columns:
        raise ValueError(
            f"Analiz dışı bırakılmış kolonlar AI grafik yorumunda kullanılamaz: {', '.join(sorted(excluded_columns))}"
        )

def summarize_chart_data_for_prompt(chart_data, x_col, y_col, chart_type="bar"):
    if not chart_data:
        return "Veri özeti alınamadı."

    valid_items = []
    for item in chart_data:
        try:
            y_val = float(item.get(y_col))
            valid_items.append((item.get(x_col), y_val))
        except Exception:
            continue

    if not valid_items:
        return "Sayısal grafik özeti alınamadı."

    sorted_by_value = sorted(valid_items, key=lambda x: x[1], reverse=True)
    max_x, max_y = sorted_by_value[0]
    min_x, min_y = sorted_by_value[-1]

    if chart_type == "line":
        sorted_by_date = sorted(valid_items, key=lambda x: str(x[0]))
        first_x, first_y = sorted_by_date[0]
        last_x, last_y = sorted_by_date[-1]
        
        return f"""
Zaman Trendi Özeti:
  - İlk Dönem ({first_x}): {first_y}
  - Son Dönem ({last_x}): {last_y}
  - En Yüksek Dönem ({max_x}): {max_y}
  - En Düşük Dönem ({min_x}): {min_y}
""".strip()
    else:
        top_lines = "\n".join(
            f"  - {x}: {y}"
            for x, y in sorted_by_value[:5]
        )

        return f"""
En yüksek değer ({max_x}): {max_y}
En düşük değer ({min_x}): {min_y}

En yüksek ilk 5 değer:
{top_lines}
""".strip()


def build_chart_comment_prompt(dataset, chart_title, chart_type, x_col, y_col, chart_data):
    """Oluşturulan grafik hakkında AI yorumu üretmek için prompt."""
    from apps.profiling.models import ColumnProfile

    excluded_columns = set(
        ColumnProfile.objects.filter(
            dataset=dataset,
            column_name__in={x_col, y_col},
            exclude_from_analysis=True,
        ).values_list("column_name", flat=True)
    )
    if excluded_columns:
        raise ValueError(
            f"Analiz dışı bırakılmış kolonlar AI grafik yorumunda kullanılamaz: {', '.join(sorted(excluded_columns))}"
        )

    # Chart data'dan özet çıkar
    data_summary = summarize_chart_data_for_prompt(chart_data, x_col, y_col, chart_type)
    negative_items = []
    
    if chart_data and len(chart_data) > 0:
        # Özellikle stok/envanter verilerinde negatif değerler gerçek stok azlığından çok
        # hatalı kayıt, iade, sayım düzeltmesi veya negatif hareket kaynaklı olabilir.
        for item in chart_data:
            x_val = item.get(x_col, "N/A")
            y_val = item.get(y_col)
            try:
                numeric_y = float(y_val)
            except (TypeError, ValueError):
                continue
            if numeric_y < 0:
                negative_items.append((x_val, numeric_y))

    negative_summary = ""
    if negative_items:
        negative_summary = "\nNegatif değer görülen kayıtlar:\n"
        for x_val, numeric_y in negative_items[:5]:
            negative_summary += f"  - {x_val}: {numeric_y}\n"

    prompt = f"""
Sen bir veri analisti asistanısın. Kullanıcı "{dataset.file_name}" verisinden bir grafik oluşturdu.
Veri kategorisi: {dataset.get_data_category_display()}

Grafik bilgileri:
- Başlık: {chart_title}
- Tür: {chart_type}
- X Ekseni: {x_col}
- Y Ekseni: {y_col} {'(DİKKAT: Bu bir ADET grafiğidir, CİRO veya GELİR olarak YORUMLAMA!)' if y_col == 'adet' else ''}

En yüksek/öne çıkan veriler:
{data_summary if data_summary else '  Veri özeti alınamadı.'}{negative_summary if negative_summary else ''}

Görevin:
1. Bu grafiğin ne gösterdiğini 1-2 cümleyle sade dilde açıkla.
2. Öne çıkan bir bulgu veya trend varsa kısaca belirt.
3. Kullanıcının bu grafikten ne çıkarması gerektiğine dair kısa bir ipucu ver.
4. Eğer negatif değer varsa bunu normal stok azlığı gibi yorumlama. Negatif değerin hatalı kayıt, iade, sayım düzeltmesi veya yanlış girilmiş hareketten kaynaklanabileceğini açıkça belirt.
5. Eğer bu grafik KDV, vergi veya benzeri bir tutar grafiğiyse (kdv_tutari) ve yüksek bir değer (sıçrama) varsa, bunu doğrudan "hatalı kayıt" diye uyarma veya büyük bir başarı gibi yorumlama. "Bu artış aynı ay cirodaki yükselişle paralel görünüyor olabilir. Yine de KDV oranlarının uyumlu olup olmadığı kontrol edilebilir" şeklinde daha dengeli bir analiz yap.

2-3 cümlelik kısa ve öz bir yorum yaz. Teknik terimlerden kaçın. Doğrudan sonuç odaklı konuş. SADECE TÜRKÇE kullan.
"""
    return prompt.strip()
