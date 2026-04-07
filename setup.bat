@echo off
REM Setup script for Autonomous Dev Agent (Windows)

echo 🤖 Setting up Autonomous Dev Agent...

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed or not in PATH
    exit /b 1
)

for /f "tokens=2" %%i in ('python --version 2^>^&1') do set python_version=%%i
echo ✓ Python version: %python_version%

REM Create virtual environment if it doesn't exist
if not exist "venv" (
    echo 📦 Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo ✓ Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo 📥 Installing dependencies...
python -m pip install --upgrade pip setuptools wheel
pip install -r requirements.txt

REM Copy environment file
if not exist ".env" (
    echo ⚙️ Creating .env file from template...
    copy .env.example .env
    echo ⚠️  Please edit .env and add your API keys
)

echo.
echo ✅ Setup complete!
echo.
echo 🚀 To get started:
echo    1. Edit .env and add your Anthropic API key
echo    2. Run: python main.py ui
echo    3. Open: http://localhost:8501
echo.
