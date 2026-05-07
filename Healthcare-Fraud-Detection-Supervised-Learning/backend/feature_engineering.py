"""
Feature engineering module for provider-level aggregation
Converts raw claims data into provider-level features for model input
"""
import pandas as pd
import numpy as np
from datetime import datetime
from typing import List, Dict, Tuple
from backend.schemas import InpatientClaim, OutpatientClaim


def parse_claim_date(date_str: str) -> datetime:
    """Parse claim date from string"""
    try:
        return datetime.strptime(date_str, "%Y-%m-%d")
    except:
        return datetime.now()


def aggregate_inpatient_claims(claims: List[InpatientClaim]) -> Dict:
    """
    Aggregate inpatient claim data into features
    """
    if not claims:
        return {
            'IP_Claims_Total': 0,
            'Inpatient_Visits': 0,
            'Avg_IP_Claim': 0,
            'Avg_IP_Claims_Per_Month': 0,
            'Std_IP_Claims_Per_Month': 0,
            'Max_IP_Claims_Per_Month': 0,
            'Min_IP_Claims_Per_Month': 0,
            'IP_Claim_Days_Span': 0,
            'Unique_IP_Diagnosis_Codes': 0,
            'Unique_IP_Procedure_Codes': 0,
            'IP_Claim_Concentration': 0
        }

    amounts = [c.claim_amount for c in claims]
    total_amount = sum(amounts)
    num_claims = len(claims)

    # Date span
    dates = [parse_claim_date(c.admission_date) for c in claims]
    date_span = (max(dates) - min(dates)).days if dates else 0

    # Monthly aggregation
    monthly_claims = {}
    for claim in claims:
        month_key = parse_claim_date(claim.admission_date).strftime("%Y-%m")
        if month_key not in monthly_claims:
            monthly_claims[month_key] = 0
        monthly_claims[month_key] += claim.claim_amount

    monthly_amounts = list(monthly_claims.values()) if monthly_claims else [0]

    # Concentration (Herfindahl index)
    if total_amount > 0:
        concentrations = [(amt / total_amount) ** 2 for amt in amounts]
        concentration = sum(concentrations)
    else:
        concentration = 0

    return {
        'IP_Claims_Total': total_amount,
        'Inpatient_Visits': num_claims,
        'Avg_IP_Claim': total_amount / num_claims if num_claims > 0 else 0,
        'Avg_IP_Claims_Per_Month': sum(monthly_amounts) / len(monthly_amounts) if monthly_amounts else 0,
        'Std_IP_Claims_Per_Month': float(np.std(monthly_amounts)) if monthly_amounts else 0,
        'Max_IP_Claims_Per_Month': max(monthly_amounts) if monthly_amounts else 0,
        'Min_IP_Claims_Per_Month': min(monthly_amounts) if monthly_amounts else 0,
        'IP_Claim_Days_Span': date_span,
        'Unique_IP_Diagnosis_Codes': len(set(c.diagnosis_code for c in claims)),
        'Unique_IP_Procedure_Codes': len(set(c.procedure_code for c in claims if c.procedure_code)),
        'IP_Claim_Concentration': concentration
    }


def aggregate_outpatient_claims(claims: List[OutpatientClaim]) -> Dict:
    """
    Aggregate outpatient claim data into features
    """
    if not claims:
        return {
            'OP_Claims_Total': 0,
            'Outpatient_Visits': 0,
            'Avg_OP_Claim': 0,
            'Avg_OP_Claims_Per_Month': 0,
            'Std_OP_Claims_Per_Month': 0,
            'Max_OP_Claims_Per_Month': 0,
            'Min_OP_Claims_Per_Month': 0,
            'OP_Claim_Days_Span': 0,
            'Unique_OP_Diagnosis_Codes': 0,
            'OP_Claim_Concentration': 0
        }

    amounts = [c.claim_amount for c in claims]
    total_amount = sum(amounts)
    num_claims = len(claims)

    # Date span
    dates = [parse_claim_date(c.service_date) for c in claims]
    date_span = (max(dates) - min(dates)).days if dates else 0

    # Monthly aggregation
    monthly_claims = {}
    for claim in claims:
        month_key = parse_claim_date(claim.service_date).strftime("%Y-%m")
        if month_key not in monthly_claims:
            monthly_claims[month_key] = 0
        monthly_claims[month_key] += claim.claim_amount

    monthly_amounts = list(monthly_claims.values()) if monthly_claims else [0]

    # Concentration
    if total_amount > 0:
        concentrations = [(amt / total_amount) ** 2 for amt in amounts]
        concentration = sum(concentrations)
    else:
        concentration = 0

    return {
        'OP_Claims_Total': total_amount,
        'Outpatient_Visits': num_claims,
        'Avg_OP_Claim': total_amount / num_claims if num_claims > 0 else 0,
        'Avg_OP_Claims_Per_Month': sum(monthly_amounts) / len(monthly_amounts) if monthly_amounts else 0,
        'Std_OP_Claims_Per_Month': float(np.std(monthly_amounts)) if monthly_amounts else 0,
        'Max_OP_Claims_Per_Month': max(monthly_amounts) if monthly_amounts else 0,
        'Min_OP_Claims_Per_Month': min(monthly_amounts) if monthly_amounts else 0,
        'OP_Claim_Days_Span': date_span,
        'Unique_OP_Diagnosis_Codes': len(set(c.diagnosis_code for c in claims)),
        'OP_Claim_Concentration': concentration
    }


def engineer_provider_features(
    provider_id: str,
    inpatient_claims: List[InpatientClaim],
    outpatient_claims: List[OutpatientClaim]
) -> Tuple[Dict, pd.DataFrame]:
    """
    Engineer all provider-level features from raw claims
    
    Returns:
        - Dictionary of feature values
        - DataFrame with single row (for model input)
    """
    # Aggregate inpatient claims
    ip_features = aggregate_inpatient_claims(inpatient_claims)
    
    # Aggregate outpatient claims
    op_features = aggregate_outpatient_claims(outpatient_claims)
    
    # Combine base features
    features = {**ip_features, **op_features}
    
    # Total reimbursed
    features['Total_Reimbursed'] = features['IP_Claims_Total'] + features['OP_Claims_Total']
    
    # Claim ratios
    total_claims = features['IP_Claims_Total'] + features['OP_Claims_Total']
    if features['IP_Claims_Total'] > 0 and features['OP_Claims_Total'] > 0:
        features['Claim_Ratio'] = features['IP_Claims_Total'] / features['OP_Claims_Total']
    else:
        features['Claim_Ratio'] = 0
    
    features['Claim_Ratio_IP_to_OP'] = features['IP_Claims_Total'] / features['OP_Claims_Total'] if features['OP_Claims_Total'] > 0 else 0
    features['Claim_Ratio_OP_to_Total'] = features['OP_Claims_Total'] / total_claims if total_claims > 0 else 0
    
    # Visit ratios
    total_visits = features['Inpatient_Visits'] + features['Outpatient_Visits']
    features['Total_Visits'] = total_visits
    features['IP_to_Total_Visit_Ratio'] = features['Inpatient_Visits'] / total_visits if total_visits > 0 else 0
    features['OP_to_Total_Visit_Ratio'] = features['Outpatient_Visits'] / total_visits if total_visits > 0 else 0
    
    # Create DataFrame
    df = pd.DataFrame([features])
    
    return features, df
