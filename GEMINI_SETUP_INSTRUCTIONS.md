# Google Gemini AI Setup Instructions

## Overview
Your AI Report Summary feature is now configured to use Google's Gemini AI, which is free and very capable for medical text analysis.

## Setup Steps

### 1. Get Your Free Gemini API Key

1. **Visit Google AI Studio**: https://makersuite.google.com/app/apikey
2. **Sign in** with your Google account
3. **Click "Create API Key"**
4. **Copy your API key** (it looks like: `AIzaSyC...`)

### 2. Install Required Package

```bash
# Activate your virtual environment first
myenv\Scripts\activate

# Install Google Generative AI package
pip install google-generativeai
```

### 3. Add API Key to Django Settings

Open `diagnodesk/settings.py` and add your API key:

```python
# At the end of settings.py file
GEMINI_API_KEY = 'AIzaSyC...'  # Replace with your actual API key
```

**Alternative (More Secure)**: Use environment variables:

```python
# In settings.py
import os
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
```

Then set the environment variable:
```bash
# Windows
set GEMINI_API_KEY=AIzaSyC...

# Or add to your .env file
GEMINI_API_KEY=AIzaSyC...
```

### 4. Test the Integration

1. **Start your Django server**:
   ```bash
   python manage.py runserver
   ```

2. **Navigate to a patient report**
3. **Click "Get Summary of Report"**
4. **You should see an AI-generated summary!**

## What You'll Get with Gemini

### Before (Fallback Summary):
```
Medical Report Summary

Your report shows 2 parameter(s) outside the normal range and 3 within normal limits.

Test Results:
• Hemoglobin: 8.5 g/dL (Reference: 12.0-15.5 g/dL)
• Glucose: 95 mg/dL (Reference: 70-100 mg/dL)
...
```

### After (Gemini AI Summary):
```
## Overall Results Summary
Your blood test shows mostly normal results with two parameters that need attention.

## Key Findings
Your hemoglobin level (8.5 g/dL) is below the normal range, which may indicate anemia. This could cause fatigue or weakness. Your white blood cell count is slightly elevated, which might suggest your body is fighting an infection.

The good news is that your glucose, cholesterol, and blood pressure are all within healthy ranges, indicating good metabolic health.

## What You Should Know
While some results need attention, this is manageable with proper medical care. Your doctor may recommend iron supplements for the low hemoglobin and will investigate the elevated white blood cells.

## Medical Disclaimer
This summary is for informational purposes only and should not replace professional medical advice. Please consult with your healthcare provider to discuss these results and their implications for your health.
```

## Benefits of Gemini

✅ **Free**: No usage costs for reasonable usage  
✅ **Powerful**: Advanced language understanding  
✅ **Medical-aware**: Good at explaining medical concepts  
✅ **Fast**: Quick response times  
✅ **Reliable**: Google's infrastructure  

## Troubleshooting

### If summaries aren't generating:
1. Check your API key is correct in settings
2. Ensure `google-generativeai` package is installed
3. Check Django logs for error messages
4. Verify your internet connection

### If you see fallback summaries:
- The system will use intelligent fallbacks if Gemini is unavailable
- This ensures the feature always works, even without AI

### Rate Limits:
- Gemini has generous free tier limits
- For high-volume usage, consider upgrading to paid tier

## Security Notes

- **Never commit API keys to version control**
- **Use environment variables in production**
- **Rotate keys periodically for security**

## Need Help?

If you encounter issues:
1. Check the Django console for error messages
2. Verify your API key at: https://makersuite.google.com/app/apikey
3. Test the API key with a simple script first

Your AI-powered medical report summaries are now ready! 🚀
