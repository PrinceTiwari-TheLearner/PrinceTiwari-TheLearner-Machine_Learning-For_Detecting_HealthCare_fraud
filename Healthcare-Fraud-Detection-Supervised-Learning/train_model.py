"""
Model Training and Serialization Script
Trains XGBoost model on healthcare fraud detection dataset
and saves it with the scaler for inference
"""
import pandas as pd
import numpy as np
import joblib
import sys
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, roc_curve
import warnings
warnings.filterwarnings('ignore')

# Setup paths
PROJECT_ROOT = Path(__file__).parent
DATA_DIR = PROJECT_ROOT
MODELS_DIR = PROJECT_ROOT / "backend" / "models"

# Ensure models directory exists
MODELS_DIR.mkdir(parents=True, exist_ok=True)

def load_and_prepare_data():
    """
    Load and prepare the provider dataset
    """
    print("📂 Loading dataset...")
    
    # Try to load the enhanced dataset first
    dataset_paths = [
        DATA_DIR / "final_provider_dataset_enhanced.csv",
        DATA_DIR / "final_provider_dataset.csv"
    ]
    
    df = None
    for path in dataset_paths:
        if path.exists():
            print(f"  ✓ Found: {path.name}")
            df = pd.read_csv(path)
            break
    
    if df is None:
        print("❌ Error: Could not find provider dataset CSV files")
        print(f"   Looked in: {DATA_DIR}")
        return None, None, None, None
    
    print(f"  ✓ Loaded {len(df)} provider records")
    
    # Data preprocessing
    print("\n🔧 Data Preprocessing...")
    
    # Convert target variable
    if 'PotentialFraud' in df.columns:
        df['PotentialFraud'] = df['PotentialFraud'].map({'Yes': 1, 'No': 0})
        print(f"  ✓ Converted PotentialFraud to binary (1=Fraud, 0=Clean)")
    else:
        print("  ⚠️  'PotentialFraud' column not found")
        return None, None, None, None
    
    # Drop non-numeric columns
    non_numeric_cols = ['Provider', 'id', 'Name']
    cols_to_drop = [col for col in non_numeric_cols if col in df.columns]
    if cols_to_drop:
        df = df.drop(columns=cols_to_drop)
        print(f"  ✓ Dropped non-numeric columns: {', '.join(cols_to_drop)}")
    
    # Check for missing values
    missing = df.isnull().sum().sum()
    if missing > 0:
        print(f"  ✓ Found {missing} missing values, filling with 0")
        df = df.fillna(0)
    
    # Separate features and target
    X = df.drop(columns=['PotentialFraud'])
    y = df['PotentialFraud']
    
    print(f"  ✓ Features before engineering: {X.shape[1]}")
    
    # Engineer derived features to match production
    print("  ✓ Creating derived features...")
    X = X.fillna(0)  # Fill NaN first
    
    X['Total_Reimbursed'] = X['IP_Claims_Total'] + X['OP_Claims_Total']
    
    # Claim ratios
    X['Claim_Ratio'] = X.apply(
        lambda row: row['IP_Claims_Total'] / row['OP_Claims_Total'] 
        if row['OP_Claims_Total'] > 0 else 0, axis=1
    )
    X['Claim_Ratio_IP_to_OP'] = X.apply(
        lambda row: row['IP_Claims_Total'] / row['OP_Claims_Total'] 
        if row['OP_Claims_Total'] > 0 else 0, axis=1
    )
    X['Claim_Ratio_OP_to_Total'] = X.apply(
        lambda row: row['OP_Claims_Total'] / (row['IP_Claims_Total'] + row['OP_Claims_Total'])
        if (row['IP_Claims_Total'] + row['OP_Claims_Total']) > 0 else 0, axis=1
    )
    
    # Visit ratios
    X['Total_Visits'] = X['Inpatient_Visits'] + X['Outpatient_Visits']
    X['IP_to_Total_Visit_Ratio'] = X.apply(
        lambda row: row['Inpatient_Visits'] / (row['Inpatient_Visits'] + row['Outpatient_Visits'])
        if (row['Inpatient_Visits'] + row['Outpatient_Visits']) > 0 else 0, axis=1
    )
    X['OP_to_Total_Visit_Ratio'] = X.apply(
        lambda row: row['Outpatient_Visits'] / (row['Inpatient_Visits'] + row['Outpatient_Visits'])
        if (row['Inpatient_Visits'] + row['Outpatient_Visits']) > 0 else 0, axis=1
    )
    
    print(f"  ✓ Features after engineering: {X.shape[1]} | Target: {y.value_counts().to_dict()}")
    
    return X, y, df.columns.tolist(), X.columns.tolist()


