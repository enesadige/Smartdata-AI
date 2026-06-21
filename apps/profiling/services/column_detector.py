import pandas as pd
import re
from apps.core.utils.dataframe_utils import safe_numeric_series

ID_NAME_PATTERNS = [
    'uuid',
    'satis_id',
    'satış_id',
    'urun_kodu',
    'ürün_kodu',
    'fatura_no',
    'musteri_id',
    'müşteri_id',
]
ID_NAME_TOKENS = {'id', 'no', 'kod', 'code', 'uuid', 'pk', 'tc'}


def _normalized_name(column_name: str) -> str:
    return column_name.lower().replace(' ', '_').replace('-', '_')


def looks_like_identifier_column(column_name: str) -> bool:
    name = _normalized_name(column_name)
    tokens = [token for token in re.split(r'[_\W]+', name) if token]
    if any(pattern in name for pattern in ID_NAME_PATTERNS):
        return True
    return any(token in ID_NAME_TOKENS for token in tokens)


def detect_column_type(series: pd.Series, column_name: str) -> tuple[str, float]:
    name = _normalized_name(column_name)
    clean_series = series.dropna()
    total_count = len(series)
    non_empty_count = len(clean_series)

    if total_count == 0 or non_empty_count == 0:
        return 'unknown', 0.2

    if looks_like_identifier_column(column_name):
        unique_ratio = series.nunique() / max(non_empty_count, 1)
        confidence = 0.95 if unique_ratio > 0.8 else 0.85
        return 'id', confidence
    
    is_numeric = pd.api.types.is_numeric_dtype(series)
    
    # 1. Tarih Kontrolü
    if 'tarih' in name or 'date' in name or 'time' in name:
        try:
            parsed = pd.to_datetime(clean_series.head(100), errors='coerce', format='mixed')
            if parsed.notna().mean() > 0.8:
                return 'datetime', 0.9
        except Exception:
            pass

    if not is_numeric:
        try:
            # Sadece string objelerse datetime parse etmeye çalış, sayılar unix timestamp olarak yanlış parse edilebilir
            parsed = pd.to_datetime(clean_series.astype(str).head(100), errors='coerce')
            # Sadece saf sayılardan oluşan stringleri tarih yapmayı engelle (Örn: "1", "2")
            if parsed.notna().mean() > 0.9 and non_empty_count >= 3:
                # Stringlerin içinde "-" veya "/" veya "." varsa tarih olma ihtimali yüksektir.
                has_date_chars = clean_series.astype(str).str.contains(r'[-/:\\.]').mean() > 0.5
                if has_date_chars:
                    return 'datetime', 0.9
        except Exception:
            pass

    # 2. ID / Kod Kontrolü
    id_patterns = ['fatura']
    if any(p in name for p in id_patterns):
        if series.nunique() / max(total_count, 1) > 0.9:
            return 'id', 0.85

    # 2.5. Oran / Yüzde Kontrolü
    rate_patterns = [
        '_orani', '_oran', 'oran', 'rate', 'percentage', 'percent', 'yuzde', 'yüzde'
    ]
    if any(p in name for p in rate_patterns):
        try:
            test_series = safe_numeric_series(clean_series.head(100))
            if test_series.notna().mean() > 0.7:
                return 'numeric', 0.95
        except Exception:
            pass
        if is_numeric:
            return 'numeric', 0.95

    # 3. Para / Tutar Kontrolü (Genişletilmiş keyword listesi)
    money_patterns = [
        'fiyat', 'tutar', 'price', 'amount', 'maliyet', 'gelir', 'gider',
        'birim_fiyat', 'toplam_tutar', 'cost', 'total', 'revenue', 'expense',
        'ucret', 'ücret', 'maas', 'maaş', 'odeme', 'ödeme', 'ciro', 'kar',
        'brut', 'net', 'kdv', 'vergi', 'tax', 'fee', 'salary', 'wage',
        '₺', '$', '€',
    ]
    if any(p in name for p in money_patterns):
        # safe_numeric_series ile gerçekten sayıya çevrilebilir mi test et
        try:
            test_series = safe_numeric_series(clean_series.head(100))
            if test_series.notna().mean() > 0.7:
                return 'money', 0.9
        except Exception:
            pass
        # Fallback: eski yöntem
        if is_numeric:
            return 'money', 0.85

    # 4. Sayısal kolon adı ipuçları (adet, yaş, miktar vb.)
    numeric_name_patterns = [
        'adet', 'quantity', 'qty', 'miktar', 'yas', 'yaş', 'age', 'sayi', 'sayı',
        'count', 'number', 'num', 'stok', 'stock', 'puan', 'score', 'rating',
        'sira', 'sıra', 'rank', 'boy', 'kilo', 'weight', 'height',
    ]
    if any(p in name for p in numeric_name_patterns):
        if is_numeric:
            return 'numeric', 0.9
        # String ama sayıya çevrilebilir mi?
        try:
            test_series = safe_numeric_series(clean_series.head(100))
            if test_series.notna().mean() > 0.8:
                return 'numeric', 0.85
        except Exception:
            pass

    # 5. Genel Sayısal Kontrol
    if is_numeric:
        # Boolean check inside numeric
        if clean_series.isin([0, 1]).all() and series.nunique() <= 2:
            return 'boolean', 0.8
        return 'numeric', 0.8

    # String ama sayıya çevrilebilir mi? (safe_numeric_series ile test)
    try:
        test_series = safe_numeric_series(clean_series.head(100))
        numeric_ratio = test_series.notna().mean()
        if numeric_ratio > 0.9:
            return 'numeric', 0.75
    except Exception:
        numeric_ratio = pd.to_numeric(clean_series.astype(str).str.replace(',', '.', regex=False), errors='coerce').notna().mean()
        if numeric_ratio > 0.9:
            return 'numeric', 0.75

    # 6. Kategorik Kontrol
    if series.nunique() < 20 or (series.nunique() / max(total_count, 1) < 0.05):
        return 'categorical', 0.7

    # 7. Boolean (Metin tabanlı)
    if clean_series.astype(str).str.lower().isin(['evet', 'hayır', 'true', 'false', 'e', 'h', 'y', 'n']).all():
        return 'boolean', 0.9

    # 8. Varsayılan Metin
    return 'text', 0.5
