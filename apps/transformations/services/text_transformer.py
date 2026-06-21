import pandas as pd

def apply_text_transformation(df: pd.DataFrame, column_name: str, op_type: str) -> pd.DataFrame:
    if op_type == 'strip_text':
        df[column_name] = df[column_name].astype(str).str.strip()
    elif op_type == 'normalize_case':
        # Türkçe karakterlere duyarlı büyük/küçük harf dönüşümü için basit yöntem
        df[column_name] = df[column_name].astype(str).str.lower().str.capitalize()
    elif op_type == 'standardize_categories':
        # Benzer isimdeki kategorileri birleştir (Örn: İstanbul, istanbul, ISTANBUL -> İstanbul)
        df[column_name] = df[column_name].astype(str).str.strip().str.title()
    
    return df
