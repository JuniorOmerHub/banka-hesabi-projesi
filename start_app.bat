@echo off
cd /d "%~dp0"
echo Uygulama başlatılıyor...
".venv\Scripts\python.exe" main_gui.py
if %errorlevel% neq 0 (
    echo.
    echo Bir hata oluştu! Hata kodu: %errorlevel%
    pause
)
