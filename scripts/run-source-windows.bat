@echo off
REM Windows batch script for AgentVision

set SCRIPT_DIR=%~dp0
set PROJECT_DIR=%SCRIPT_DIR%..

echo 🤖 AgentVision - Starting on Windows...
echo 📍 Project root: %PROJECT_DIR%
echo 🚀 Command: %*

REM Check if requirements.txt exists
if not exist "%PROJECT_DIR%\requirements.txt" (
    echo ❌ Error: requirements.txt not found. Please run from project root.
    pause
    exit /b 1
)

REM Check if Python 3 is installed
where python >nul 2>nul
if %errorlevel% neq 0 (
    echo ❌ Error: Python 3 is not installed. Please install Python 3 first.
    pause
    exit /b 1
)

REM Check if anthropic is installed
python -c "import anthropic" >nul 2>nul
if %errorlevel% neq 0 (
    echo 📦 Installing dependencies...
    pip install -r "%PROJECT_DIR%\requirements.txt"
    if %errorlevel% neq 0 (
        echo ❌ Failed to install dependencies
        pause
        exit /b 1
    )
)

REM API key must be set in environment externally
if "%ANTHROPIC_API_KEY%"=="" (
    echo WARNING: ANTHROPIC_API_KEY not set in environment. Some features may not work.
)

REM Handle different commands
if "%1"=="install" (
    echo 📦 Installing dependencies...
    pip install -r "%PROJECT_DIR%\requirements.txt"
) else if "%1"=="voice" (
    echo 🎤 Starting with voice control...
    cd /d "%PROJECT_DIR%" && python src\agentvision_voice.py
) else if "%1"=="task" (
    echo 📋 Starting task orchestrator...
    cd /d "%PROJECT_DIR%" && python src\task_orchestrator.py
) else (
    echo ▶️  Starting AgentVision with voice control...
    cd /d "%PROJECT_DIR%" && python src\agentvision_voice.py
)

pause