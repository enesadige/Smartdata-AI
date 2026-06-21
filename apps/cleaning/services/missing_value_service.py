from apps.profiling.models import ColumnProfile
from apps.core.services.dataframe_store import read_current_dataframe

TEXT_NOTE_KEYWORDS = [
    "aciklama", "açıklama", "not", "note", "ic_not", "iç_not",
    "yorum", "description", "kampanya_notu", "kampanya", "kodu", "kod"
]

ID_CODE_KEYWORDS = [
    "id", "kod", "code", "no", "uuid", "fis", "fiş",
    "fatura", "belge", "referans"
]

CRITICAL_NUMERIC_KEYWORDS = [
    "miktar", "adet", "tutar", "toplam", "stok_degeri",
    "mevcut_stok", "birim_maliyet", "maliyet", "fiyat",
    "gelir", "gider", "borc", "borç", "alacak",
    "kdv_orani", "oran", "vergi",
    "minimum_stok", "min_stok", "kritik_stok_limiti", "stok_esigi", "stok_eşiği"
]

SAFE_UNKNOWN_CATEGORY_KEYWORDS = [
    "depo", "tedarikci", "tedarikçi", "sehir", "şehir",
    "il", "ilce", "ilçe", "odeme", "ödeme", "kategori",
    "alt_kategori", "durum", "tip", "tur", "tür",
    "personel", "sorumlu"
]


def _norm_col_name(column_name):
    return str(column_name or "").lower().strip()


def _has_keyword(column_name, keywords):
    name = _norm_col_name(column_name)
    return any(keyword in name for keyword in keywords)


def _is_note_like_column(column_name):
    return _has_keyword(column_name, TEXT_NOTE_KEYWORDS)


def _is_id_or_code_column(column_name):
    return _has_keyword(column_name, ID_CODE_KEYWORDS)


def _is_critical_numeric_column(column_name):
    return _has_keyword(column_name, CRITICAL_NUMERIC_KEYWORDS)


def _is_safe_unknown_category_column(column_name):
    return _has_keyword(column_name, SAFE_UNKNOWN_CATEGORY_KEYWORDS)


def _option(type_, label, is_recommended=False, risk_level="medium", reason=""):
    return {
        "type": type_,
        "label": label,
        "is_recommended": is_recommended,
        "risk_level": risk_level,
        "reason": reason,
    }

