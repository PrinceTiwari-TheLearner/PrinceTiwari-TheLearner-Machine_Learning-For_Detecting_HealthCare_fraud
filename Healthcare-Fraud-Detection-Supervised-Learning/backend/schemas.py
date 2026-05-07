"""
Pydantic schemas for request/response validation
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from datetime import datetime


class ClaimData(BaseModel):
    """Single claim entry"""
    claim_amount: float = Field(..., description="Claim amount in dollars")
    diagnosis_code: str = Field(..., description="ICD diagnosis code")
    procedure_code: Optional[str] = Field(None, description="CPT procedure code")
    service_date: str = Field(..., description="Date of service (YYYY-MM-DD)")


class InpatientClaim(BaseModel):
    """Inpatient claim with additional details"""
    claim_amount: float
    diagnosis_code: str
    procedure_code: Optional[str] = None
    admission_date: str
    discharge_date: str


class OutpatientClaim(BaseModel):
    """Outpatient claim with service details"""
    claim_amount: float
    diagnosis_code: str
    procedure_code: Optional[str] = None
    service_date: str


class SinglePredictionRequest(BaseModel):
    """Request for single provider fraud prediction"""
    provider_id: str = Field(..., description="Unique provider identifier")
    inpatient_claims: List[InpatientClaim] = Field(default_factory=list, description="List of inpatient claims")
    outpatient_claims: List[OutpatientClaim] = Field(default_factory=list, description="List of outpatient claims")


class RiskFactor(BaseModel):
    """Feature contributing to fraud risk"""
    feature_name: str
    importance_score: float
    feature_value: float = 0.0
    description: str


class SinglePredictionResponse(BaseModel):
    """Response for single provider prediction"""
    provider_id: str
    fraud_probability: float = Field(..., description="Probability of fraud (0-1)")
    fraud_label: str = Field(..., description="FRAUD or NOT_FRAUD")
    confidence_score: float = Field(..., description="Model confidence (0-1)")
    top_risk_factors: List[RiskFactor] = Field(..., description="Top 5 fraud indicators")
    threshold_used: float
    prediction_timestamp: datetime


class BatchProcessingRequest(BaseModel):
    """Request for batch fraud processing"""
    job_name: str = Field(..., description="Name for this batch job")
    providers_data: List[SinglePredictionRequest] = Field(..., description="List of providers to check")


class BatchProcessingResponse(BaseModel):
    """Response for batch processing"""
    job_id: str
    job_name: str
    status: str  # PENDING, PROCESSING, COMPLETED, FAILED
    total_providers: int
    fraud_count: int
    clean_count: int
    fraud_rate: float
    predictions: List[SinglePredictionResponse]
    timestamp: datetime


class PredictionHistory(BaseModel):
    """Historical prediction record"""
    id: int
    provider_id: str
    fraud_probability: float
    fraud_label: str
    top_risk_factors: Dict
    created_at: datetime


class DashboardSummary(BaseModel):
    """Dashboard summary statistics"""
    total_predictions: int
    fraud_count: int
    clean_count: int
    fraud_rate: float
    average_fraud_probability: float
    top_20_risky_providers: List[Dict]
    predictions_last_7_days: List[Dict]
    last_updated: datetime


class HistoryPageResponse(BaseModel):
    """Paginated history response"""
    page: int
    limit: int
    total_records: int
    total_pages: int
    records: List[PredictionHistory]


class ErrorResponse(BaseModel):
    """Standard error response"""
    error: str
    detail: str
    timestamp: datetime
