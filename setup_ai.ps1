# PowerShell script to setup AI functionality
Write-Host "Activating virtual environment..." -ForegroundColor Green
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force
.\myenv\Scripts\Activate.ps1

Write-Host "Installing google-generativeai..." -ForegroundColor Green
pip install google-generativeai

Write-Host "Testing AI summary generation..." -ForegroundColor Green
python manage.py generate_ai_summaries

Write-Host "Setup complete!" -ForegroundColor Green
Read-Host "Press Enter to continue"

