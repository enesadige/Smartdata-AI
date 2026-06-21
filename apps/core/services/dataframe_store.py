import os

import pandas as pd
from django.core.files.base import ContentFile

from apps.profiling.services.file_reader import read_dataset_file


def read_current_dataframe(dataset) -> pd.DataFrame:
    if dataset.cleaned_file:
        path = dataset.cleaned_file.path
        if path.lower().endswith((".xlsx", ".xls")):
            return pd.read_excel(path)
        return pd.read_csv(path)
    return read_dataset_file(dataset)


def save_dataframe_as_cleaned_file(dataset, df: pd.DataFrame) -> str:
    base_name = os.path.splitext(os.path.basename(dataset.file_name))[0]
    file_name = f"cleaned_{dataset.id}_{base_name}.csv"
    csv_content = df.to_csv(index=False)

    if dataset.cleaned_file:
        dataset.cleaned_file.delete(save=False)

    dataset.cleaned_file.save(file_name, ContentFile(csv_content.encode("utf-8")), save=False)
    dataset.row_count = len(df)
    dataset.column_count = len(df.columns)
    dataset.save(update_fields=["cleaned_file", "row_count", "column_count", "updated_at"])
    return dataset.cleaned_file.name
