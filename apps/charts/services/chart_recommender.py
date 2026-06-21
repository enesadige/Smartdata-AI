from apps.profiling.models import ColumnProfile
from apps.profiling.services.column_detector import looks_like_identifier_column

INCOME_EXPENSE_PRIMARY_METRICS = [
    "tutar",
]

INCOME_EXPENSE_SECONDARY_METRICS = [
    "net_tutar",
]

INCOME_EXPENSE_LOW_PRIORITY_METRICS = [
    "kdv_tutari",
    "kdv",
    "kdv_orani",
]

INCOME_EXPENSE_CATEGORY_PRIORITY = [
    "ana_kategori",
    "islem_tipi",
    "odeme_yontemi",
    "sube",
]

STOCK_PRIMARY_METRICS = [
    "mevcut_stok",
    "stok_degeri",
    "miktar",
]

STOCK_LOW_PRIORITY_METRICS = [
    "minimum_stok",
    "min_stok",
    "teslim_suresi_gun",
]

STOCK_CATEGORY_PRIORITY = [
    "urun_adi",
    "kategori",
    "depo",
    "hareket_tipi",
    "kritik_stok",
]

STOCK_LEVEL_KEYWORDS = [
    "mevcut_stok", "current_stock", "stock_on_hand",
    "stok_miktari", "stok_miktarı", "stok_adedi"
]

STOCK_MOVEMENT_KEYWORDS = [
    "miktar", "adet", "quantity", "hareket_miktari", "hareket_miktarı"
]

STOCK_VALUE_KEYWORDS = [
    "stok_degeri", "stok_değeri", "stock_value", "envanter_degeri",
    "envanter_değeri", "inventory_value"
]

STOCK_THRESHOLD_KEYWORDS = [
    "minimum_stok", "min_stok", "kritik_stok_limiti",
    "reorder_level", "stok_esigi", "stok_eşiği"
]

STOCK_CRITICAL_FLAG_KEYWORDS = [
    "kritik_stok", "stok_durumu", "critical_stock"
]


def column_name_matches(column_name, keywords):
    normalized = column_name.lower().strip()
    return any(keyword.lower() in normalized for keyword in keywords)

SALES_LINE_METRIC_KEYWORDS = (
    'net_tutar',
    'toplam_tutar',
    'satis_tutari',
    'satış_tutarı',
    'satis',
    'satış',
    'gelir',
    'ciro',
    'amount',
    'revenue',
    'total',
    'tutar',
)

SECONDARY_SALES_METRIC_KEYWORDS = (
    'birim_fiyat',
    'unit_price',
    'fiyat',
    'price',
    'maliyet',
    'cost',
    'indirim',
    'discount',
    'oran',
    'ratio',
    'margin',
)

NON_CHART_TEXT_KEYWORDS = (
    'not',
    'note',
    'aciklama',
    'açıklama',
    'yorum',
    'comment',
    'description',
    'desc',
    'memo',
    'remark',
    'detay',
    'detail',
)

MAX_AUTO_SUGGEST_MISSING_RATIO = 0.90
MIN_AUTO_SUGGEST_QUALITY_SCORE = 0.72
MAX_AUTO_SUGGESTIONS = 6

