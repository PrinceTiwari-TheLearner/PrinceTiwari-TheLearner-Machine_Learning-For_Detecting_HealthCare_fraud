"""
Configuration settings for the Healthcare Fraud Detection API
"""
import os
from pathlib import Path

# Project root
PROJECT_ROOT = Path(__file__).parent.parent

# Model paths
MODELS_DIR = PROJECT_ROOT / "backend" / "models"
XGBOOST_MODEL_PATH = MODELS_DIR / "xgboost_model.pkl"
SCALER_PATH = MODELS_DIR / "scaler.pkl"
FEATURE_COLUMNS_PATH = MODELS_DIR / "feature_columns.pkl"

# Database
DATABASE_URL = "sqlite:///./fraud_predictions.db"
DATABASE_PATH = PROJECT_ROOT / "fraud_predictions.db"

# Model configuration
PREDICTION_THRESHOLD = 0.65
CONFIDENCE_THRESHOLD = 0.5

# Feature names (includes derived features used in model training)
FEATURE_NAMES = [
    'IP_Claims_Total',
    'OP_Claims_Total',
    'Inpatient_Visits',
    'Outpatient_Visits',
    'Avg_IP_Claim',
    'Avg_OP_Claim',
    'Avg_IP_Claims_Per_Month',
    'Avg_OP_Claims_Per_Month',
    'Std_IP_Claims_Per_Month',
    'Std_OP_Claims_Per_Month',
    'Max_IP_Claims_Per_Month',
    'Max_OP_Claims_Per_Month',
    'Min_IP_Claims_Per_Month',
    'Min_OP_Claims_Per_Month',
    'IP_Claim_Days_Span',
    'OP_Claim_Days_Span',
    'Unique_IP_Diagnosis_Codes',
    'Unique_IP_Procedure_Codes',
    'Unique_OP_Diagnosis_Codes',
    'IP_Claim_Concentration',
    'Total_Reimbursed',
    'Claim_Ratio',
    'Claim_Ratio_IP_to_OP',
    'Claim_Ratio_OP_to_Total',
    'Total_Visits',
    'IP_to_Total_Visit_Ratio',
    'OP_to_Total_Visit_Ratio',
]

# API configuration
API_TITLE = "Healthcare Fraud Detection API"
API_VERSION = "1.0.0"
API_DESCRIPTION = "REST API for detecting fraudulent healthcare providers using ML models"
