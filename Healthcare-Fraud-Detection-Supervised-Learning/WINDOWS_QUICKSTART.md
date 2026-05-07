# Windows Quick Start Guide

## 🚀 Fastest Way to Start

### Option 1: Double-Click (Easiest)
1. **Open Windows Explorer** and navigate to the project folder
2. **Double-click:** `start_server.bat`
3. A Command Prompt window will open and run automatically
4. Wait for the message "ALL CHECKS PASSED!" and "STARTING FASTAPI SERVER..."
5. Open browser: `http://localhost:8000/index.html`

### Option 2: Command Prompt (Recommended for debugging)
1. **Open Command Prompt**
   - Press `Windows Key + R`
   - Type `cmd` and press Enter
   
2. **Navigate to project folder**
   ```cmd
   cd "C:\path\to\Healthcare-Fraud-Detection-Supervised-Learning"
   ```

3. **Run the script**
   ```cmd
   start_server.bat
   ```

---

## 📋 What the Script Does (Step by Step)

```
[STEP 1/6] Python Installation Check
  ✓ Verifies Python is installed
  ✓ Shows Python version
  → If Python not found, download from python.org

[STEP 2/6] Virtual Environment
  ✓ Checks if .venv folder exists
  ✓ Creates it if missing
  ✓ Activates it

[STEP 3/6] Install Dependencies
  ✓ Installs all packages from requirements.txt
  ✓ Installs backend packages
  → This takes 1-2 minutes on first run

[STEP 4/6] Verify Dataset
  ✓ Checks for final_provider_dataset_enhanced.csv
  ✓ Shows file size
  → If not found, script exits with error

[STEP 5/6] Train ML Model
  ✓ Loads training data (5410 providers)
  ✓ Creates 27 features
  ✓ Trains XGBoost classifier
  ✓ Evaluates: 93.25% accuracy
  ✓ Saves 3 model files
  → This takes 1-2 minutes

[STEP 6/6] Verify Model Files
  ✓ Checks xgboost_model.pkl
  ✓ Checks scaler.pkl
  ✓ Checks feature_columns.pkl
  → If any missing, script exits with error

[FINAL] Start Server
  ✓ Starts FastAPI on http://0.0.0.0:8000
  ✓ Auto-loads models
  ✓ Ready for predictions!
```

---

## 🌐 Access After Server Starts

Once you see:
```
✅ ALL CHECKS PASSED!
STARTING FASTAPI SERVER...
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

## 🧪 Testing the System

### Single Prediction Test
1. Go to `http://localhost:8000/single_check.html`
2. Click **"📋 Load Test Data"** button
3. Click **"🔍 Predict Fraud"** button
4. ✅ Should show fraud badge + metrics + risk factors

### Batch Processing Test
1. Go to `http://localhost:8000/batch_upload.html`
2. Click **"📋 Load Test Data"** button
3. Click **"🚀 Process Batch"** button
4. ✅ Should show results table with 10 providers

### Dashboard Test
1. Go to `http://localhost:8000/dashboard.html`
2. ✅ Should show 6 KPI cards + 4 charts

---

## 🛑 Stopping the Server

**Press:** `CTRL + C` in the Command Prompt window

You'll see:
```
KeyboardInterrupt
Server has stopped. Press any key to exit...
```

Then press any key to close the window.

---

## ⚠️ Troubleshooting

### "Python is not installed or not in PATH!"
**Solution:**
1. Download Python from https://www.python.org/
2. **Important:** Check "Add Python to PATH" during installation
3. Restart Command Prompt
4. Run script again

### "DATASET NOT FOUND!"
**Solution:**
1. Verify `final_provider_dataset_enhanced.csv` or `final_provider_dataset.csv` exists in project root
2. Check file name spelling (case-sensitive)
3. Ensure file is not corrupted (can open in Excel)

### "Model training failed!"
**Solution:**
1. Check that Python and pip work: `pip --version`
2. Manually install dependencies:
   ```cmd
   pip install -r requirements.txt
   pip install -r backend\requirements.txt
   ```