CATEGORY_RULES = {
    'sales': {
        'date': ('tarih', 'date', 'zaman', 'time'),
        'sales_amount': SALES_LINE_METRIC_KEYWORDS,
        'quantity': ('adet', 'quantity', 'qty', 'miktar', 'sayi', 'sayı'),
        'product': ('urun', 'ürün', 'product', 'sku', 'stok_kodu'),
        'category': ('kategori', 'category', 'grup', 'segment'),
        'channel': ('kanal', 'channel', 'platform', 'magaza', 'mağaza', 'store'),
        'payment': ('odeme', 'ödeme', 'payment', 'tahsilat'),
        'city': ('sehir', 'şehir', 'city', 'il', 'lokasyon'),
    },
    'stock': {
        'stock': ('stok', 'stock', 'envanter', 'inventory', 'miktar', 'adet', 'quantity'),
        'product': ('urun', 'ürün', 'product', 'sku', 'stok_kodu'),
        'category': ('kategori', 'category', 'grup'),
        'warehouse': ('depo', 'warehouse', 'magaza', 'mağaza', 'lokasyon'),
    },
    'income_expense': {
        'date': ('tarih', 'date', 'ay', 'month'),
        'amount': ('tutar', 'amount', 'gelir', 'gider', 'income', 'expense'),
        'income': ('gelir', 'income', 'revenue'),
        'expense': ('gider', 'expense', 'maliyet', 'cost'),
        'category': ('kategori', 'category', 'kalem', 'account', 'hesap'),
        'type': ('tip', 'type', 'tur', 'tür', 'islem_tipi', 'işlem_tipi'),
    },
    'customer': {
        'date': ('tarih', 'date', 'kayit', 'kayıt', 'created'),
        'city': ('sehir', 'şehir', 'city', 'il', 'lokasyon'),
        'segment': ('segment', 'kategori', 'category', 'tip', 'type'),
        'customer': ('musteri', 'müşteri', 'customer', 'client'),
    },
    'invoice': {
        'date': ('tarih', 'date', 'fatura_tarihi', 'invoice_date'),
        'amount': ('tutar', 'amount', 'toplam', 'total', 'kdv', 'tax'),
        'customer': ('musteri', 'müşteri', 'customer', 'client', 'cari'),
        'payment': ('odeme', 'ödeme', 'payment', 'tahsilat'),
        'status': ('durum', 'status', 'state'),
        'city': ('sehir', 'şehir', 'city', 'il'),
    },
}


def format_col_name(col):
    col_map = {
        "kdv_tutari": "KDV Tutarı",
        "toplam_tutar": "Toplam Ciro",
        "net_tutar": "Net Tutar",
        "urun_adi": "Ürün",
        "urun_kategorisi": "Ürün Kategorisi",
        "odeme_yontemi": "Ödeme Yöntemi",
        "kanal": "Satış Kanalı",
        "sube": "Şube",
        "tarih": "Tarih",
        "adet": "Adet",
        "birim_fiyat": "Birim Fiyat",
        "musteri_puani": "Müşteri Puanı",
        "teslimat_dakika": "Teslimat Süresi",
    }
    return col_map.get(col, col.replace("_", " ").title())


def get_time_chart_description(data_category):
    if data_category == "sales":
        return "Satış performansının zaman içindeki değişimini gösterir."
    if data_category == "income_expense":
        return "Gelir-gider hareketlerinin zaman içindeki değişimini gösterir."
    if data_category == "stock":
        return "Stok değerlerinin zaman içindeki değişimini gösterir."
    if data_category == "purchase":
        return "Alış ve tedarik hareketlerinin zaman içindeki değişimini gösterir."
    return "Sayısal değerlerin zaman içindeki değişimini gösterir."


def _normalized_name(column_name):
    return column_name.lower().replace(' ', '_').replace('-', '_')


def _is_sales_line_metric(profile):
    name = _normalized_name(profile.column_name)
    if any(keyword in name for keyword in SECONDARY_SALES_METRIC_KEYWORDS):
        return False
    return any(keyword in name for keyword in SALES_LINE_METRIC_KEYWORDS)


def _profile_type(profile):
    return profile.user_confirmed_type or profile.detected_type


def _is_identifier_profile(profile):
    return _profile_type(profile) == 'id' or looks_like_identifier_column(profile.column_name)


def _is_non_chart_text_profile(profile):
    name = _normalized_name(profile.column_name)
    if any(keyword in name for keyword in NON_CHART_TEXT_KEYWORDS):
        return True
    return _profile_type(profile) == 'text' and getattr(profile, 'unique_count', 0) > 30


def _is_too_sparse_profile(profile):
    return getattr(profile, 'missing_ratio', 0) >= MAX_AUTO_SUGGEST_MISSING_RATIO


