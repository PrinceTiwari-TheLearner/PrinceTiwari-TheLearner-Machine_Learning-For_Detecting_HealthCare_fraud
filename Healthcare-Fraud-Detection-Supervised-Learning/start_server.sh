#!/bin/bash

# ============================================================
# Healthcare Fraud Detection - Complete Setup & Server Start
# ============================================================
# This script:
# 1. Verifies virtual environment
# 2. Installs dependencies
# 3. Trains the ML model
# 4. Verifies models exist
# 5. Starts the FastAPI server
# ============================================================

set -e  # Exit on error

cd "$(dirname "$0")"

echo ""
echo "============================================================"
echo "  Healthcare Fraud Detection - Setup & Launch Script"
echo "============================================================"
echo ""

# ============================================================
# Step 1: Check if virtual environment exists
# ============================================================
echo "[1/5] Checking virtual environment..."
if [ -f ".venv/bin/activate" ]; then
    echo "  ✓ Virtual environment found"
    source .venv/bin/activate
    echo "  ✓ Virtual environment activated"
else
    echo "  ⚠ Virtual environment not found at .venv"
    echo "  Trying to use system Python..."
fi

echo ""

# ============================================================
# Step 2: Install dependencies
# ============================================================
echo "[2/5] Installing dependencies..."
echo "   Installing root dependencies..."
pip install -q -r requirements.txt || echo "   ⚠ Some dependencies may have failed, continuing..."
echo "   ✓ Root dependencies installed"

echo "   Installing backend dependencies..."
pip install -q -r backend/requirements.txt || echo "   ⚠ Some dependencies may have failed, continuing..."
echo "   ✓ Backend dependencies installed"

echo ""

# ============================================================
# Step 3: Check dataset
# ============================================================
echo "[3/5] Checking datasets..."
if [ -f "final_provider_dataset_enhanced.csv" ]; then
    echo "   ✓ Found: final_provider_dataset_enhanced.csv"
elif [ -f "final_provider_dataset.csv" ]; then
    echo "   ✓ Found: final_provider_dataset.csv"
else
    echo "   ❌ ERROR: No dataset CSV files found!"
    echo "   Expected: final_provider_dataset_enhanced.csv or final_provider_dataset.csv"
    echo ""
    exit 1
fi

echo ""

# ============================================================
# Step 4: Train the model
# ============================================================
echo "[4/5] Training the ML model..."
echo "   This may take 1-2 minutes..."
echo ""

python train_model.py

if [ $? -eq 0 ]; then
    echo ""
    echo "   ✓ Model training completed successfully"
else
    echo ""
    echo "   ❌ ERROR: Model training failed!"
    echo ""
    exit 1
fi

echo ""

# ============================================================
# Step 5: Verify models were created
# ============================================================
echo "[5/5] Verifying model artifacts..."

if [ -f "backend/models/xgboost_model.pkl" ]; then
    echo "   ✓ xgboost_model.pkl found"
else
    echo "   ❌ xgboost_model.pkl NOT found!"
    echo ""
    exit 1
fi

if [ -f "backend/models/scaler.pkl" ]; then
    echo "   ✓ scaler.pkl found"
else
    echo "   ❌ scaler.pkl NOT found!"
    echo ""
    exit 1
fi

if [ -f "backend/models/feature_columns.pkl" ]; then
    echo "   ✓ feature_columns.pkl found"
else
    echo "   ❌ feature_columns.pkl NOT found!"
    echo ""
    exit 1
fi

echo ""
echo "============================================================"
echo "   ✅ All checks passed! Starting FastAPI server..."
echo "============================================================"
echo ""
echo "   Server will start on: http://0.0.0.0:8000"
echo "   Open browser at:     http://localhost:8000/index.html"
echo ""
echo "   Dashboard:  http://localhost:8000/dashboard.html"
echo "   API Docs:   http://localhost:8000/docs"
echo ""
echo "   Press CTRL+C to stop the server"
echo ""
echo "============================================================"
echo ""

# ============================================================
# Step 6: Start the FastAPI server
# ============================================================
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000

# If server stops, show message
echo ""
echo "Server has stopped."
