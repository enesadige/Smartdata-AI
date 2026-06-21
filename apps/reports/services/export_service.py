import os
import pandas as pd
from django.conf import settings

def generate_export_file(dataset):
    if not dataset.cleaned_file:
        return None
        
    df = pd.read_csv(dataset.cleaned_file.path)
    
    file_name = f"final_{dataset.id}_{os.path.splitext(dataset.file_name)[0]}.xlsx"
    reports_dir = os.path.join(settings.MEDIA_ROOT, 'reports')
    os.makedirs(reports_dir, exist_ok=True)
    export_path = os.path.join(reports_dir, file_name)
    
    df.to_excel(export_path, index=False)
    
    return os.path.join('reports', file_name)
