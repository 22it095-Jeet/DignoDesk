from django.core.management.base import BaseCommand
from lab_work.models import Report
from lab_work.ai_utils import generate_report_summary


class Command(BaseCommand):
    help = 'Generate AI summaries for all reports that have results but no summary'

    def handle(self, *args, **options):
        # Find reports with results but no summary
        reports = Report.objects.filter(
            results__isnull=False,
            summary__isnull=True
        ).distinct()
        
        if not reports.exists():
            self.stdout.write(
                self.style.WARNING('No reports found that need AI summaries.')
            )
            return
        
        self.stdout.write(f'Found {reports.count()} reports that need AI summaries.')
        
        success_count = 0
        for report in reports:
            self.stdout.write(f'Generating summary for report {report.report_id}...')
            if generate_report_summary(report):
                success_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f'✅ Generated summary for report {report.report_id}')
                )
            else:
                self.stdout.write(
                    self.style.ERROR(f'❌ Failed to generate summary for report {report.report_id}')
                )
        
        self.stdout.write(
            self.style.SUCCESS(f'Successfully generated {success_count} AI summaries.')
        )

