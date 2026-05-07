"""
FastAPI main application for Healthcare Fraud Detection
Provides REST API endpoints for fraud prediction, batch processing, and analytics
"""
from fastapi import FastAPI, HTTPException, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import uuid
from typing import List
import json
from pathlib import Path

from backend.config import API_TITLE, API_VERSION, API_DESCRIPTION
from backend.schemas import (
    SinglePredictionRequest,
    SinglePredictionResponse,
    BatchProcessingRequest,
    BatchProcessingResponse,
    RiskFactor,
    DashboardSummary,
    HistoryPageResponse,
    PredictionHistory,
    ErrorResponse
)
from backend.database import get_db, init_db, Prediction, BatchJob
from backend.feature_engineering import engineer_provider_features
from backend.model_inference import get_model, initialize_model
from backend.data_validation import (
    validate_inpatient_claims,
    validate_outpatient_claims,
    validate_required_claims
)

# Initialize FastAPI app
app = FastAPI(
    title=API_TITLE,
    description=API_DESCRIPTION,
    version=API_VERSION
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for local development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    """Initialize database and models on app startup"""
    try:
        init_db()
        initialize_model()
        print("✅ Application started successfully")
    except Exception as e:
        print(f"❌ Startup error: {str(e)}")
        raise


@app.get("/", tags=["Health"])
async def root():
    """API health check"""
    return {
        "message": "Healthcare Fraud Detection API",
        "status": "running",
        "version": API_VERSION,
        "endpoints": {
            "single_prediction": "/api/predict/single",
            "batch_processing": "/api/predict/batch",
            "dashboard": "/api/dashboard/summary",
            "history": "/api/history",
            "docs": "/docs"
        }
    }


@app.post(
    "/api/predict/single",
    response_model=SinglePredictionResponse,
    tags=["Predictions"],
    summary="Single Provider Fraud Prediction",
    description="Predict fraud probability for a single healthcare provider"
)
async def predict_single(
    request: SinglePredictionRequest,
    db: Session = Depends(get_db)
) -> SinglePredictionResponse:
    """
    Predict fraud probability for a single healthcare provider.
    
    Accepts inpatient and outpatient claims data, aggregates them into
    provider-level features, and returns fraud prediction with risk factors.
    
    Args:
        request: Provider ID and claims data
        db: Database session
    
    Returns:
        SinglePredictionResponse with fraud probability and risk factors
    """
    try:
        # Validate input claims
        ip_validation = validate_inpatient_claims(request.inpatient_claims)
        if not ip_validation['valid']:
            raise HTTPException(
                status_code=400,
                detail=f"Inpatient claims validation failed: {ip_validation['errors']}"
            )
        
        op_validation = validate_outpatient_claims(request.outpatient_claims)
        if not op_validation['valid']:
            raise HTTPException(
                status_code=400,
                detail=f"Outpatient claims validation failed: {op_validation['errors']}"
            )
        
        # Validate at least some claims provided
        claims_validation = validate_required_claims(
            request.inpatient_claims,
            request.outpatient_claims
        )
        if not claims_validation['valid']:
            raise HTTPException(status_code=400, detail=claims_validation['error'])
        
        # Engineer provider-level features
        features, features_df = engineer_provider_features(
            request.provider_id,
            request.inpatient_claims,
            request.outpatient_claims
        )
        
        # Get model and make prediction
        model = get_model()
        prediction_result = model.predict(features_df)
        
        # Convert risk factors to response format
        risk_factors = [
            RiskFactor(
                feature_name=rf['feature_name'],
                importance_score=rf['importance_score'],
                feature_value=rf['feature_value'],
                description=rf['description']
            )
            for rf in prediction_result['risk_factors']
        ]
        
        # Create response
        response = SinglePredictionResponse(
            provider_id=request.provider_id,
            fraud_probability=prediction_result['fraud_probability'],
            fraud_label=prediction_result['fraud_label'],
            confidence_score=prediction_result['confidence_score'],
            top_risk_factors=risk_factors,
            threshold_used=prediction_result['threshold_used'],
            prediction_timestamp=datetime.utcnow()
        )
        
        # Save to database
        try:
            risk_factors_json = {
                rf.feature_name: {
                    'importance': rf.importance_score,
                    'description': rf.description
                }
                for rf in risk_factors
            }
            
            db_prediction = Prediction(
                provider_id=request.provider_id,
                fraud_probability=prediction_result['fraud_probability'],
                fraud_label=prediction_result['fraud_label'],
                top_risk_factors=risk_factors_json,
                confidence_score=prediction_result['confidence_score'],
                threshold_used=prediction_result['threshold_used']
            )
            db.add(db_prediction)
            db.commit()
        except Exception as db_error:
            print(f"⚠️  Database save error (continuing): {str(db_error)}")
        
        return response
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Prediction error: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Prediction error: {str(e)}"
        )


