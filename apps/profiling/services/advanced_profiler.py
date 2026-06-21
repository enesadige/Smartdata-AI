import pandas as pd
import numpy as np
from apps.profiling.models import ColumnProfile

def run_advanced_profiling(session, df):
    """
    Sayısal ve kategorik veriler üzerinde outlier, düşük varyans ve korelasyon analizi yapar.
    Sadece "uyarı" (warning) formatında kullanıcıya sunulmak üzere string mesajlar döner.
    """
    warnings = []
    
    profiles = ColumnProfile.objects.filter(analysis_session=session, exclude_from_analysis=False)
    numeric_cols = [p.column_name for p in profiles if (p.user_confirmed_type or p.detected_type) in ['numeric', 'money'] and p.column_name in df.columns]
    
    # 1. Düşük Varyans Tespiti (Tek Değerli Kolonlar)
    for p in profiles:
        if p.column_name not in df.columns:
            continue
        unique_count = df[p.column_name].nunique()
        if unique_count == 1 and len(df) > 1:
            warnings.append({
                "type": "low_variance",
                "column": p.column_name,
                "message": f"'{p.column_name}' kolonundaki tüm değerler birbiriyle aynı. Bu kolonu analiz dışı bırakabilirsiniz."
            })
            
    # 2. Outlier (Aykırı Değer) Tespiti (IQR Metodu)
    for col in numeric_cols:
        series = pd.to_numeric(df[col], errors='coerce').dropna()
        if len(series) < 10:  # Çok az veri varsa outlier arama
            continue
            
        q1 = series.quantile(0.25)
        q3 = series.quantile(0.75)
        iqr = q3 - q1
        
        if iqr == 0:
            continue
            
        lower_bound = q1 - 1.5 * iqr
        upper_bound = q3 + 1.5 * iqr
        
        outliers = series[(series < lower_bound) | (series > upper_bound)]
        if len(outliers) > 0:
            pct = (len(outliers) / len(series)) * 100
            if pct < 15: # Verinin %15'inden fazlası outliersa muhtemelen dağılım öyledir, uyarma.
                warnings.append({
                    "type": "outlier",
                    "column": col,
                    "message": f"'{col}' kolonunda normalden çok farklı (aykırı) {len(outliers)} adet değer bulundu. Bu değerler gerçek dışı hatalı girişler olabilir."
                })

    # 3. Basit Korelasyon (Sayısal kolonlar arası)
    if len(numeric_cols) >= 2:
        num_df = df[numeric_cols].apply(pd.to_numeric, errors='coerce')
        corr_matrix = num_df.corr(method='pearson', numeric_only=True)
        
        # Üst üçgeni alıp yüksek korelasyonları bulalım
        for i in range(len(corr_matrix.columns)):
            for j in range(i+1, len(corr_matrix.columns)):
                col1 = corr_matrix.columns[i]
                col2 = corr_matrix.columns[j]
                val = corr_matrix.iloc[i, j]
                
                if pd.notnull(val) and abs(val) > 0.85:
                    warnings.append({
                        "type": "correlation",
                        "column": f"{col1} & {col2}",
                        "message": f"'{col1}' ve '{col2}' kolonları birbiriyle çok benzer hareket ediyor (Yüksek korelasyon). Analizlerde birbirlerinin yerine kullanılabilirler."
                    })
                    
    return warnings
