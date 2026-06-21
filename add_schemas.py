import re

with open("apps/core/analysis_views.py", "r", encoding="utf-8") as f:
    lines = f.readlines()

new_lines = []
has_import = False

summaries = {
    "session_status": "Oturum Durumunu Getir",
    "profile": "Veri Profilini Getir",
    "preview": "Veri Önizlemesini Getir",
    "confirm_columns": "Kolonları Doğrula",
    "cleaning_suggestions": "Temizlik Önerilerini Getir",
    "cleaning_comment": "AI Temizlik Yorumunu Getir",
    "auto_clean": "Otomatik Temizleme İşlemini Başlat",
    "manual_clean": "Manuel Temizleme İşlemi Yap",
    "apply_cleaning_operation_view": "Tekil Temizlik İşlemi Uygula",
    "list_operations": "Yapılan Temizlik İşlemlerini Listele",
    "transformation_suggestions": "Veri Dönüşüm Önerilerini Getir",
    "apply_transformation": "Dönüşüm İşlemi Uygula",
    "list_transformations": "Yapılan Dönüşümleri Listele",
    "chart_suggestions": "Grafik Önerilerini Getir",
    "generate_chart": "Yeni Grafik Üret",
    "single_chart_comment": "Tekil Grafik İçin AI Yorumu Üret",
    "list_charts": "Üretilen Grafikleri Listele",
    "profile_comment": "Veri Profili Üzerine AI Yorumu",
    "chart_comment": "Genel Grafikler Üzerine AI Yorumu",
    "generate_report": "Nihai Raporu Oluştur",
    "get_report": "Nihai Raporu Getir",
    "download_cleaned_file": "Temizlenmiş Veri Setini İndir",
}

for i, line in enumerate(lines):
    if "from drf_spectacular.utils import extend_schema" in line:
        has_import = True
    
    if line.startswith("@api_view"):
        func_name = ""
        for j in range(i+1, min(i+5, len(lines))):
            m = re.match(r"^def\s+([a-zA-Z0-9_]+)\(", lines[j])
            if m:
                func_name = m.group(1)
                break
        
        summary = summaries.get(func_name, func_name.replace("_", " ").title())
        desc = f"Bu uç nokta '{summary}' işlemlerini gerçekleştirir. Frontend tarafında WizardPage içindeki analiz adımlarında kullanılır."
        extend_schema_line = f'@extend_schema(summary="{summary}", description="{desc}")\n'
        
        if i > 0 and "@extend_schema" in lines[i-1]:
            pass
        elif i > 1 and "@extend_schema" in lines[i-2]:
            pass
        elif i > 2 and "@extend_schema" in lines[i-3]:
            pass
        else:
            new_lines.append(extend_schema_line)
    
    new_lines.append(line)

if not has_import:
    last_import_idx = 0
    for i, line in enumerate(new_lines):
        if line.startswith("from ") or line.startswith("import "):
            last_import_idx = i
    
    new_lines.insert(last_import_idx + 1, "from drf_spectacular.utils import extend_schema\n")

with open("apps/core/analysis_views.py", "w", encoding="utf-8") as f:
    f.writelines(new_lines)
