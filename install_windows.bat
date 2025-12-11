@echo off
echo Setting up Text Scanner Environment...

REM Check if conda is installed
where conda >nul 2>nul
if %ERRORLEVEL% neq 0 (
    echo Conda is not installed or not in PATH.
    echo Please install Anaconda or Miniconda first.
    pause
    exit /b 1
)

REM Create environment
echo Creating conda environment...
conda env create -f environment.yml

REM Activate environment
call conda activate text_scanner

REM Install Tesseract if not present
where tesseract >nul 2>nul
if %ERRORLEVEL% neq 0 (
    echo Tesseract not found. Please install it manually:
    echo 1. Download from: https://github.com/UB-Mannheim/tesseract/wiki
    echo 2. Install to: C:\Program Files\Tesseract-OCR
    echo 3. Add to PATH or update pytesseract configuration in main.py
    pause
)

echo Installation complete!
echo.
echo To run the application:
echo   1. conda activate text_scanner
echo   2. python main.py
pause