def train_model(X, y, feature_names):
    """
    Train XGBoost model with optimal hyperparameters
    """
    print("\n🚀 Training Model...")
    
    # Split data
    print("  Splitting data (80/20 stratified)...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, 
        test_size=0.2, 
        random_state=42, 
        stratify=y
    )
    print(f"    Train: {len(X_train)} | Test: {len(X_test)}")
    
    # Standardize features
    print("  Scaling features with StandardScaler...")
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Compute class weights for imbalanced data
    num_negative = (y_train == 0).sum()
    num_positive = (y_train == 1).sum()
    scale_pos_weight = num_negative / num_positive if num_positive > 0 else 1
    print(f"  Class weight (pos_weight): {scale_pos_weight:.2f}")
    
    # Train XGBoost with optimized hyperparameters
    print("  Training XGBoost with optimal hyperparameters...")
    model = XGBClassifier(
        n_estimators=100,
        learning_rate=0.2,
        max_depth=7,
        subsample=0.7,
        colsample_bytree=0.7,
        scale_pos_weight=scale_pos_weight,
        random_state=42,
        use_label_encoder=False,
        eval_metric='logloss',
        verbosity=0
    )
    
    model.fit(X_train_scaled, y_train, verbose=0)
    print("    ✓ Model training complete")
    
    # Evaluate
    print("\n📊 Model Evaluation...")
    
    # Get predictions with optimal threshold
    y_proba = model.predict_proba(X_test_scaled)[:, 1]
    threshold = 0.65
    y_pred = (y_proba >= threshold).astype(int)
    
    accuracy = accuracy_score(y_test, y_pred)
    precision = precision_score(y_test, y_pred, zero_division=0)
    recall = recall_score(y_test, y_pred, zero_division=0)
    f1 = f1_score(y_test, y_pred, zero_division=0)
    
    # ROC-AUC
    try:
        auc_score = roc_auc_score(y_test, y_proba)
    except:
        auc_score = 0
    
    print(f"  Accuracy:  {accuracy:.4f}")
    print(f"  Precision: {precision:.4f}")
    print(f"  Recall:    {recall:.4f}")
    print(f"  F1 Score:  {f1:.4f}")
    print(f"  AUC Score: {auc_score:.4f}")
    print(f"  Threshold Used: {threshold}")
    
    return model, scaler, X_test_scaled, y_test, y_proba, accuracy, precision, recall, f1, auc_score


def save_model_artifacts(model, scaler, feature_names):
    """
    Save trained model and preprocessing objects
    """
    print("\n💾 Saving Model Artifacts...")
    
    try:
        # Save model
        model_path = MODELS_DIR / "xgboost_model.pkl"
        joblib.dump(model, model_path)
        print(f"  ✓ Model saved: {model_path}")
        
        # Save scaler
        scaler_path = MODELS_DIR / "scaler.pkl"
        joblib.dump(scaler, scaler_path)
        print(f"  ✓ Scaler saved: {scaler_path}")
        
        # Save feature columns
        features_path = MODELS_DIR / "feature_columns.pkl"
        joblib.dump(feature_names, features_path)
        print(f"  ✓ Feature columns saved: {features_path}")
        
        return True
    except Exception as e:
        print(f"  ❌ Error saving artifacts: {str(e)}")
        return False


def main():
    """
    Main training pipeline
    """
    print("=" * 60)
    print("Healthcare Fraud Detection - Model Training Pipeline")
    print("=" * 60)
    
    # Load data
    X, y, all_columns, feature_names = load_and_prepare_data()
    if X is None:
        print("\n❌ Failed to load data. Exiting.")
        return False
    
    # Train model
    model, scaler, X_test, y_test, y_proba, accuracy, precision, recall, f1, auc = train_model(X, y, feature_names)
    
    # Save artifacts
    success = save_model_artifacts(model, scaler, feature_names)
    
    if success:
        print("\n" + "=" * 60)
        print("✅ Model training and serialization complete!")
        print("=" * 60)
        print(f"\nModel is ready for inference at:")
        print(f"  • Model: {MODELS_DIR}/xgboost_model.pkl")
        print(f"  • Scaler: {MODELS_DIR}/scaler.pkl")
        print(f"  • Features: {MODELS_DIR}/feature_columns.pkl")
        print(f"\nNext step: Start the FastAPI server with:")
        print(f"  uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000")
        return True
    else:
        print("\n❌ Failed to save model artifacts. Exiting.")
        return False


if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
