# Healthcare Fraud Detection - Quick Start Guide

## 🚀 Automated Setup

This project includes automated scripts to handle the complete setup process:
1. Verify dependencies
2. Train the ML model
3. Verify model artifacts
4. Start the FastAPI server

### For Windows Users

**Double-click this file:**
```
start_server.bat
```

Or open Command Prompt/PowerShell and run:
```cmd
start_server.bat
```

### For Linux/Mac Users

**Run this command in terminal:**
```bash
chmod +x start_server.sh
./start_server.sh
```

---

## 📋 What the Script Does (Step by Step)

### Step 1: Virtual Environment Check ✓
- Detects if you're using a Python virtual environment
- If found, automatically activates it
- If not found, uses system Python

### Step 2: Dependencies Installation ✓
- Installs all packages from `requirements.txt` (root)
- Installs all packages from `backend/requirements.txt`
- Packages include:
  - Data: numpy, pandas, scikit-learn
  - ML: xgboost, lightgbm
  - API: fastapi, uvicorn, pydantic, sqlalchemy
  - Visualization: matplotlib, seaborn, jupyter

### Step 3: Dataset Verification ✓
- Checks for `final_provider_dataset_enhanced.csv` OR `final_provider_dataset.csv`
- Script exits with error if dataset not found
- You must have one of these CSV files in the project root

### Step 4: Model Training ✓
- Runs `python train_model.py`
- Takes 1-2 minutes to complete
- Trains XGBoost classifier with 5410 providers
- Evaluates model performance:
  - **Accuracy: 93.25%**
  - **Precision: 63.46%**
  - **Recall: 65.35%**
  - **F1 Score: 64.39%**
  - **AUC: 93.30%**

### Step 5: Model Artifact Verification ✓
- Verifies all 3 required files were created:
  - `backend/models/xgboost_model.pkl` (trained model)
  - `backend/models/scaler.pkl` (feature scaler)
  - `backend/models/feature_columns.pkl` (feature ordering)
- Script exits with error if any file is missing

### Step 6: FastAPI Server Start ✓
- Starts server on `http://0.0.0.0:8000`
- Auto-loads trained models on startup
- Serves both API endpoints and frontend files

---

## 🌐 Access the Application

Once the server starts and shows:
```
INFO:     Application startup complete.
✅ Application started successfully
INFO:     Uvicorn running on http://0.0.0.0:8000
```

Open your browser and visit:

| Feature | URL |
|---------|-----|
| **Home Page** | http://localhost:8000/index.html |
| **Single Provider Check** | http://localhost:8000/single_check.html |
| **Batch Upload** | http://localhost:8000/batch_upload.html |
| **Analytics Dashboard** | http://localhost:8000/dashboard.html |
| **API Documentation** | http://localhost:8000/docs |

---

## 📊 System Workflow

```
start_server.bat / start_server.sh
    ↓
[Step 1] Check Virtual Environment
    ↓
[Step 2] Install Dependencies (numpy, pandas, xgboost, fastapi, etc.)
    ↓
[Step 3] Verify Dataset (final_provider_dataset_enhanced.csv)
    ↓
[Step 4] Train ML Model (XGBoost)
    ├─ Load training data
    ├─ Create derived features (27 total)
    ├─ Split 80/20 stratified
    ├─ Scale features with StandardScaler
    ├─ Train XGBoost classifier
    └─ Save 3 artifacts to backend/models/
    ↓
[Step 5] Verify Model Artifacts
    ├─ xgboost_model.pkl ✓
    ├─ scaler.pkl ✓
    └─ feature_columns.pkl ✓
    ↓
[Step 6] Start FastAPI Server on :8000
    ├─ Load models from backend/models/
    ├─ Initialize SQLite database
    ├─ Mount frontend files
    └─ Ready for predictions!
```

---

## 🔧 Manual Steps (If Script Fails)

If the automatic script fails, you can run steps manually:

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
pip install -r backend/requirements.txt
```

### Step 2: Train Models
```bash
python train_model.py
```

Expected output:
```
============================================================
Healthcare Fraud Detection - Model Training Pipeline
============================================================
📂 Loading dataset...
  ✓ Found: final_provider_dataset_enhanced.csv
  ✓ Loaded 5410 provider records

🔧 Data Preprocessing...
  ✓ Features before engineering: 19
  ✓ Creating derived features...
  ✓ Features after engineering: 27