3. Run training separately:
   ```cmd
   python train_model.py
   ```
4. Check for error messages in output

### "uvicorn: command not found"
**Solution:**
1. Ensure FastAPI is installed:
   ```cmd
   pip install fastapi uvicorn
   ```
2. Check virtual environment is activated (should show `(.venv)` at start of command line)

### Port 8000 already in use
**Solution:**
1. Find what's using port 8000:
   ```cmd
   netstat -ano | findstr :8000
   ```
2. Kill the process:
   ```cmd
   taskkill /PID <PID_NUMBER> /F
   ```
3. Run script again

### Script closes immediately
**Problem:** Usually means there was an error, but window closed too fast

**Solution:**
1. Open Command Prompt manually
2. Navigate to project folder
3. Run: `start_server.bat`
4. Read the error messages before they disappear

---

## 📂 Project Structure

```
Healthcare-Fraud-Detection-Supervised-Learning/
├── start_server.bat          ← Run this!
├── train_model.py            ← Model training (auto-runs)
├── requirements.txt          ← Dependencies (auto-installed)
├── final_provider_dataset_enhanced.csv  ← Training data (must exist)
│
├── backend/
│   ├── requirements.txt
│   ├── main.py              ← FastAPI app
│   ├── config.py
│   ├── database.py
│   ├── feature_engineering.py
│   ├── model_inference.py
│   └── models/              ← Created by training
│       ├── xgboost_model.pkl
│       ├── scaler.pkl
│       └── feature_columns.pkl
│
├── frontend/
│   ├── index.html
│   ├── single_check.html
│   ├── batch_upload.html
│   ├── dashboard.html
│   ├── api.js
│   └── styles.css
│
└── fraud_predictions.db     ← Created at runtime
```

---

## ✅ Verification Checklist

After running the script:

- [ ] Command Prompt shows "ALL CHECKS PASSED!"
- [ ] Command Prompt shows "STARTING FASTAPI SERVER..."
- [ ] No red error messages in console
- [ ] `backend\models\` folder has 3 .pkl files
- [ ] `fraud_predictions.db` file was created
- [ ] Browser opens `http://localhost:8000/index.html` successfully
- [ ] Home page shows navigation links
- [ ] Can load test data on Single Check page
- [ ] Can load test data on Batch Upload page
- [ ] Dashboard page loads with charts

---

## 🎯 Performance Expectations

| Step | Time | Notes |
|------|------|-------|
| Check Python | <1 sec | Just verification |
| Create .venv | 10-30 sec | Only on first run |
| Install deps | 2-5 min | Depends on internet speed |
| Train model | 1-2 min | 5410 providers, XGBoost |
| Verify files | <1 sec | Just checking |
| Start server | 3-5 sec | Loads models into memory |
| **TOTAL** | **5-10 min** | **First run** |
| **TOTAL** | **2-3 min** | **Subsequent runs** |

---

## 📞 Common Issues

**Q: Script keeps asking for virtual environment confirmation?**
A: The script should auto-detect and create .venv. If issues persist, delete .venv folder and run again.

**Q: Can I run other tasks while server is running?**
A: Open a new Command Prompt window. The server will keep running in the original window.

**Q: How do I access the API?**
A: Visit `http://localhost:8000/docs` for interactive API documentation.

**Q: Where are predictions stored?**
A: In `fraud_predictions.db` (SQLite database created automatically).

**Q: Can I stop and restart the server?**
A: Yes! Press CTRL+C to stop, then run `start_server.bat` again.

---

## 🚀 Ready to Go!

Everything is automated. Just:
1. **Double-click** `start_server.bat`
2. **Wait** for "STARTING FASTAPI SERVER..."
3. **Open** browser to `http://localhost:8000/index.html`
4. **Enjoy!** 🎉

---

**Version:** 1.0.0  
**Last Updated:** May 6, 2026  
**Status:** ✅ Production Ready
