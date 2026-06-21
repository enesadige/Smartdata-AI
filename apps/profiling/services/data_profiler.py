import pandas as pd
from apps.datasets.models import AnalysisSession
from apps.profiling.models import ColumnProfile
from .file_reader import read_dataset_file
from .column_detector import detect_column_type


def _json_safe(value):
    if pd.isna(value):
        return None
    if hasattr(value, "item"):
        value = value.item()
    return str(value) if not isinstance(value, (str, int, float, bool, type(None))) else value


def profile_dataset(session: AnalysisSession):
    df = read_dataset_file(session.dataset)
    row_count = max(len(df), 1)
    
    ColumnProfile.objects.filter(analysis_session=session).delete()
    
    profiles = []
    for col in df.columns:
        series = df[col]
        detected_type, confidence = detect_column_type(series, col)
        
        missing_count = series.isnull().sum()
        unique_count = series.nunique()
        
        profile = ColumnProfile(
            dataset=session.dataset,
            analysis_session=session,
            column_name=col,
            detected_type=detected_type,
            confidence_score=confidence,
            missing_count=int(missing_count),
            missing_ratio=float(missing_count / row_count),
            unique_count=int(unique_count),
            unique_ratio=float(unique_count / row_count),
            sample_values=[_json_safe(v) for v in series.dropna().head(5).tolist()]
        )
        
        # Sayısal istatistikler
        if pd.api.types.is_numeric_dtype(series):
            profile.min_value = str(series.min())
            profile.max_value = str(series.max())
            profile.mean_value = float(series.mean()) if not pd.isna(series.mean()) else None
            profile.median_value = float(series.median()) if not pd.isna(series.median()) else None
            
        # Kategorik istatistikler
        if unique_count < 50:
            profile.top_values = [
                {"value": _json_safe(index), "count": int(value)}
                for index, value in series.value_counts(dropna=True).head(5).items()
            ]
            profile.mode_value = _json_safe(series.mode().iloc[0]) if not series.mode().empty else None
            
        profiles.append(profile)
    
    ColumnProfile.objects.bulk_create(profiles)
    
    session.status = 'profile_ready'
    session.save()
    return profiles
