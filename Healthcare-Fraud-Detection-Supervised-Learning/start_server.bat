@echo off
REM ============================================================
REM Healthcare Fraud Detection - Complete Setup & Server Start
REM Windows Command Prompt Script
REM ============================================================
REM This script automates:
REM 1. Virtual environment activation
REM 2. Dependency installation
REM 3. Dataset verification
REM 4. ML model training
REM 5. Model artifact verification
REM 6. FastAPI server startup
REM ============================================================

setlocal enabledelayedexpansion

REM Get the directory where this script is located
cd /d "%~dp0"

REM Clear screen
cls

echo.
echo ============================================================
echo.
echo   HEALTHCARE FRAUD DETECTION - AUTOMATED SETUP
echo.
echo   This script will:
echo   1. Activate virtual environment
echo   2. Install all dependencies
echo   3. Train the ML model
echo   4. Start FastAPI server
echo.
echo ============================================================
echo.

REM Color codes (basic Windows support)
set "SUCCESS=[OK]"
set "ERROR=[ERROR]"
set "WARN=[WARNING]"

REM ============================================================
REM Step 1: Check Python installation
REM ============================================================
echo [STEP 1/6] Checking Python installation...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo.
    echo %ERROR% Python is not installed or not in PATH!
    echo.
    echo Please install Python 3.8+ from https://www.python.org/
    echo Make sure to check "Add Python to PATH" during installation!
    echo.
    pause
    exit /b 1
)

for /f "tokens=*" %%i in ('python --version 2^>^&1') do set "PYTHON_VERSION=%%i"
echo %SUCCESS% Found: %PYTHON_VERSION%
echo.

REM ============================================================
REM Step 2: Check if virtual environment exists
REM ============================================================
echo [STEP 2/6] Checking virtual environment...
if exist ".venv\Scripts\activate.bat" (
    echo %SUCCESS% Virtual environment found (.venv)
    call .venv\Scripts\activate.bat
    echo %SUCCESS% Virtual environment activated
) else (
    echo %WARN% Virtual environment not found
    echo.
    echo Creating virtual environment...
    python -m venv .venv
    if %errorlevel% equ 0 (
        echo %SUCCESS% Virtual environment created
        call .venv\Scripts\activate.bat
        echo %SUCCESS% Virtual environment activated
    ) else (
        echo %ERROR% Failed to create virtual environment!
        pause
        exit /b 1
    )
)
echo.

REM ============================================================
REM Step 3: Install dependencies
REM ============================================================
echo [STEP 3/6] Installing Python dependencies...
echo   Installing root dependencies...
pip install -q -r requirements.txt
if %errorlevel% equ 0 (
    echo   %SUCCESS% Root dependencies installed
) else (
    echo   %WARN% Some root dependencies may have issues, continuing...
)

echo   Installing backend dependencies...
pip install -q -r backend\requirements.txt
if %errorlevel% equ 0 (
    echo   %SUCCESS% Backend dependencies installed
) else (
    echo   %WARN% Some backend dependencies may have issues, continuing...
)
echo.

REM ============================================================
REM Step 4: Verify dataset exists
REM ============================================================
echo [STEP 4/6] Verifying dataset...
if exist "final_provider_dataset_enhanced.csv" (
    for /f %%A in ('powershell -Command "(Get-Item final_provider_dataset_enhanced.csv).Length / 1MB"') do set SIZE=%%A
    echo %SUCCESS% Found: final_provider_dataset_enhanced.csv ^(!SIZE!MB^)
) else if exist "final_provider_dataset.csv" (
    for /f %%A in ('powershell -Command "(Get-Item final_provider_dataset.csv).Length / 1MB"') do set SIZE=%%A
    echo %SUCCESS% Found: final_provider_dataset.csv ^(!SIZE!MB^)
) else (
    echo.
    echo %ERROR% DATASET NOT FOUND!
    echo.
    echo Expected one of these files in project root:
    echo   - final_provider_dataset_enhanced.csv
    echo   - final_provider_dataset.csv
    echo.
    echo Please ensure the CSV dataset file exists before running this script.
    echo.
    pause
    exit /b 1
)
echo.

REM ============================================================
REM Step 5: Train the model
REM ============================================================
echo [STEP 5/6] Training the ML Model...
echo   This may take 1-2 minutes...
echo   Please wait...
echo.

python train_model.py
if %errorlevel% equ 0 (
    echo.
    echo %SUCCESS% Model training completed successfully!
) else (
    echo.
    echo %ERROR% MODEL TRAINING FAILED!
    echo.
    echo Please check the error messages above and ensure:
    echo   1. All dependencies are installed
    echo   2. The dataset CSV file exists
    echo   3. You have write permissions in the project folder
    echo.
    pause
    exit /b 1
)
echo.

REM ============================================================
REM Step 6: Verify model artifacts
REM ============================================================
echo [STEP 6/6] Verifying model artifacts...

if not exist "backend\models\xgboost_model.pkl" (
    echo %ERROR% xgboost_model.pkl NOT FOUND!
    echo.
    pause
    exit /b 1
)
echo %SUCCESS% xgboost_model.pkl found

if not exist "backend\models\scaler.pkl" (
    echo %ERROR% scaler.pkl NOT FOUND!
    echo.
    pause
    exit /b 1
)
echo %SUCCESS% scaler.pkl found

if not exist "backend\models\feature_columns.pkl" (
    echo %ERROR% feature_columns.pkl NOT FOUND!
    echo.
    pause
    exit /b 1
)
echo %SUCCESS% feature_columns.pkl found

echo.

REM ============================================================
REM All checks passed - Start server
REM ============================================================
echo ============================================================
echo.
echo   ALL CHECKS PASSED!
echo.
echo   STARTING FASTAPI SERVER...
echo.
echo ============================================================
echo.
echo   Server Information:
echo   - Address:        http://0.0.0.0:8000
echo   - Local Access:   http://localhost:8000
echo.
echo   Access Points:
echo   - Home Page:      http://localhost:8000/index.html
echo   - Single Check:   http://localhost:8000/single_check.html
echo   - Batch Upload:   http://localhost:8000/batch_upload.html
echo   - Dashboard:      http://localhost:8000/dashboard.html
echo   - API Docs:       http://localhost:8000/docs
echo.
echo   Database:
echo   - Location:       ./fraud_predictions.db ^(created automatically^)
echo.
echo   CONTROLS:
echo   - Stop Server:    Press CTRL+C
echo.
echo ============================================================
echo.

REM Start the server
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000

REM If we reach here, server has stopped
echo.
echo.
echo ============================================================
echo Server has stopped. Press any key to exit...
echo ============================================================
pause >nul