@app.post(
    "/api/predict/batch",
    response_model=BatchProcessingResponse,
    tags=["Predictions"],
    summary="Batch Fraud Prediction",
    description="Process multiple providers for fraud detection in a single request"
)
async def predict_batch(
    request: BatchProcessingRequest,
    db: Session = Depends(get_db)
) -> BatchProcessingResponse:
    """
    Process multiple healthcare providers for fraud detection.
    
    Accepts a batch of providers with their claims data, processes each one,
    and returns aggregated results with fraud statistics.
    
    Args:
        request: Batch job with multiple providers
        db: Database session
    
    Returns:
        BatchProcessingResponse with all predictions and summary statistics
    """
    try:
        # Generate job ID
        job_id = str(uuid.uuid4())
        
        # Validate input
        if not request.providers_data or len(request.providers_data) == 0:
            raise HTTPException(
                status_code=400,
                detail="At least one provider must be included in batch"
            )
        
        if len(request.providers_data) > 1000:
            raise HTTPException(
                status_code=400,
                detail="Maximum 1000 providers per batch request"
            )
        
        # Process each provider
        predictions = []
        fraud_count = 0
        clean_count = 0
        
        model = get_model()
        
        for provider_request in request.providers_data:
            try:
                # Validate claims
                ip_validation = validate_inpatient_claims(provider_request.inpatient_claims)
                op_validation = validate_outpatient_claims(provider_request.outpatient_claims)
                
                if not ip_validation['valid'] or not op_validation['valid']:
                    continue  # Skip invalid providers
                
                claims_validation = validate_required_claims(
                    provider_request.inpatient_claims,
                    provider_request.outpatient_claims
                )
                if not claims_validation['valid']:
                    continue
                
                # Engineer features
                features, features_df = engineer_provider_features(
                    provider_request.provider_id,
                    provider_request.inpatient_claims,
                    provider_request.outpatient_claims
                )
                
                # Predict
                prediction_result = model.predict(features_df)
                
                # Create risk factors
                risk_factors = [
                    RiskFactor(
                        feature_name=rf['feature_name'],
                        importance_score=rf['importance_score'],
                        feature_value=rf['feature_value'],
                        description=rf['description']
                    )
                    for rf in prediction_result['risk_factors']
                ]
                
                # Create prediction response
                pred = SinglePredictionResponse(
                    provider_id=provider_request.provider_id,
                    fraud_probability=prediction_result['fraud_probability'],
                    fraud_label=prediction_result['fraud_label'],
                    confidence_score=prediction_result['confidence_score'],
                    top_risk_factors=risk_factors,
                    threshold_used=prediction_result['threshold_used'],
                    prediction_timestamp=datetime.utcnow()
                )
                predictions.append(pred)
                
                # Count fraud
                if prediction_result['fraud_label'] == 'FRAUD':
                    fraud_count += 1
                else:
                    clean_count += 1
            
            except Exception as e:
                print(f"⚠️  Error processing provider {provider_request.provider_id}: {str(e)}")
                continue
        
        # Calculate fraud rate
        total_processed = fraud_count + clean_count
        fraud_rate = (fraud_count / total_processed * 100) if total_processed > 0 else 0
        
        # Create response
        response = BatchProcessingResponse(
            job_id=job_id,
            job_name=request.job_name,
            status="COMPLETED",
            total_providers=len(request.providers_data),
            fraud_count=fraud_count,
            clean_count=clean_count,
            fraud_rate=fraud_rate,
            predictions=predictions,
            timestamp=datetime.utcnow()
        )
        
        # Save to database
        try:
            predictions_json = {
                'predictions': [
                    {
                        'provider_id': p.provider_id,
                        'fraud_probability': p.fraud_probability,
                        'fraud_label': p.fraud_label
                    }
                    for p in predictions
                ]
            }
            
            db_job = BatchJob(
                job_id=job_id,
                job_name=request.job_name,
                status="COMPLETED",
                total_providers=total_processed,
                fraud_count=fraud_count,
                clean_count=clean_count,
                fraud_rate=fraud_rate,
                results_json=predictions_json,
                completed_at=datetime.utcnow()
            )
            db.add(db_job)
            db.commit()
        except Exception as db_error:
            print(f"⚠️  Database save error (continuing): {str(db_error)}")
        
        return response
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Batch processing error: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Batch processing error: {str(e)}"
        )


