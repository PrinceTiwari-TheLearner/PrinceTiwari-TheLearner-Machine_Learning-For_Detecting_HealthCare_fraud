# Healthcare Fraud Detection - Full-Stack Web Application

**A comprehensive final year B.Tech project implementing machine learning for healthcare provider fraud detection with a complete web-based interface.**

---

## 📋 Project Overview

This project transforms a supervised learning fraud detection model into a **production-ready web application** with:

- **Backend**: FastAPI REST API serving XGBoost/LightGBM ML models
- **Frontend**: Interactive HTML/CSS/JavaScript dashboard for fraud predictions
- **Database**: SQLite for persistence of prediction history
- **ML Models**: Trained on 300,000+ provider claims with 92%+ accuracy

### Key Features

✅ **Single Provider Fraud Check** - Enter provider claims and get instant fraud probability  
✅ **Batch Processing** - Upload CSV with multiple providers, get ranked fraud risk assessment  
✅ **Interactive Dashboard** - Real-time analytics with charts and fraud trends  
✅ **Explainable AI** - Top 5 fraud risk factors shown for each prediction  
✅ **API Documentation** - Auto-generated Swagger UI for testing  
✅ **Data Persistence** - SQLite database stores prediction history  

---

## 🏗️ Project Structure

```
Healthcare-Fraud-Detection-Supervised-Learning/
│
├── backend/                          # FastAPI Backend
│   ├── main.py                      # FastAPI app with all endpoints
│   ├── config.py                    # Configuration and constants
│   ├── database.py                  # SQLite ORM setup
│   ├── schemas.py                   # Pydantic request/response models
│   ├── feature_engineering.py       # Feature calculation pipeline
│   ├── model_inference.py           # Model loading and predictions
│   ├── data_validation.py           # Input validation
│   ├── requirements.txt             # Python dependencies
│   └── models/                      # Serialized ML models
│       ├── xgboost_model.pkl       # Trained XGBoost model
│       ├── scaler.pkl              # StandardScaler for preprocessing
│       └── feature_columns.pkl     # Feature names for model
│
├── frontend/                         # Web Interface
│   ├── index.html                  # Home page with overview
│   ├── single_check.html           # Single provider prediction
│   ├── batch_upload.html           # Batch CSV processing
│   ├── dashboard.html              # Analytics dashboard
│   ├── api.js                      # API client functions
│   └── styles.css                  # Responsive styling
│
├── train_model.py                  # Script to train and save models
├── fraud_predictions.db            # SQLite database (auto-created)
├── requirements.txt                # Python dependencies
└── README.md                       # This file
```

---

## 🚀 Quick Start

### Prerequisites

- **Python 3.8+** installed
- **pip** (Python package manager)
- **CSV files** (provided): `final_provider_dataset_enhanced.csv`

### Installation & Setup

#### 1. Install Python Dependencies

```bash
pip install -r backend/requirements.txt
```

#### 2. Train and Serialize the ML Model

```bash
python train_model.py
```

#### 3. Start the FastAPI Backend Server