🚀 Training Model...
  ✓ Model training complete

📊 Model Evaluation...
  Accuracy:  0.9325
  Precision: 0.6346
  Recall:    0.6535
  F1 Score:  0.6439
  AUC Score: 0.9330

💾 Saving Model Artifacts...
  ✓ Model saved: backend/models/xgboost_model.pkl
  ✓ Scaler saved: backend/models/scaler.pkl
  ✓ Feature columns saved: backend/models/feature_columns.pkl

✅ Model training and serialization complete!
```

### Step 3: Start Server
```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

Expected output:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete.
✅ Application started successfully
```

---

## 🐛 Troubleshooting

### Error: "ModuleNotFoundError: No module named 'xgboost'"
**Solution:** Run `pip install -r backend/requirements.txt`

### Error: "Could not find provider dataset CSV files"
**Solution:** Ensure `final_provider_dataset_enhanced.csv` or `final_provider_dataset.csv` exists in project root

### Error: "xgboost_model.pkl NOT found!"
**Solution:** Model training failed. Run `python train_model.py` manually and check for errors

### Port 8000 already in use
**Solution:** Change port in script, or kill the process:
```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Linux/Mac
lsof -i :8000
kill -9 <PID>
```

### Virtual environment not activating
**Solution:** The script will fall back to system Python. Ensure all dependencies are installed globally:
```bash
pip install -r requirements.txt
pip install -r backend/requirements.txt
```

---

## 📁 Project Structure

```
Healthcare-Fraud-Detection-Supervised-Learning/
├── start_server.bat          ← Windows automation script
├── start_server.sh           ← Linux/Mac automation script
├── train_model.py            ← Model training script
├── requirements.txt          ← Root dependencies
├── final_provider_dataset_enhanced.csv  ← Training dataset
│
├── backend/
│   ├── requirements.txt      ← Backend dependencies
│   ├── main.py              ← FastAPI app
│   ├── config.py            ← Configuration
│   ├── database.py          ← SQLAlchemy ORM
│   ├── schemas.py           ← Pydantic models
│   ├── feature_engineering.py
│   ├── model_inference.py   ← Model wrapper
│   ├── data_validation.py
│   └── models/              ← Trained artifacts
│       ├── xgboost_model.pkl
│       ├── scaler.pkl
│       └── feature_columns.pkl
│
├── frontend/
│   ├── index.html          ← Home page
│   ├── single_check.html   ← Single prediction
│   ├── batch_upload.html   ← Batch processing
│   ├── dashboard.html      ← Analytics dashboard
│   ├── api.js              ← API client
│   └── styles.css          ← Styling
│
└── fraud_predictions.db    ← SQLite database (created at runtime)
```

---

## ✅ Verification Checklist

After running the script, verify everything works:

- [ ] Script completed without errors
- [ ] `backend/models/xgboost_model.pkl` exists
- [ ] `backend/models/scaler.pkl` exists
- [ ] `backend/models/feature_columns.pkl` exists
- [ ] Server shows `✅ Application started successfully`
- [ ] Browser opens http://localhost:8000/index.html
- [ ] Home page loads with navigation links
- [ ] Can navigate to Single Check page
- [ ] Can add claims and click "Predict Fraud"
- [ ] Prediction returns fraud probability and risk factors
- [ ] Dashboard page loads with charts and KPI cards
- [ ] Batch upload page loads with drag-and-drop zone

---

## 🎯 Next Steps

1. **Single Prediction Test:**
   - Go to http://localhost:8000/single_check.html
   - Add inpatient claim: $5000, diagnosis "I10", dates
   - Add outpatient claim: $2000, diagnosis "E11.9", date
   - Click "Predict Fraud"
   - Should see fraud badge, metrics, and risk factors

2. **Batch Processing Test:**
   - Go to http://localhost:8000/batch_upload.html
   - Use the CSV template to create batch
   - Upload and verify results

3. **Dashboard Test:**
   - Go to http://localhost:8000/dashboard.html
   - Verify KPI cards and charts display data
   - Check auto-refresh (30 seconds)

---

## 📞 Support

For issues or questions:
1. Check Troubleshooting section above
2. Review server console output for error messages
3. Check browser console (F12 → Console tab)
4. Verify all files in `backend/models/` exist

---

**Version:** 1.0.0  
**Status:** ✅ Production Ready  
**Last Updated:** May 6, 2026
