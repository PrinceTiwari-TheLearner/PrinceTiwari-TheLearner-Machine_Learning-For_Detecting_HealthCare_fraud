"""
Model inference module - loads trained models and makes predictions
"""
import joblib
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, List, Tuple
import xgboost as xgb
from sklearn.preprocessing import StandardScaler
from backend.config import XGBOOST_MODEL_PATH, SCALER_PATH, FEATURE_COLUMNS_PATH, PREDICTION_THRESHOLD


class FraudDetectionModel:
    """
    Wrapper for trained fraud detection model
    Handles model loading, preprocessing, and inference
    """
    
    def __init__(self):
        self.model = None
        self.scaler = None
        self.feature_columns = None
        self.feature_importances = None
        self.load_models()
    
    def load_models(self):
        """Load trained XGBoost model and scaler"""
        try:
            # Load model
            if XGBOOST_MODEL_PATH.exists():
                self.model = joblib.load(XGBOOST_MODEL_PATH)
                print(f"✅ Loaded XGBoost model from {XGBOOST_MODEL_PATH}")
            else:
                raise FileNotFoundError(f"Model not found at {XGBOOST_MODEL_PATH}")
            
            # Load scaler
            if SCALER_PATH.exists():
                self.scaler = joblib.load(SCALER_PATH)
                print(f"✅ Loaded StandardScaler from {SCALER_PATH}")
            else:
                # Create a default scaler if not found
                self.scaler = StandardScaler()
                print("⚠️  StandardScaler not found, using default")
            
            # Load feature columns
            if FEATURE_COLUMNS_PATH.exists():
                self.feature_columns = joblib.load(FEATURE_COLUMNS_PATH)
                print(f"✅ Loaded feature columns from {FEATURE_COLUMNS_PATH}")
            else:
                # Will be inferred during first prediction
                self.feature_columns = None
                print("⚠️  Feature columns not found, will be inferred")
            
            # Extract feature importances from model
            if hasattr(self.model, 'feature_importances_'):
                self.feature_importances = self.model.feature_importances_
                print(f"✅ Extracted feature importances (top features: {self._get_top_features(5)})")
        
        except Exception as e:
            print(f"❌ Error loading models: {str(e)}")
            raise
    
    def _get_top_features(self, n: int = 5) -> List[str]:
        """Get names of top N important features"""
        if self.feature_importances is None or self.feature_columns is None:
            return []
        
        top_indices = np.argsort(self.feature_importances)[-n:][::-1]
        if self.feature_columns:
            return [self.feature_columns[i] for i in top_indices if i < len(self.feature_columns)]
        return [f"Feature_{i}" for i in top_indices]
    
    def predict(self, features_df: pd.DataFrame) -> Dict:
        """
        Make prediction on provider features
        
        Args:
            features_df: DataFrame with provider features
        
        Returns:
            Dictionary with prediction, probability, and risk factors
        """
        try:
            # Ensure feature order matches training
            if self.feature_columns:
                features_df = features_df[self.feature_columns]
            
            # Scale features
            features_scaled = self.scaler.transform(features_df)
            
            # Get prediction and probability
            prediction = self.model.predict(features_scaled)[0]
            probability = self.model.predict_proba(features_scaled)[0, 1]
            
            # Determine fraud label
            fraud_label = "FRAUD" if probability >= PREDICTION_THRESHOLD else "NOT_FRAUD"
            
            # Get confidence score
            confidence = max(probability, 1 - probability)
            
            # Get top risk factors
            risk_factors = self._get_risk_factors(features_df, probability)
            
            return {
                'prediction': int(prediction),
                'fraud_probability': float(probability),
                'fraud_label': fraud_label,
                'confidence_score': float(confidence),
                'threshold_used': PREDICTION_THRESHOLD,
                'risk_factors': risk_factors
            }
        
        except Exception as e:
            print(f"❌ Prediction error: {str(e)}")
            raise
    
    def _get_risk_factors(self, features_df: pd.DataFrame, fraud_probability: float) -> List[Dict]:
        """
        Extract top fraud risk factors for interpretability
        Returns top 5 features contributing to fraud prediction
        """
        if self.feature_importances is None or self.feature_columns is None:
            return []
        
        # Sort features by importance
        importance_df = pd.DataFrame({
            'feature': self.feature_columns,
            'importance': self.feature_importances
        }).sort_values('importance', ascending=False)
        
        # Get top 5
        top_factors = []
        for _, row in importance_df.head(5).iterrows():
            feature_name = row['feature']
            importance_score = float(row['importance'])
            
            # Get feature value
            if feature_name in features_df.columns:
                feature_value = float(features_df[feature_name].iloc[0])
            else:
                feature_value = 0
            
            # Create description based on feature and value
            description = self._describe_risk_factor(feature_name, feature_value, fraud_probability)
            
            top_factors.append({
                'feature_name': feature_name,
                'importance_score': importance_score,
                'feature_value': feature_value,
                'description': description
            })
        
        return top_factors
    
    def _describe_risk_factor(self, feature: str, value: float, fraud_prob: float) -> str:
        """Generate human-readable description of risk factor"""
        
        descriptions = {
            'Total_Reimbursed': f"High reimbursement amount (${value:,.0f})",
            'Total_Visits': f"High claim frequency ({int(value)} claims)",
            'Avg_OP_Claim': f"High avg outpatient claim amount (${value:,.0f})",
            'Std_IP_Claims_Per_Month': f"Unusual inpatient billing patterns",
            'Claim_Ratio': f"Unusual inpatient-to-outpatient claim ratio ({value:.2f})",
            'IP_Claims_Total': f"High inpatient reimbursement (${value:,.0f})",
            'OP_Claims_Total': f"High outpatient reimbursement (${value:,.0f})",
            'Inpatient_Visits': f"High inpatient visit count ({int(value)} visits)",
            'Outpatient_Visits': f"High outpatient visit count ({int(value)} visits)",
            'Avg_IP_Claim': f"High avg inpatient claim (${value:,.0f})",
            'Provider_Claim_Frequency': f"High claims per month ({value:.1f}/month)",
            'IP_Claim_Concentration': f"Concentrated inpatient claims pattern",
            'OP_Claim_Concentration': f"Concentrated outpatient claims pattern",
            'Total_Claim_Concentration': f"Concentrated overall claims pattern",
            'Claim_Variability': f"High claim amount variability ({value:.2f})",
        }
        
        return descriptions.get(feature, f"{feature} = {value:.2f}")


# Global model instance
_model_instance = None


def get_model() -> FraudDetectionModel:
    """Get or create global model instance (singleton)"""
    global _model_instance
    if _model_instance is None:
        _model_instance = FraudDetectionModel()
    return _model_instance


def initialize_model():
    """Initialize the global model instance"""
    global _model_instance
    _model_instance = FraudDetectionModel()