def _is_low_information_profile(profile):
    """
    Kullanıcıya önerilmeyecek kadar az bilgi içeren kolonları tespit eder.
    (ID'ler, boş kolonlar, sabit değerli kolonlar, açıklamalar vb.)
    """
    if getattr(profile, 'exclude_from_analysis', False):
        return True

    # ID veya Kimlik belirteci olan kolonlar
    if _is_identifier_profile(profile):
        return True

    # Çok fazla boş değer içeren kolonlar
    if _is_too_sparse_profile(profile):
        return True

    # Sabit değerli kolonlar (Örn: Hepsi "TRY" olan para_birimi)
    unique_count = getattr(profile, 'unique_count', None)
    if unique_count is not None and unique_count <= 1:
        return True

    # Açıklama, not gibi serbest metin kolonları
    if _is_non_chart_text_profile(profile):
        return True

    return False


def _is_chartable_profile(profile):
    return not _is_low_information_profile(profile)


def _find_profile(profiles, keywords, allowed_types=None):
    allowed_types = set(allowed_types or [])
    for profile in profiles:
        if not _is_chartable_profile(profile):
            continue
        if allowed_types and _profile_type(profile) not in allowed_types:
            continue
        name = _normalized_name(profile.column_name)
        if any(keyword in name for keyword in keywords):
            return profile
    return None


def _find_profile_by_keywords(
    profiles,
    keywords,
    allowed_types=None,
    excluded_keywords=None,
):
    allowed_types = allowed_types or []
    excluded_keywords = excluded_keywords or []

    candidates = []

    for profile in profiles:
        col_name = str(profile.column_name or "").lower()
        detected_type = _profile_type(profile)

        if allowed_types and detected_type not in allowed_types:
            continue

        if any(excluded in col_name for excluded in excluded_keywords):
            continue

        score = 0

        for keyword in keywords:
            keyword = keyword.lower()

            if col_name == keyword:
                score = max(score, 100)
            elif keyword in col_name:
                score = max(score, 80)

        if score > 0:
            candidates.append((score, profile))

    if not candidates:
        return None

    candidates.sort(key=lambda item: item[0], reverse=True)
    return candidates[0][1]


def _suggestion(chart_type, title, x_profile, y_profile, aggregation, quality_score, reason):
    return {
        "chart_type": chart_type,
        "title": title,
        "x_column": x_profile.column_name if hasattr(x_profile, "column_name") else x_profile,
        "y_column": "adet" if aggregation == "count" else (
            y_profile.column_name if hasattr(y_profile, "column_name") else y_profile
        ),
        "aggregation": aggregation,
        "quality_score": quality_score,
        "reason": reason,
    }


def _category_alignment_bonus(category, suggestion):
    if not category or category == 'unknown':
        return 0
    category_titles = {
        'sales': ('satış', 'gelir', 'ödeme', 'ürün', 'şehir'),
        'stock': ('stok', 'depo', 'ürün', 'kategori'),
        'income_expense': ('gelir', 'gider', 'tutar', 'işlem'),
        'customer': ('müşteri', 'segment', 'şehir'),
        'invoice': ('fatura', 'ödeme', 'müşteri', 'şehir'),
    }
    title = suggestion['title'].lower()
    if any(keyword in title for keyword in category_titles.get(category, ())):
        return 0.08
    return 0


def _profile_quality(profile):
    if not profile or not _is_chartable_profile(profile):
        return 0

    score = 0.75
    score -= min(getattr(profile, 'missing_ratio', 0), 1) * 0.35
    profile_type = _profile_type(profile)
    if profile_type in {'numeric', 'money', 'datetime', 'categorical', 'boolean'}:
        score += 0.12
    elif profile_type == 'text':
        score -= 0.15

    unique_count = getattr(profile, 'unique_count', 0) or 0
    if profile_type in {'categorical', 'boolean'} and unique_count and unique_count <= 20:
        score += 0.08
    if profile_type == 'text' and unique_count > 30:
        score -= 0.25

    return max(0, min(score, 1))


