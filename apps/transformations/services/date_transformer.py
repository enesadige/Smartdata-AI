import pandas as pd
from apps.core.utils.dataframe_utils import safe_datetime_series


def parse_datetime(df, column_name):
    """
    Tarih kolonunu güvenli şekilde normalize eder.

    Önemli:
    - Orijinal kolon tamamen kaybolmasın diye sadece parse edilebilen satırları
      standart YYYY-MM-DD formatına çevirir.
    - Parse edilemeyen satırlarda eski değeri korur.
    """
    parsed = safe_datetime_series(df[column_name])
    original_values = df[column_name].copy()

    # Parse edilebilenleri string'e çevir
    df[column_name] = parsed.dt.strftime("%Y-%m-%d")

    # Parse edilemeyen yerlerde orijinal değeri geri koy.
    # Not: Pandas fillna yerine loc kullanmak daha kesin sonuç verir.
    mask = parsed.isna()
    df.loc[mask, column_name] = original_values.loc[mask]

    return df


def extract_date_parts(df, column_name):
    """
    Tarih kolonundan yıl/ay/gün kolonları üretir.

    Önemli:
    - Ana tarih kolonunu değiştirmez.
    - Parse edilemeyen satırlarda year/month/day boş kalır.
    """
    parsed = safe_datetime_series(df[column_name])

    df[f"{column_name}_year"] = parsed.dt.year
    df[f"{column_name}_month"] = parsed.dt.month
    df[f"{column_name}_day"] = parsed.dt.day

    return df


def apply_date_transformation(df: pd.DataFrame, column_name: str, op_type: str) -> pd.DataFrame:
    """
    Mevcut transformation_engine ile uyumluluk için wrapper.
    """
    if op_type == 'parse_datetime':
        return parse_datetime(df, column_name)
    elif op_type == 'extract_date_parts':
        return extract_date_parts(df, column_name)
    
    return df
