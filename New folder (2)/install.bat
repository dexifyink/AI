@echo off
echo === Ollama Deepseek-R1:14B Chatbot Installation ===
echo This script will set up the chatbot environment.
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Python is not installed. Please install Python 3.8 or higher.
    exit /b 1
)

REM Check Python version
for /f "tokens=2" %%I in ('python --version 2^>^&1') do set PYTHON_VERSION=%%I
echo Python %PYTHON_VERSION% detected.

REM Create virtual environment
echo Creating virtual environment...
python -m venv venv
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing dependencies...
python -m pip install --upgrade pip
pip install -r requirements.txt

REM Check if Ollama is installed
where ollama >nul 2>&1
if %errorlevel% neq 0 (
    echo Ollama is not installed.
    echo Please download and install Ollama from https://ollama.com/download
    echo.
    echo After installing Ollama, you can pull the Deepseek-R1:14B model using:
    echo ollama pull deepseek-r1:14b
) else (
    echo Ollama is already installed.
    
    echo Would you like to pull the Deepseek-R1:14B model now? (y/n)
    echo Note: This will download approximately 9GB of data.
    set /p PULL_MODEL=
    
    if /i "%PULL_MODEL%"=="y" (
        echo Pulling Deepseek-R1:14B model...
        ollama pull deepseek-r1:14b
    ) else (
        echo You can pull the model later using: ollama pull deepseek-r1:14b
    )
)

REM Create .env file
if not exist .env (
    echo Creating .env file...
    copy .env.example .env
    echo .env file created. You may need to edit it with your API keys.
)

echo.
echo === Installation Complete ===
echo To start the chatbot, run:
echo venv\Scripts\activate.bat
echo python src\main.py
echo.
echo To start the web UI, run:
echo venv\Scripts\activate.bat
echo python src\main.py --web-ui
echo.
echo Thank you for installing the Ollama Deepseek-R1:14B Chatbot!

pause