def _metric_quality(profile, category):
    score = _profile_quality(profile)
    if not profile:
        return 0
    if category == 'sales':
        if _is_sales_line_metric(profile):
            score += 0.12
        if any(keyword in _normalized_name(profile.column_name) for keyword in SECONDARY_SALES_METRIC_KEYWORDS):
            score -= 0.18
    return max(0, min(score, 1))


def _score_suggestion(suggestion, profiles_by_name, category):
    x_profile = profiles_by_name.get(suggestion['x_column'])
    y_profile = profiles_by_name.get(suggestion['y_column'])
    x_score = _profile_quality(x_profile)
    y_score = _metric_quality(y_profile, category)
    base_score = suggestion.get('quality_score', 0.5)

    score = (base_score * 0.45) + (x_score * 0.25) + (y_score * 0.25)
    score += _category_alignment_bonus(category, suggestion)

    if suggestion['chart_type'] == 'line' and _profile_type(x_profile) != 'datetime':
        score -= 0.3
    if suggestion['aggregation'] != 'count' and _profile_type(y_profile) not in {'numeric', 'money'}:
        score -= 0.25
    if suggestion['aggregation'] == 'count':
        score += 0.04

    return round(max(0, min(score, 1)), 3)


def _build_category_suggestions(category, profiles):
    rules = CATEGORY_RULES.get(category)
    if not rules:
        return []

    suggestions = []
    date_col = _find_profile(profiles, rules.get('date', ()), ['datetime'])

    if category == 'sales':
        sales_amount = _find_profile_by_keywords(profiles, rules['sales_amount'], ['numeric', 'money'])
        quantity = _find_profile_by_keywords(profiles, rules['quantity'], ['numeric', 'money'])
        product = _find_profile_by_keywords(profiles, rules['product'], ['categorical', 'text'], excluded_keywords=['kategori', 'category'])
        category_col = _find_profile_by_keywords(profiles, rules['category'], ['categorical', 'text'])
        channel = _find_profile_by_keywords(profiles, rules['channel'], ['categorical', 'text'])
        payment = _find_profile_by_keywords(profiles, rules['payment'], ['categorical', 'text', 'boolean'])
        city = _find_profile_by_keywords(profiles, rules['city'], ['categorical', 'text'])

        if date_col and sales_amount:
            suggestions.append(_suggestion('line', 'Aylara Göre Toplam Ciro', date_col, sales_amount, 'sum', 0.98, 'Satış verisinde ana zaman grafiği toplam satışın aylık değişimidir.'))
        elif date_col and quantity:
            suggestions.append(_suggestion('line', 'Aylara Göre Satış Adedi', date_col, quantity, 'sum', 0.98, 'Zaman içindeki satış adetlerinin değişimini gösterir.'))
            
        if product and quantity:
            suggestions.append(_suggestion('bar', 'Ürünlere Göre Satış Adedi', product, quantity, 'sum', 0.95, 'Hangi ürünlerin daha çok satıldığını gösterir.'))
            
        if category_col and sales_amount:
            suggestions.append(_suggestion('bar', 'Kategoriye Göre Toplam Ciro', category_col, sales_amount, 'sum', 0.94, 'Kategorilerin toplam gelire katkısını gösterir.'))
        elif category_col and quantity:
            suggestions.append(_suggestion('bar', 'Kategoriye Göre Satış Adedi', category_col, quantity, 'sum', 0.94, 'Kategorilerin satış adetlerini gösterir.'))
            
        if channel and sales_amount:
            suggestions.append(_suggestion('bar', 'Satış Kanalına Göre Ciro', channel, sales_amount, 'sum', 0.93, 'Satış kanallarının gelir performansını karşılaştırır.'))
        elif channel and quantity:
            suggestions.append(_suggestion('bar', 'Satış Kanalına Göre Satış Adedi', channel, quantity, 'sum', 0.93, 'Satış kanallarının satış adetlerini karşılaştırır.'))
            
        if payment:
            suggestions.append(_suggestion('pie', 'Ödeme Tipine Göre Dağılım', payment, payment, 'count', 0.90, 'Ödeme yöntemlerinin kullanım oranını gösterir.'))
            
        if city and sales_amount:
            suggestions.append(_suggestion('bar', 'Şehre Göre Ciro', city, sales_amount, 'sum', 0.89, 'Şehir bazında satış performansını gösterir.'))
        elif city and quantity:
            suggestions.append(_suggestion('bar', 'Şehre Göre Satış Adedi', city, quantity, 'sum', 0.89, 'Şehir bazında satış adetlerini gösterir.'))

    elif category == 'stock':
        product = _find_profile(profiles, rules['product'], ['categorical', 'text'])
        category_col = _find_profile(profiles, rules['category'], ['categorical', 'text'])
        warehouse = _find_profile(profiles, rules['warehouse'], ['categorical', 'text'])

        date_col = _find_profile_by_keywords(
            profiles,
            ["tarih", "date", "islem_tarihi", "işlem_tarihi", "hareket_tarihi"],
            ["datetime"]
        )

        current_stock = _find_profile_by_keywords(
            profiles,
            STOCK_LEVEL_KEYWORDS,
            ["numeric", "money"]
        )

        movement_qty = _find_profile_by_keywords(
            profiles,
            STOCK_MOVEMENT_KEYWORDS,
            ["numeric", "money"],
            excluded_keywords=STOCK_THRESHOLD_KEYWORDS + STOCK_VALUE_KEYWORDS
        )

        stock_value = _find_profile_by_keywords(
            profiles,
            STOCK_VALUE_KEYWORDS,
            ["numeric", "money"]
        )

        critical_flag = _find_profile_by_keywords(
            profiles,
            STOCK_CRITICAL_FLAG_KEYWORDS,
            ["categorical", "boolean", "text"]
        )

        # 1. Ürünlere göre mevcut stok
        if product and current_stock:
            suggestions.append(
                _suggestion(
                    "bar",
                    "Ürünlere Göre Mevcut Stok",
                    product,
                    current_stock,
                    "max",
                    0.98,
                    "Her ürünün mevcut stok seviyesini karşılaştırır. Aynı ürün birden fazla satırda geçiyorsa en yüksek mevcut stok değeri dikkate alınır."
                )
            )

        # 2. Kategoriye göre mevcut stok
        if category_col and current_stock:
            suggestions.append(
                _suggestion(
                    "bar",
                    "Kategoriye Göre Mevcut Stok",
                    category_col,
                    current_stock,
                    "sum",
                    0.95,
                    "Kategoriler bazında mevcut stok seviyelerini karşılaştırır."
                )
            )

        # 3. Depoya göre mevcut stok
        if warehouse and current_stock:
            suggestions.append(
                _suggestion(
                    "bar",
                    "Depoya Göre Mevcut Stok",
                    warehouse,
                    current_stock,
                    "sum",
                    0.94,
                    "Depolar arasında mevcut stok dağılımını gösterir."
                )
            )

        # 4. Hareket tipine göre miktar
        movement_type = _find_profile_by_keywords(
            profiles,
            ["hareket_tipi", "islem_tipi", "işlem_tipi", "hareket_turu", "hareket_türü"],
            ["categorical", "text"]
        )

        if movement_type and movement_qty:
            suggestions.append(
                _suggestion(
                    "bar",
                    "Hareket Tipine Göre Stok Hareket Miktarı",
                    movement_type,
                    movement_qty,
                    "sum",
                    0.93,
                    "Giriş, çıkış, iade veya transfer gibi stok hareketlerinin toplam miktarını gösterir."
                )
            )

        # 5. Zaman içinde stok değeri
        if date_col and stock_value:
            suggestions.append(
                _suggestion(
                    "line",
                    "Zaman İçinde Stok Değeri",
                    date_col,
                    stock_value,
                    "sum",
                    0.92,
                    "Stok değerinin zaman içindeki değişimini gösterir."
                )
            )

        # 6. Kritik stok dağılımı
        if critical_flag:
            suggestions.append(
                _suggestion(
                    "bar",
                    "Kritik Stok Dağılımı",
                    critical_flag,
                    critical_flag,
                    "count",
                    0.72,
                    "Kritik stokta olan ve olmayan kayıtların dağılımını gösterir."
                )
            )

        # 7. Eğer mevcut_stok yoksa ama hareket miktarı varsa yanlış başlık verme
        if product and movement_qty and not current_stock:
            suggestions.append(
                _suggestion(
                    "bar",
                    "Ürünlere Göre Stok Hareket Miktarı",
                    product,
                    movement_qty,
                    "sum",
                    0.84,
                    "Ürün bazında giriş/çıkış gibi stok hareket miktarlarını gösterir. Bu grafik mevcut stok seviyesi değil, hareket toplamıdır."
                )
            )

        if category_col and movement_qty and not current_stock:
            suggestions.append(
                _suggestion(
                    "bar",
                    "Kategoriye Göre Stok Hareket Miktarı",
                    category_col,
                    movement_qty,
                    "sum",
                    0.82,
                    "Kategori bazında stok hareket miktarlarını gösterir. Bu grafik mevcut stok seviyesi değil, hareket toplamıdır."
                )
            )

    elif category == 'income_expense':
        amount = _find_profile(profiles, rules['amount'], ['numeric', 'money'])
        income = _find_profile(profiles, rules['income'], ['numeric', 'money'])
        expense = _find_profile(profiles, rules['expense'], ['numeric', 'money'])
        category_col = _find_profile(profiles, rules['category'], ['categorical', 'text'])
        type_col = _find_profile(profiles, rules['type'], ['categorical', 'text'])

        if date_col and amount:
            suggestions.append(_suggestion('line', 'Aylara Göre Gelir-Gider Tutarı', date_col, amount, 'sum', 0.95, 'Gelir-gider hareketlerinin aylık seyrini gösterir.'))
        if date_col and income:
            suggestions.append(_suggestion('line', 'Aylara Göre Gelir', date_col, income, 'sum', 0.94, 'Gelirin aylık değişimini gösterir.'))
        if date_col and expense:
            suggestions.append(_suggestion('line', 'Aylara Göre Gider', date_col, expense, 'sum', 0.93, 'Giderlerin aylık değişimini gösterir.'))
        if category_col and amount:
            suggestions.append(_suggestion('bar', 'Kategoriye Göre Tutar', category_col, amount, 'sum', 0.91, 'Gelir-gider kalemlerini kategori bazında karşılaştırır.'))
        if type_col and amount:
            suggestions.append(_suggestion('pie', 'İşlem Tipine Göre Dağılım', type_col, amount, 'sum', 0.88, 'Gelir ve gider tiplerinin toplam içindeki payını gösterir.'))

    elif category == 'customer':
        city = _find_profile(profiles, rules['city'], ['categorical', 'text'])
        segment = _find_profile(profiles, rules['segment'], ['categorical', 'text'])
        customer = _find_profile(profiles, rules['customer'], ['categorical', 'text', 'id'])

        if city:
            suggestions.append(_suggestion('bar', 'Şehre Göre Müşteri Sayısı', city, city, 'count', 0.94, 'Müşterilerin şehir bazındaki dağılımını gösterir.'))
        if segment:
            suggestions.append(_suggestion('pie', 'Müşteri Segment Dağılımı', segment, segment, 'count', 0.92, 'Müşteri segmentlerinin oranını gösterir.'))
        if date_col and customer:
            suggestions.append(_suggestion('line', 'Aylara Göre Yeni Müşteri', date_col, customer, 'count', 0.90, 'Müşteri kayıtlarının aylık değişimini gösterir.'))

    elif category == 'invoice':
        amount = _find_profile(profiles, rules['amount'], ['numeric', 'money'])
        customer = _find_profile(profiles, rules['customer'], ['categorical', 'text'])
        payment = _find_profile(profiles, rules['payment'], ['categorical', 'text'])
        status = _find_profile(profiles, rules['status'], ['categorical', 'text', 'boolean'])
        city = _find_profile(profiles, rules['city'], ['categorical', 'text'])

        if date_col and amount:
            suggestions.append(_suggestion('line', 'Aylara Göre Fatura Tutarı', date_col, amount, 'sum', 0.95, 'Fatura toplamlarının aylık değişimini gösterir.'))
        if customer and amount:
            suggestions.append(_suggestion('bar', 'Müşteriye Göre Fatura Tutarı', customer, amount, 'sum', 0.93, 'Müşteri bazında toplam fatura tutarını gösterir.'))
        if payment:
            suggestions.append(_suggestion('pie', 'Ödeme Tipine Göre Fatura Dağılımı', payment, payment, 'count', 0.90, 'Faturaların ödeme tiplerine göre dağılımını gösterir.'))
        if status:
            suggestions.append(_suggestion('pie', 'Fatura Durum Dağılımı', status, status, 'count', 0.89, 'Fatura durumlarının oranını gösterir.'))
        if city and amount:
            suggestions.append(_suggestion('bar', 'Şehre Göre Fatura Tutarı', city, amount, 'sum', 0.88, 'Şehir bazında fatura toplamlarını gösterir.'))

    return suggestions


