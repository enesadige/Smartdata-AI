import pandas as pd
import numpy as np
from apps.datasets.models import AnalysisSession
from apps.transformations.models import TransformationOperation
from .text_transformer import apply_text_transformation
from .date_transformer import apply_date_transformation
from apps.core.services.dataframe_store import read_current_dataframe, save_dataframe_as_cleaned_file

def apply_transformation_operation(session: AnalysisSession, operation_type: str, column_name: str, params: dict = None):
    dataset = session.dataset
    params = params or {}
    df = read_current_dataframe(dataset)

    before_summary = {"rows": len(df), "cols": len(df.columns)}

    if column_name not in df.columns:
        raise ValueError(f"Kolon bulunamadı: {column_name}")

    if operation_type in ['strip_text', 'normalize_case', 'standardize_categories']:
        df = apply_text_transformation(df, column_name, operation_type)
    elif operation_type in ['parse_datetime', 'extract_date_parts']:
        df = apply_date_transformation(df, column_name, operation_type)
    elif operation_type == 'parse_money' or operation_type == 'convert_numeric':
        # Güvenli numeric conversion: Harfleri, boşlukları ve sembolleri temizle
        import re
        def clean_number(val):
            if pd.isna(val): return val
            val = str(val).strip()
            # TL, USD, ₺, $, vb. harf ve sembolleri sil
            val = re.sub(r'[^\d\,\.\-]', '', val)
            if not val: return np.nan
            
            # Eğer hem nokta hem virgül varsa (Örn: 1.200,50 veya 1,200.50)
            if '.' in val and ',' in val:
                last_dot = val.rfind('.')
                last_comma = val.rfind(',')
                if last_comma > last_dot: # 1.200,50 (TR format)
                    val = val.replace('.', '').replace(',', '.')
                else: # 1,200.50 (US format)
                    val = val.replace(',', '')
            else:
                # Sadece virgül varsa ve sonrasında 1 veya 2 rakam varsa muhtemelen ondalık (Örn: 1500,50)
                if ',' in val:
                    parts = val.split(',')
                    if len(parts[-1]) <= 2:
                        val = val.replace(',', '.')
                    else:
                        val = val.replace(',', '')
            return val
            
        df[column_name] = df[column_name].apply(clean_number)
        df[column_name] = pd.to_numeric(df[column_name], errors='coerce')
    elif operation_type == 'rename_column':
        new_name = params.get('new_name')
        if new_name:
            df = df.rename(columns={column_name: new_name})
    else:
        raise ValueError(f"Desteklenmeyen dönüşüm işlemi: {operation_type}")

    after_summary = {"rows": len(df), "cols": len(df.columns)}
    save_dataframe_as_cleaned_file(dataset, df)

    TransformationOperation.objects.create(
        analysis_session=session,
        operation_type=operation_type,
        column_name=column_name,
        parameters=params,
        before_summary=before_summary,
        after_summary=after_summary
    )

    session.status = 'transforming'
    session.current_step = 'transformation_applied'
    session.save(update_fields=['status', 'current_step', 'updated_at'])

    return after_summary
