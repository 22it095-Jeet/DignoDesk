#!/usr/bin/env python
"""
Test script to check if report viewing works without AI.
This will help verify the URL routing and template display.
"""

import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'diagnodesk.settings')
django.setup()

from lab_work.models import Report, ReportResult

def test_report_data():
    """Check what report data exists in the database."""
    
    print("🔍 Checking Report Data")
    print("=" * 40)
    
    # Check total reports
    total_reports = Report.objects.count()
    print(f"Total Reports: {total_reports}")
    
    # Check reports with results
    reports_with_results = Report.objects.filter(results__isnull=False).distinct().count()
    print(f"Reports with Results: {reports_with_results}")
    
    # Check total results
    total_results = ReportResult.objects.count()
    print(f"Total Results: {total_results}")
    
    # Show sample reports
    if total_reports > 0:
        print("\n📋 Sample Reports:")
        for report in Report.objects.all()[:5]:
            results_count = report.results.count()
            has_summary = bool(report.summary)
            print(f"  - Report {report.report_id}: {results_count} results, Summary: {'Yes' if has_summary else 'No'}")
    
    # Show sample results
    if total_results > 0:
        print("\n🧪 Sample Results:")
        for result in ReportResult.objects.all()[:3]:
            print(f"  - {result.parameter_name}: {result.value} {result.unit}")
    
    return total_reports > 0, reports_with_results > 0

def test_urls():
    """Test if the URL patterns are working."""
    
    print("\n🔗 Testing URL Patterns")
    print("=" * 40)
    
    try:
        from django.urls import reverse
        from django.test import Client
        
        # Test if we can reverse the URLs
        try:
            web_report_url = reverse('web-report-view', args=[1])
            print(f"✅ Web report view URL: {web_report_url}")
        except Exception as e:
            print(f"❌ Web report view URL error: {e}")
        
        try:
            api_report_url = reverse('lab_work:report-view', args=[1])
            print(f"✅ API report view URL: {api_report_url}")
        except Exception as e:
            print(f"❌ API report view URL error: {e}")
            
    except Exception as e:
        print(f"❌ URL testing error: {e}")

if __name__ == "__main__":
    print("🧪 Testing Report View Functionality")
    print("=" * 50)
    
    has_reports, has_results = test_report_data()
    test_urls()
    
    print("\n📝 Summary:")
    if not has_reports:
        print("❌ No reports found. Create some reports first.")
        print("   - Login as a lab owner")
        print("   - Create appointments and samples")
        print("   - Add test results to reports")
    elif not has_results:
        print("❌ No reports with results found.")
        print("   - Add test results to existing reports")
        print("   - Use the 'Add Result' button in lab dashboard")
    else:
        print("✅ Reports with results found!")
        print("   - Try accessing: /reports/1/ (replace 1 with actual report ID)")
        print("   - Check patient dashboard for 'View Report' buttons")
    
    print("\n💡 Next Steps:")
    print("   1. Make sure you have reports with test results")
    print("   2. Try clicking 'View Report' in the patient dashboard")
    print("   3. If AI summaries don't appear, install google-generativeai:")
    print("      pip install google-generativeai")
    print("   4. Set GOOGLE_API_KEY environment variable")