def _dedupe_score_filter_and_limit(suggestions, profiles, category):
    profiles_by_name = {profile.column_name: profile for profile in profiles}

    for suggestion in suggestions:
        suggestion['quality_score'] = _score_suggestion(
            suggestion,
            profiles_by_name,
            category
        )

    suggestions = [
        suggestion
        for suggestion in suggestions
        if suggestion['quality_score'] >= MIN_AUTO_SUGGEST_QUALITY_SCORE
    ]

    suggestions.sort(key=lambda x: x.get('quality_score', 0), reverse=True)

    seen_titles = set()
    seen_chart_keys = set()
    final_suggestions = []

    for suggestion in suggestions:
        title_key = suggestion.get('title', '').strip().lower()

        chart_key = (
            suggestion.get('chart_type'),
            suggestion.get('x_column'),
            suggestion.get('y_column'),
            suggestion.get('aggregation'),
        )

        # Aynı başlıklı öneriyi atla
        if title_key in seen_titles:
            continue

        # Başlık farklı olsa bile aynı grafikse atla
        if chart_key in seen_chart_keys:
            continue

        seen_titles.add(title_key)
        seen_chart_keys.add(chart_key)

        final_suggestions.append(suggestion)

        if len(final_suggestions) >= MAX_AUTO_SUGGESTIONS:
            break

    return final_suggestions


