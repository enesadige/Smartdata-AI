import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from apps.datasets.models import AnalysisSession
from apps.reports.services.report_generator import generate_final_report

try:
    session = AnalysisSession.objects.latest('created_at')
    print(f"Testing report for session {session.id}")
    report = generate_final_report(session)
    print("Report generated successfully!")
    print("--- Summary ---")
    print(report['summary'][:500])
except Exception as e:
    import traceback
    traceback.print_exc()
