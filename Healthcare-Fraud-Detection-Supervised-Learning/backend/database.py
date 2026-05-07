"""
SQLite database setup and ORM models
"""
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, JSON, Text, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os
from backend.config import DATABASE_URL, DATABASE_PATH

# Create database engine
engine = create_engine(
    f"sqlite:///{DATABASE_PATH}",
    connect_args={"check_same_thread": False},
    echo=False
)

# Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for all models
Base = declarative_base()


class Prediction(Base):
    """Model for storing individual predictions"""
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True)
    provider_id = Column(String(50), index=True)
    fraud_probability = Column(Float)
    fraud_label = Column(String(20))  # FRAUD or NOT_FRAUD
    top_risk_factors = Column(JSON)  # Store as JSON
    confidence_score = Column(Float)
    threshold_used = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)

    class Config:
        orm_mode = True


class BatchJob(Base):
    """Model for storing batch processing jobs"""
    __tablename__ = "batch_jobs"

    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(String(100), unique=True, index=True)
    job_name = Column(String(255))
    status = Column(String(50))  # PENDING, PROCESSING, COMPLETED, FAILED
    total_providers = Column(Integer, default=0)
    fraud_count = Column(Integer, default=0)
    clean_count = Column(Integer, default=0)
    fraud_rate = Column(Float, default=0.0)
    results_json = Column(JSON)  # Store full results
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    completed_at = Column(DateTime, nullable=True)

    class Config:
        orm_mode = True


class ModelMetadata(Base):
    """Store model version and performance metrics"""
    __tablename__ = "model_metadata"

    id = Column(Integer, primary_key=True, index=True)
    model_name = Column(String(100), unique=True)
    model_path = Column(String(255))
    version = Column(String(50))
    accuracy = Column(Float)
    precision = Column(Float)
    recall = Column(Float)
    f1_score = Column(Float)
    auc_score = Column(Float, nullable=True)
    training_date = Column(DateTime)
    hyperparameters = Column(JSON)
    feature_count = Column(Integer)
    is_active = Column(Boolean, default=True)

    class Config:
        orm_mode = True


def get_db():
    """Dependency injection for database sessions"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Initialize database tables"""
    Base.metadata.create_all(bind=engine)
    print("✅ Database initialized successfully")


if __name__ == "__main__":
    init_db()
