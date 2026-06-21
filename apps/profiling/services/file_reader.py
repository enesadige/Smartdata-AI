import pandas as pd
from apps.datasets.models import Dataset

CSV_ENCODINGS = ('utf-8', 'utf-8-sig', 'cp1254', 'latin-1')


def read_uploaded_file(file_obj, file_type: str) -> pd.DataFrame:
    if file_type == 'csv':
        last_error = None
        for encoding in CSV_ENCODINGS:
            try:
                file_obj.seek(0)
                return pd.read_csv(file_obj, encoding=encoding)
            except Exception as exc:
                last_error = exc
        raise ValueError(f"CSV dosyası okunamadı: {last_error}")

    if file_type in ['xlsx', 'xls']:
        file_obj.seek(0)
        return pd.read_excel(file_obj)

    raise ValueError(f"Desteklenmeyen dosya türü: {file_type}")


def read_dataset_file(dataset: Dataset) -> pd.DataFrame:
    if not dataset.original_file:
        raise ValueError("Dataset için orijinal dosya bulunamadı.")

    file_path = dataset.original_file.path
    file_type = dataset.file_type

    if file_type == 'csv':
        last_error = None
        for encoding in CSV_ENCODINGS:
            try:
                return pd.read_csv(file_path, encoding=encoding)
            except Exception as exc:
                last_error = exc
                continue
        raise ValueError(f"CSV dosyası okunamadı: {last_error}")
    elif file_type in ['xlsx', 'xls']:
        return pd.read_excel(file_path)
    else:
        raise ValueError(f"Desteklenmeyen dosya türü: {file_type}")
