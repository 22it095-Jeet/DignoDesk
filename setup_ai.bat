@echo off
echo Activating virtual environment...
call myenv\Scripts\activate.bat

echo Installing google-generativeai...
pip install google-generativeai

echo Testing AI summary generation...
python manage.py generate_ai_summaries

echo Setup complete!
pause