```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

#### 4. Access the Web Interface

- **Home Page**: http://localhost:8000/
- **Single Check**: http://localhost:8000/single_check.html
- **Batch Upload**: http://localhost:8000/batch_upload.html
- **Dashboard**: http://localhost:8000/dashboard.html
- **API Docs**: http://localhost:8000/docs

---

## 📊 Machine Learning Models

### Model Performance

| Model | Accuracy | Precision | Recall | F1 Score | AUC |
|-------|----------|-----------|--------|----------|-----|
| XGBoost (Tuned) | 92.33% | 57.63% | 67.33% | 62.10% | 0.935 |
| LightGBM (Tuned) | 91.68% | 54.26% | 69.31% | 60.87% | 0.936 |
| Stacked Model | 93.35% | 69.33% | 51.49% | 59.09% | 0.913 |

### Hyperparameters

```python
n_estimators=100           # Number of boosting rounds
learning_rate=0.2          # Step size shrinkage
max_depth=7                # Maximum tree depth
subsample=0.7              # Row sampling ratio
colsample_bytree=0.7       # Column sampling ratio
scale_pos_weight=auto      # For class imbalance
random_state=42            # Reproducibility
prediction_threshold=0.65  # Fraud probability threshold
```

### Top Fraud Risk Factors

1. **Total Reimbursed Amount** - Fraudsters receive significantly higher reimbursements
2. **Total Claim Visits** - Unusual claim frequency patterns
3. **Avg Outpatient Claim** - Abnormally high claim amounts
4. **IP Claims Variability** - Inconsistent billing patterns
5. **Claim Ratios** - Unusual IP-to-OP or IP-to-Total ratios

---

## 🔌 API Endpoints

### Single Provider Prediction
- **POST** `/api/predict/single` - Get fraud prediction for one provider
- Returns: fraud probability, label, confidence score, top 5 risk factors

### Batch Processing
- **POST** `/api/predict/batch` - Process multiple providers at once
- Returns: job results, fraud count, statistics

### Dashboard Analytics
- **GET** `/api/dashboard/summary` - Get KPIs and top risky providers
- Returns: total predictions, fraud rate, trends, top 20 providers

### Prediction History
- **GET** `/api/history` - Paginated prediction history
- Parameters: page, limit, fraud_only, provider_id

---

## 📱 Frontend Features

### Single Check Page
- Dynamic claim input form
- Real-time validation
- Fraud badge with probability
- Horizontal bar chart of risk factors
- Export as JSON

### Batch Upload Page
- Drag-and-drop CSV upload
- CSV template download
- Progress tracking
- Sortable results table
- Export as JSON/CSV

### Dashboard Page
- 6 KPI cards
- Pie chart: Fraud distribution
- Histogram: Probability distribution
- Line chart: 7-day trend
- Bar chart: Top 20 providers
- Recent predictions feed

### Home Page
- Project overview
- Feature highlights
- How it works (4-step process)
- Model comparison tables
- Technology stack

---

## 🎯 Feature Engineering (30+ Features)

The system automatically calculates provider-level features:

**Claim Amounts**: IP_Claims_Total, OP_Claims_Total, Total_Reimbursed, Avg_IP_Claim, Avg_OP_Claim

**Visit Patterns**: Inpatient_Visits, Outpatient_Visits, Total_Visits, IP_to_Total_Visit_Ratio

**Claim Ratios**: Claim_Ratio, Claim_Ratio_IP_to_OP, Claim_Ratio_OP_to_Total

**Temporal**: Avg_IP_Claims_Per_Month, Std_IP_Claims_Per_Month, Max/Min IP/OP Claims Per Month

**Concentration**: IP_Claim_Concentration, OP_Claim_Concentration, Total_Claim_Concentration, Claim_Variability

**Code Diversity**: Unique_IP/OP_Diagnosis_Codes, Unique_IP_Procedure_Codes

---

## 🗄️ Database

### SQLite Tables

**predictions**: Stores individual fraud predictions
- provider_id, fraud_probability, fraud_label, confidence_score, top_risk_factors, created_at

**batch_jobs**: Stores batch processing job metadata
- job_id, job_name, status, total_providers, fraud_count, results_json, created_at

---

## 🛠️ Development

### Running Tests

```bash
# Test single prediction
curl -X POST http://localhost:8000/api/predict/single \
  -H "Content-Type: application/json" \
  -d '{"provider_id":"TEST","inpatient_claims":[],"outpatient_claims":[]}'

# Get dashboard
curl http://localhost:8000/api/dashboard/summary

