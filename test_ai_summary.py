#!/usr/bin/env python
"""
Simple test script to verify AI summary generation works.
Run this after setting up your GOOGLE_API_KEY environment variable.
"""

import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'diagnodesk.settings')
django.setup()

from lab_work.models import Report, ReportResult
from lab_work.ai_utils import generate_report_summary

def test_ai_summary():
    """Test the AI summary generation with a sample report."""
    
    # Check if API key is set
    from django.conf import settings
    if not settings.GOOGLE_API_KEY:
        print("❌ GOOGLE_API_KEY not set. Please set it in your environment.")
        return False
    
    print("✅ GOOGLE_API_KEY is configured")
    
    # Try to find an existing report with results
    try:
        report = Report.objects.filter(results__isnull=False).first()
        if not report:
            print("❌ No reports with results found. Create a report with results first.")
            return False
        
        print(f"✅ Found report: {report.report_id}")
        print(f"   Results count: {report.results.count()}")
        
        # Test AI summary generation
        print("🤖 Generating AI summary...")
        success = generate_report_summary(report)
        
        if success:
            print("✅ AI summary generated successfully!")
            print(f"   Summary length: {len(report.summary)} characters")
            print(f"   Summary preview: {report.summary[:200]}...")
            return True
        else:
            print("❌ AI summary generation failed")
            return False
            
    except Exception as e:
        print(f"❌ Error during testing: {e}")
        return False

if __name__ == "__main__":
    print("🧪 Testing AI Summary Generation")
    print("=" * 40)
    
    success = test_ai_summary()
    
    if success:
        print("\n🎉 AI Summary feature is working correctly!")
    else:
        print("\n💥 AI Summary feature needs attention.")
        print("   Make sure to:")
        print("   1. Set GOOGLE_API_KEY environment variable")
        print("   2. Have at least one report with results")
        print("   3. Check your internet connection")
