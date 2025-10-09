from django.conf import settings
from .models import Report

def generate_report_summary(report):
    """
    Generate an AI summary for a medical report using Google Gemini
    """
    try:
        # Try to use Google Gemini if available
        api_key = getattr(settings, 'GEMINI_API_KEY', None)
        
        if api_key:
            try:
                import google.generativeai as genai
                
                # Configure Gemini
                genai.configure(api_key=api_key)
                model = genai.GenerativeModel('gemini-pro')
                
                # Prepare the prompt with all test results
                test_results = []
                for result in report.results.all():
                    status = "ABNORMAL" if result.is_abnormal else "NORMAL"
                    test_results.append(f"{result.parameter_name}: {result.value} {result.unit} (Reference: {result.reference_range}) - Status: {status}")
                
                results_text = "\n".join(test_results)
                
                prompt = f"""
You are a helpful medical assistant. Please provide a brief, patient-friendly summary of the following medical test results.

Report ID: {report.report_id}
Test Results:
{results_text}

Instructions:
1. Explain what these results mean in simple, easy-to-understand language
2. Indicate which parameters are normal vs abnormal
3. Provide general health implications in a reassuring but informative tone
4. Keep the explanation concise (under 250 words)
5. Always include a medical disclaimer

Please structure your response as:
- Brief overview of overall results
- Explanation of key findings
- What the patient should know
- Medical disclaimer
"""
                
                # Make API call to Gemini
                response = model.generate_content(prompt)
                summary = response.text.strip()
                
            except Exception as e:
                print(f"Gemini API error: {e}")
                summary = None
        else:
            summary = None
        
        # Provide fallback summary if Gemini is not available
        if not summary:
            test_results = []
            abnormal_count = 0
            normal_count = 0
            
            for result in report.results.all():
                test_results.append(f"• {result.parameter_name}: {result.value} {result.unit} (Reference: {result.reference_range})")
                if result.is_abnormal:
                    abnormal_count += 1
                else:
                    normal_count += 1
            
            results_text = "\n".join(test_results)
            
            status_summary = ""
            if abnormal_count > 0:
                status_summary = f"Your report shows {abnormal_count} parameter(s) outside the normal range and {normal_count} within normal limits."
            else:
                status_summary = "All your test parameters appear to be within normal limits."
            
            summary = f"""Medical Report Summary

{status_summary}

Test Results:
{results_text}

What this means:
- Parameters within the reference range are generally considered normal
- Values outside the reference range may require medical attention
- Individual results should be interpreted in the context of your overall health

Important Note: This summary is for informational purposes only and should not replace professional medical advice. Please consult with your healthcare provider to discuss these results and their implications for your health."""
        
        # Save the summary to the report
        report.summary = summary
        report.save()
        
        return summary
        
    except Exception as e:
        print(f"Error generating AI summary: {e}")
        # Provide a basic fallback summary
        fallback_summary = f"""Medical Report Summary

Report ID: {report.report_id}
Generated: {report.generated_at.strftime('%B %d, %Y at %I:%M %p')}

Your test results are available above. Please review each parameter and its reference range.

For a detailed explanation of your results and their medical significance, please consult with your healthcare provider.

Disclaimer: This is a basic summary. Professional medical interpretation is recommended for all test results."""
        
        report.summary = fallback_summary
        report.save()
        return fallback_summary