def generate_chart_suggestions(session):
    profiles = list(ColumnProfile.objects.filter(analysis_session=session, exclude_from_analysis=False))
    
    def col_type(profile):
        return _profile_type(profile)

    category = getattr(session.dataset, 'data_category', None)

    is_sales_dataset = category == 'sales'
    is_income_expense_dataset = category == 'income_expense'
    is_stock_dataset = category == 'stock'

    chartable_profiles = [p for p in profiles if _is_chartable_profile(p)]

    numeric_cols = [p for p in chartable_profiles if col_type(p) in ['numeric', 'money']]
    date_cols = [p for p in chartable_profiles if col_type(p) == 'datetime']

    if is_sales_dataset:
        line_numeric_cols = [
            p for p in numeric_cols
            if _is_sales_line_metric(p)
        ]

    elif is_income_expense_dataset:
        primary_line_cols = [
            p for p in numeric_cols
            if p.column_name in INCOME_EXPENSE_PRIMARY_METRICS
        ]

        secondary_line_cols = [
            p for p in numeric_cols
            if p.column_name in INCOME_EXPENSE_SECONDARY_METRICS
        ]

        # Önce tutar, sonra net_tutar. KDV gibi kolonlar ilk otomatik line önerilere girmesin.
        line_numeric_cols = primary_line_cols + secondary_line_cols

        # Eğer veri farklı isimlendirilmişse fallback olarak ilk 2 numeric kolonu kullan.
        if not line_numeric_cols:
            line_numeric_cols = numeric_cols[:2]

    elif is_stock_dataset:
        primary_line_cols = [
            p for p in numeric_cols
            if p.column_name in ["stok_degeri", "miktar"]
        ]

        # minimum_stok gibi eşik/değer kolonları zaman grafiğine girmesin.
        line_numeric_cols = primary_line_cols

        if not line_numeric_cols:
            line_numeric_cols = [
                p for p in numeric_cols
                if p.column_name not in STOCK_LOW_PRIORITY_METRICS
            ][:2]

    else:
        line_numeric_cols = numeric_cols

    cat_cols = [
        p for p in chartable_profiles
        if col_type(p) in ['categorical', 'text', 'boolean']
        and p.unique_count <= 30
    ]
    
    suggestions = _build_category_suggestions(category, chartable_profiles)

    # 1. Zaman Serisi Önerisi (Tarih + Sayısal)
    for d_col in date_cols:
        d_name_fmt = format_col_name(d_col.column_name)
        for n_col in line_numeric_cols:
            n_name_fmt = format_col_name(n_col.column_name)
            suggestions.append({
                "chart_type": "line",
                "title": f"Zaman İçinde {n_name_fmt}",
                "x_column": d_col.column_name,
                "y_column": n_col.column_name,
                "aggregation": "sum",
                "quality_score": 0.9,
                "reason": get_time_chart_description(category)
            })
            
        # Eğer sayısal kolon yoksa, zamana göre kayıt sayısını (count) göster
        if not line_numeric_cols:
            suggestions.append({
                "chart_type": "line",
                "title": f"Zamana Göre Kayıt Sayısı ({d_name_fmt})",
                "x_column": d_col.column_name,
                "y_column": "adet",
                "aggregation": "count",
                "quality_score": 0.8,
                "reason": "Zaman içindeki yoğunluğu görmek için idealdir."
            })

    # 2. Kategorik Dağılım
    for c_col in cat_cols:
        c_name_fmt = format_col_name(c_col.column_name)
        # Kategorik + Sayısal
        for n_col in numeric_cols:
            n_name_fmt = format_col_name(n_col.column_name)
            suggestions.append({
                "chart_type": "bar",
                "title": f"{c_name_fmt} Bazında {n_name_fmt}",
                "x_column": c_col.column_name,
                "y_column": n_col.column_name,
                "aggregation": "sum",
                "quality_score": 0.8,
                "reason": f"{c_name_fmt} kategorilerine göre {n_name_fmt} toplamını gösterir."
            })

        # Sayısal yoksa veya her halükarda kategorik count
        if c_col.unique_count and c_col.unique_count <= 20:
            suggestions.append({
                "chart_type": "bar",
                "title": f"{c_name_fmt} Dağılımı (Adet)",
                "x_column": c_col.column_name,
                "y_column": "adet",
                "aggregation": "count",
                "quality_score": 0.7,
                "reason": "Her kategoriden kaç adet kayıt olduğunu gösterir."
            })
            
            if c_col.unique_count <= 10:
                suggestions.append({
                    "chart_type": "pie",
                    "title": f"{c_name_fmt} Yüzdesi",
                    "x_column": c_col.column_name,
                    "y_column": "adet",
                    "aggregation": "count",
                    "quality_score": 0.7,
                    "reason": "Kategorilerin veri seti içindeki oransal dağılımını gösterir."
                })

    return _dedupe_score_filter_and_limit(suggestions, chartable_profiles, category)