@app.get(
    "/api/dashboard/summary",
    response_model=DashboardSummary,
    tags=["Dashboard"],
    summary="Dashboard Summary Statistics",
    description="Get aggregated fraud detection statistics for the dashboard"
)
async def get_dashboard_summary(db: Session = Depends(get_db)) -> DashboardSummary:
    """
    Retrieve dashboard summary statistics.
    
    Includes total predictions, fraud counts, top risky providers, and trends.
    
    Args:
        db: Database session
    
    Returns:
        DashboardSummary with all relevant statistics
    """
    try:
        # Get all predictions
        all_predictions = db.query(Prediction).all()
        
        # Calculate basic stats
        total_count = len(all_predictions)
        fraud_count = len([p for p in all_predictions if p.fraud_label == 'FRAUD'])
        clean_count = total_count - fraud_count
        fraud_rate = (fraud_count / total_count * 100) if total_count > 0 else 0
        
        # Average fraud probability
        avg_fraud_prob = (
            sum([p.fraud_probability for p in all_predictions]) / total_count
            if total_count > 0 else 0
        )
        
        # Top 20 risky providers
        fraud_predictions = sorted(
            all_predictions,
            key=lambda p: p.fraud_probability,
            reverse=True
        )[:20]
        
        top_risky = [
            {
                'provider_id': p.provider_id,
                'fraud_probability': p.fraud_probability,
                'fraud_label': p.fraud_label,
                'confidence_score': p.confidence_score
            }
            for p in fraud_predictions
        ]
        
        # Predictions last 7 days
        seven_days_ago = datetime.utcnow() - timedelta(days=7)
        recent_predictions = [
            p for p in all_predictions
            if p.created_at >= seven_days_ago
        ]
        
        # Group by day
        daily_stats = {}
        for pred in recent_predictions:
            day = pred.created_at.strftime("%Y-%m-%d")
            if day not in daily_stats:
                daily_stats[day] = {'fraud': 0, 'total': 0}
            daily_stats[day]['total'] += 1
            if pred.fraud_label == 'FRAUD':
                daily_stats[day]['fraud'] += 1
        
        predictions_last_7_days = [
            {
                'date': day,
                'fraud_count': stats['fraud'],
                'total_count': stats['total'],
                'fraud_rate': (stats['fraud'] / stats['total'] * 100) if stats['total'] > 0 else 0
            }
            for day, stats in sorted(daily_stats.items())
        ]
        
        return DashboardSummary(
            total_predictions=total_count,
            fraud_count=fraud_count,
            clean_count=clean_count,
            fraud_rate=fraud_rate,
            average_fraud_probability=avg_fraud_prob,
            top_20_risky_providers=top_risky,
            predictions_last_7_days=predictions_last_7_days,
            last_updated=datetime.utcnow()
        )
    
    except Exception as e:
        print(f"❌ Dashboard error: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Dashboard error: {str(e)}"
        )


@app.get(
    "/api/history",
    response_model=HistoryPageResponse,
    tags=["History"],
    summary="Prediction History",
    description="Get paginated history of predictions with optional filtering"
)
async def get_history(
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=500),
    fraud_only: bool = Query(False),
    provider_id: str = Query(None),
    db: Session = Depends(get_db)
) -> HistoryPageResponse:
    """
    Get paginated prediction history with optional filters.
    
    Args:
        page: Page number (1-indexed)
        limit: Records per page (1-500)
        fraud_only: Filter to fraud predictions only
        provider_id: Filter by specific provider
        db: Database session
    
    Returns:
        HistoryPageResponse with paginated prediction history
    """
    try:
        # Build query
        query = db.query(Prediction)
        
        # Apply filters
        if fraud_only:
            query = query.filter(Prediction.fraud_label == 'FRAUD')
        
        if provider_id:
            query = query.filter(Prediction.provider_id == provider_id)
        
        # Get total count
        total_records = query.count()
        
        # Pagination
        total_pages = (total_records + limit - 1) // limit
        skip = (page - 1) * limit
        
        # Get page records
        records = query.order_by(Prediction.created_at.desc()).offset(skip).limit(limit).all()
        
        # Convert to response format
        history_records = [
            PredictionHistory(
                id=r.id,
                provider_id=r.provider_id,
                fraud_probability=r.fraud_probability,
                fraud_label=r.fraud_label,
                top_risk_factors=r.top_risk_factors or {},
                created_at=r.created_at
            )
            for r in records
        ]
        
        return HistoryPageResponse(
            page=page,
            limit=limit,
            total_records=total_records,
            total_pages=total_pages,
            records=history_records
        )
    
    except Exception as e:
        print(f"❌ History error: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"History error: {str(e)}"
        )


@app.get("/docs", tags=["Documentation"])
async def api_docs():
    """Swagger API documentation"""
    return JSONResponse(content={"message": "API docs available at /docs"})


@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow(),
        "service": "Healthcare Fraud Detection API"
    }


# Mount frontend static files AFTER all API routes
frontend_path = Path(__file__).parent.parent / "frontend"
if frontend_path.exists():
    app.mount("/", StaticFiles(directory=str(frontend_path), html=True), name="static")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
