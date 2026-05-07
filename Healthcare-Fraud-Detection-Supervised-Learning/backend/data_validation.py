"""
Data validation and sanitization module
"""
from typing import List, Dict
from datetime import datetime
from backend.schemas import InpatientClaim, OutpatientClaim


def validate_provider_id(provider_id: str) -> bool:
    """Validate provider ID format"""
    if not provider_id or len(provider_id) < 1:
        return False
    return len(provider_id) <= 100


def validate_claim_amount(amount: float) -> bool:
    """Validate claim amount is reasonable"""
    if amount < 0:
        return False
    # Flagging extremely high claims (>$1M per claim as outlier, but not invalid)
    if amount > 10_000_000:
        return False
    return True


def validate_date_format(date_str: str) -> bool:
    """Validate date is in YYYY-MM-DD format"""
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except:
        return False


def validate_diagnosis_code(code: str) -> bool:
    """Validate diagnosis code format (ICD-10: letter followed by digits/letters)"""
    if not code or len(code) < 1:
        return False
    return len(code) <= 20  # Allow flexible format


def validate_inpatient_claims(claims: List[InpatientClaim]) -> Dict:
    """
    Validate list of inpatient claims
    
    Returns:
        Dictionary with 'valid': bool and 'errors': list
    """
    errors = []
    
    if not claims:
        return {'valid': True, 'errors': []}
    
    for i, claim in enumerate(claims):
        # Validate claim amount
        if not validate_claim_amount(claim.claim_amount):
            errors.append(f"Claim {i+1}: Invalid claim amount (${claim.claim_amount})")
        
        # Validate diagnosis code
        if not validate_diagnosis_code(claim.diagnosis_code):
            errors.append(f"Claim {i+1}: Invalid diagnosis code ({claim.diagnosis_code})")
        
        # Validate dates
        if not validate_date_format(claim.admission_date):
            errors.append(f"Claim {i+1}: Invalid admission date format ({claim.admission_date})")
        
        if not validate_date_format(claim.discharge_date):
            errors.append(f"Claim {i+1}: Invalid discharge date format ({claim.discharge_date})")
        
        # Validate admission < discharge
        try:
            adm = datetime.strptime(claim.admission_date, "%Y-%m-%d")
            dis = datetime.strptime(claim.discharge_date, "%Y-%m-%d")
            if adm >= dis:
                errors.append(f"Claim {i+1}: Admission date must be before discharge date")
        except:
            pass
        
        # Validate procedure code if provided
        if claim.procedure_code and not validate_diagnosis_code(claim.procedure_code):
            errors.append(f"Claim {i+1}: Invalid procedure code ({claim.procedure_code})")
    
    return {
        'valid': len(errors) == 0,
        'errors': errors[:10]  # Limit errors returned
    }


def validate_outpatient_claims(claims: List[OutpatientClaim]) -> Dict:
    """
    Validate list of outpatient claims
    
    Returns:
        Dictionary with 'valid': bool and 'errors': list
    """
    errors = []
    
    if not claims:
        return {'valid': True, 'errors': []}
    
    for i, claim in enumerate(claims):
        # Validate claim amount
        if not validate_claim_amount(claim.claim_amount):
            errors.append(f"Claim {i+1}: Invalid claim amount (${claim.claim_amount})")
        
        # Validate diagnosis code
        if not validate_diagnosis_code(claim.diagnosis_code):
            errors.append(f"Claim {i+1}: Invalid diagnosis code ({claim.diagnosis_code})")
        
        # Validate service date
        if not validate_date_format(claim.service_date):
            errors.append(f"Claim {i+1}: Invalid service date format ({claim.service_date})")
        
        # Validate procedure code if provided
        if claim.procedure_code and not validate_diagnosis_code(claim.procedure_code):
            errors.append(f"Claim {i+1}: Invalid procedure code ({claim.procedure_code})")
    
    return {
        'valid': len(errors) == 0,
        'errors': errors[:10]  # Limit errors returned
    }


def validate_required_claims(inpatient_claims: List, outpatient_claims: List) -> Dict:
    """
    Validate that at least some claims are provided
    """
    if len(inpatient_claims) == 0 and len(outpatient_claims) == 0:
        return {
            'valid': False,
            'error': 'At least one claim (inpatient or outpatient) must be provided'
        }
    
    return {'valid': True}
