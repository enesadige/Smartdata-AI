import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from apps.datasets.models import AnalysisSession
from apps.cleaning.services.missing_value_service import generate_dataset_quality_suggestions

try:
    session = AnalysisSession.objects.get(id=5)
    generate_dataset_quality_suggestions(session)
    print("No error!")
except Exception as e:
    import traceback
    traceback.print_exc()