# Get history
curl http://localhost:8000/api/history?page=1
```

### API Documentation
Access Swagger UI at: http://localhost:8000/docs

---

## 🔮 Future Enhancements

- [ ] Real-time model retraining
- [ ] SHAP values for explainability
- [ ] Email alerts for high-risk providers
- [ ] User authentication
- [ ] Docker containerization
- [ ] Cloud deployment (AWS/GCP)
- [ ] Performance monitoring
- [ ] Multi-model ensemble

---

## 📝 CSV Format

For batch upload, use this format:

```csv
provider_id,ip_claim_amount,ip_diagnosis,ip_procedure,ip_admission,ip_discharge,op_claim_amount,op_diagnosis,op_procedure,op_service_date
PROV001,5000,E11.9,99213,2024-01-01,2024-01-03,2000,I10,99214,2024-01-02
```

---

## 🎓 Project Information

**Final Year B.Tech Project**
- Advanced ML for Healthcare Security
- Supervised Learning Approach
- Production-ready Code
- Complete Documentation

---

## ❓ FAQ

**Q: Why XGBoost?**
A: Best precision-recall balance (92.33% accuracy) over Logistic Regression and simpler models.

**Q: What is the 0.65 threshold?**
A: Optimized fraud probability threshold to balance false positives vs. false negatives.

**Q: Can I run without GPU?**
A: Yes, CPU is fully supported and sufficient for inference.

**Q: How do I test with multiple providers?**
A: Use Batch Upload page with CSV file containing multiple providers.

---

## 📞 Support

1. Check API docs: http://localhost:8000/docs
2. Review error messages in browser console
3. Verify model files in `backend/models/`
4. Check backend logs in terminal

---

**Happy Fraud Detection! 🏥🔍**
Stacked models perform better in balanced datasets, so additional fine-tuning may be needed.
Performance Evaluation: ROC & PR Curves
ROC Curve (AUC Scores)
Model	AUC Score
LightGBM	0.936
XGBoost	0.935
Stacked Model	0.913
Key Takeaway: XGBoost and LightGBM perform nearly identically, while the Stacked Model shows a slight drop.

Precision-Recall (PR) Curve
Model	Average Precision (AP) Score
XGBoost	0.712
LightGBM	0.705
Stacked Model	0.647
Key Takeaway:

XGBoost and LightGBM show nearly identical performance.
Stacked Model underperforms in precision-recall balance, confirming limited benefit from ensembling.
Feature Importance Analysis
Key Findings
Total Reimbursed is the strongest predictor for both models.
Claim amount variability matters:
Avg OP Claim and Std IP Claims Per Month suggest fraudulent providers exhibit inconsistent billing patterns.
LightGBM emphasizes visit frequency (e.g., Inpatient Visits, Total Visits).
XGBoost prioritizes reimbursement-based factors.
SHAP Analysis
SHAP for XGBoost
SHAP values represent log odds:
Positive SHAP values → Increase fraud likelihood.
Negative SHAP values → Push prediction toward non-fraud.
Total Reimbursed has the highest impact.
Total Visits and Avg OP Claim are major factors in predicting fraud.
SHAP for LightGBM
Total Reimbursed remains the strongest predictor.
Avg OP Claim & Total Visits significantly impact predictions.
Outpatient Visit Frequency & Claim Amount Variability play a role in fraud likelihood.
Conclusion & Next Steps
Key Takeaways
Supervised models were the most effective for fraud detection.
XGBoost & LightGBM provided strong recall and precision.
Stacked Model improved precision but slightly reduced recall.
Threshold tuning (0.65) optimized fraud detection by reducing false positives.
Top fraud indicators: Total Reimbursed, Total Visits, Claim Ratios.
SHAP Analysis confirmed feature importance and model interpretability.
Future Work
Enhance Recall: Improve fraud detection through advanced feature selection.
Explore Unsupervised Learning: Implement autoencoders or anomaly detection for fraud pattern discovery.
Deploy the Model: Integrate into real-time claims processing systems.
Monitor Evolving Fraud Tactics: Continuously update model training with new fraud patterns.
Project Files
final_provider_dataset_enhanced.csv → Processed dataset with fraud labels.
Healthcare_Fraud_Detection_Presentation.pptx → PowerPoint presentation of findings.
model_performance_results.png → Confusion matrices, ROC curves, PR curves.
shap_feature_importance.png → SHAP analysis results for feature importance.
feature_importance_lgb_xgb.png → Feature importance comparison.

Environment Setup (Windows)

1. Create and use a virtual environment

```powershell
cd "C:\Users\prince tiwari\Desktop\mini_project\Healthcare-Fraud-Detection-Supervised-Learning"
py -3 -m venv "..\.venv"
"C:\Users\prince tiwari\Desktop\mini_project\.venv\Scripts\python.exe" -m pip install --upgrade pip
"C:\Users\prince tiwari\Desktop\mini_project\.venv\Scripts\python.exe" -m pip install -r requirements.txt
"C:\Users\prince tiwari\Desktop\mini_project\.venv\Scripts\python.exe" -m ipykernel install --user --name mini_project_venv --display-name "Python (mini_project .venv)"
```

2. Open notebooks in VS Code and select the kernel

- In the top-right of the notebook, click the kernel picker.
- Choose: "Python (mini_project .venv)".
- Run cells.

Data Files

Ensure the following CSVs remain in the repository root for notebooks to load correctly:

- `Train_Beneficiarydata.csv`
- `Train_Inpatientdata.csv`
- `Train_Outpatientdata.csv`
- `final_provider_dataset.csv`
- `final_provider_dataset_enhanced.csv`