def generate_missing_value_suggestions(session, df):
    profiles = ColumnProfile.objects.filter(
        analysis_session=session,
        exclude_from_analysis=False
    )

    suggestions = []

    for profile in profiles:
        column_name = profile.column_name

        if column_name not in df.columns:
            continue

        current_missing = int(df[column_name].isna().sum())

        if current_missing == 0:
            continue

        missing_ratio = float(df[column_name].isna().mean())
        detected_type = profile.detected_type

        col_suggestions = {
            "column_name": column_name,
            "missing_count": current_missing,
            "missing_ratio": missing_ratio,
            "detected_type": detected_type,
            "options": []
        }

        # 1) Açıklama / not / kampanya gibi serbest metin kolonları
        # Bunları mod ile doldurmak veriyi kirletir.
        if _is_note_like_column(column_name):
            col_suggestions["options"] = [
                _option(
                    "fill_missing_unknown",
                    "Boşları 'Bilinmiyor' olarak işaretle",
                    is_recommended=False,
                    risk_level="medium",
                    reason="Açıklama/not alanları serbest metin olabilir. Aynı değeri herkese yazmak yanıltıcıdır."
                ),
                _option(
                    "drop_missing_rows",
                    "Bu alanı boş olan satırları sil",
                    is_recommended=False,
                    risk_level="high",
                    reason="Açıklama/not eksik diye satır silmek veri kaybına yol açabilir."
                ),
            ]

            # Çok boşsa otomatik doldurma değil, analiz dışı bırakma önerisi manuel listeye düşsün diye is_recommended=False bırakıyoruz.
            if missing_ratio >= 0.80:
                col_suggestions["options"].insert(
                    0,
                    _option(
                        "exclude_column",
                        "Analiz dışı bırak (Çok Fazla Boş)",
                        is_recommended=False,
                        risk_level="medium",
                        reason="Bu kolon %80'den fazla boş değere sahip. Çok boş olduğu için kullanıcı kararı önerilir. Veriyi kirletmemesi için analiz dışı bırakabilirsiniz."
                    )
                )

            suggestions.append(col_suggestions)
            continue

        # 2) ID / kod / belge no gibi kolonlar
        # Bunlar tahmin edilerek doldurulmaz.
        if detected_type == "id" or _is_id_or_code_column(column_name):
            col_suggestions["options"] = [
                _option(
                    "fill_missing_unknown",
                    "Boşları 'Bilinmiyor' olarak işaretle",
                    is_recommended=False,
                    risk_level="medium",
                    reason="Kimlik/kod alanları otomatik tahmin edilmemelidir."
                ),
                _option(
                    "drop_missing_rows",
                    "Eksik satırları sil",
                    is_recommended=False,
                    risk_level="high",
                    reason="Kod eksik diye satır silmek veri kaybına yol açabilir; kullanıcı kontrolü gerekir."
                ),
            ]
            suggestions.append(col_suggestions)
            continue

        # 3) Sayısal / para kolonları
        if detected_type in ["numeric", "money"]:
            if _is_critical_numeric_column(column_name):
                # Kritik iş metrikleri otomatik medyan/ortalama ile doldurulmasın.
                col_suggestions["options"] = [
                    _option(
                        "fill_missing_median",
                        "Medyan ile doldur",
                        is_recommended=False,
                        risk_level="high",
                        reason="Bu kolon işletme hesabını etkileyebilir. Otomatik medyan doldurma yanıltıcı sonuç üretebilir."
                    ),
                    _option(
                        "fill_missing_mean",
                        "Ortalama ile doldur",
                        is_recommended=False,
                        risk_level="high",
                        reason="Ortalama, aykırı değerlerden etkilenebilir ve yanlış sonuç doğurabilir."
                    ),
                    _option(
                        "drop_missing_rows",
                        "Eksik satırları sil",
                        is_recommended=False,
                        risk_level="high",
                        reason="Kritik sayısal alan eksik diye satır silmek veri kaybına yol açabilir."
                    ),
                ]
            else:
                # Daha az kritik sayısal alanlarda medyan önerilebilir ama yine düşük/orta risk.
                col_suggestions["options"] = [
                    _option(
                        "fill_missing_median",
                        "Medyan ile doldur",
                        is_recommended=True,
                        risk_level="medium",
                        reason="Bu sayısal alan kritik görünmüyor. Medyan, ortalamaya göre daha güvenli bir doldurma yöntemidir."
                    ),
                    _option(
                        "fill_missing_mean",
                        "Ortalama ile doldur",
                        is_recommended=False,
                        risk_level="medium",
                        reason="Ortalama aykırı değerlerden etkilenebilir."
                    ),
                    _option(
                        "drop_missing_rows",
                        "Eksik satırları sil",
                        is_recommended=False,
                        risk_level="high",
                        reason="Satır silmek veri kaybı oluşturabilir."
                    ),
                ]

        # 4) Kategorik kolonlar
        elif detected_type == "categorical":
            if _is_safe_unknown_category_column(column_name):
                col_suggestions["options"] = [
                    _option(
                        "fill_missing_unknown",
                        "'Bilinmiyor' olarak işaretle",
                        is_recommended=True,
                        risk_level="safe",
                        reason="Bu alan grup/seçenek bilgisi gibi görünüyor. Eksikleri tahmin etmek yerine 'Bilinmiyor' yazmak daha güvenli."
                    ),
                    _option(
                        "fill_missing_mode",
                        "En sık değer ile doldur",
                        is_recommended=False,
                        risk_level="medium",
                        reason="En sık değeri kullanmak bazı satırlarda yanlış bilgi üretebilir."
                    ),
                    _option(
                        "drop_missing_rows",
                        "Eksik satırları sil",
                        is_recommended=False,
                        risk_level="high",
                        reason="Satır silmek veri kaybı oluşturabilir."
                    ),
                ]
            else:
                col_suggestions["options"] = [
                    _option(
                        "fill_missing_unknown",
                        "'Bilinmiyor' olarak işaretle",
                        is_recommended=True,
                        risk_level="medium",
                        reason="Bu kategorik alanın eksiklerini en sık değerle doldurmak yerine 'Bilinmiyor' olarak işaretlemek daha temkinlidir."
                    ),
                    _option(
                        "fill_missing_mode",
                        "En sık değer ile doldur",
                        is_recommended=False,
                        risk_level="medium",
                        reason="Mod ile doldurma, gerçek değeri bilmediğimiz satırlarda yanlış bilgi üretebilir."
                    ),
                    _option(
                        "drop_missing_rows",
                        "Eksik satırları sil",
                        is_recommended=False,
                        risk_level="high",
                        reason="Satır silmek veri kaybı oluşturabilir."
                    ),
                ]

        # 5) Tarih kolonları
        elif detected_type == "datetime":
            col_suggestions["options"] = [
                _option(
                    "fill_missing_unknown",
                    "Boş tarihleri 'Bilinmiyor' olarak işaretle",
                    is_recommended=False,
                    risk_level="medium",
                    reason="Tarih alanlarını otomatik tahmin etmek yanıltıcı olabilir."
                ),
                _option(
                    "drop_missing_rows",
                    "Tarihi eksik satırları sil",
                    is_recommended=False,
                    risk_level="high",
                    reason="Tarih eksik diye satır silmek veri kaybına yol açabilir."
                ),
            ]

        # 6) Bilinmeyen tipler
        else:
            col_suggestions["options"] = [
                _option(
                    "fill_missing_unknown",
                    "Varsayılan olarak 'Bilinmiyor' yaz",
                    is_recommended=False,
                    risk_level="medium",
                    reason="Kolon tipi net olmadığı için otomatik işlem yapmak güvenli değildir."
                ),
                _option(
                    "drop_missing_rows",
                    "Eksik satırları sil",
                    is_recommended=False,
                    risk_level="high",
                    reason="Tipi bilinmeyen kolon nedeniyle satır silmek risklidir."
                ),
            ]

        suggestions.append(col_suggestions)

    return suggestions


from apps.profiling.services.advanced_profiler import run_advanced_profiling

def generate_dataset_quality_suggestions(session):
    df = read_current_dataframe(session.dataset)
    
    # Güvenli duplicate sayımı (Eğer listeden oluşan kolon varsa df.duplicated() patlar)
    try:
        dup_count = int(df.duplicated().sum())
    except Exception:
        dup_count = 0

    return {
        "missing_values": generate_missing_value_suggestions(session, df),
        "duplicates": {
            "count": dup_count,
            "suggestion": "drop_duplicate_rows" if dup_count > 0 else None,
        },
        "empty_columns": [
            {
                "column_name": column,
                "missing_ratio": float(df[column].isna().mean()),
                "suggestion": "exclude_column",
            }
            for column in df.columns
            if df[column].isna().mean() >= 0.95
        ],
        "advanced_warnings": run_advanced_profiling(session, df)
    }
