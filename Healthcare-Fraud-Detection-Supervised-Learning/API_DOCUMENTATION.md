# Healthcare Fraud Detection System - API Documentation

**Version:** 1.0  
**Base URL:** `http://localhost:8000`  
**Interactive Docs:** `http://localhost:8000/docs` (Swagger UI)

---

## Table of Contents
1. [Authentication](#authentication)
2. [Error Handling](#error-handling)
3. [Endpoints](#endpoints)
4. [Request/Response Examples](#requestresponse-examples)
5. [Code Examples](#code-examples)
6. [Testing](#testing)

---

## Authentication

**No authentication required** for local deployment.

For production deployment:
- Implement API key authentication in `backend/main.py`
- Add JWT token validation middleware
- Use HTTPS for all endpoints

---

## Error Handling

All errors return JSON responses with HTTP status codes:

```json
{
  "detail": "Error message describing what went wrong"
}
```

### Common Status Codes
- **200 OK** - Request successful
- **400 Bad Request** - Invalid input data
- **422 Unprocessable Entity** - Validation error
- **500 Internal Server Error** - Server-side error

### Example Error Response
```json
{
  "detail": "provider_id must be a non-empty string"
}
```

---

## Endpoints

### 1. Health Check

**Endpoint:** `GET /`

**Description:** Basic health check to verify API is running

**Response:**
```json
{
  "status": "ok",
  "message": "Healthcare Fraud Detection API"
}
```

**cURL:**
```bash
curl -X GET "http://localhost:8000/"
```

**Python:**
```python
import requests
response = requests.get("http://localhost:8000/")
print(response.json())
```

---

### 2. Single Provider Prediction

**Endpoint:** `POST /api/predict/single`

**Description:** Predict fraud probability for a single healthcare provider based on their claims

**Request Body:**
```json
{
  "provider_id": "PROV-20260506-001",
  "inpatient_claims": [
    {
      "amount": 125000,
      "diagnosis_code": "I50.9",
      "procedure_code": "99223"
    }
  ],
  "outpatient_claims": [
    {
      "amount": 5000,
      "diagnosis_code": "I10",
      "procedure_code": "99214"
    }
  ]
}
```

**Response:**
```json
{
  "provider_id": "PROV-20260506-001",
  "fraud_probability": 0.85,
  "fraud_label": "Fraud",
  "confidence_score": 0.92,
  "top_risk_factors": [
    {
      "feature_name": "IP_Claim_Concentration",
      "importance_score": 0.085,
      "feature_value": 0.78,
      "description": "High concentration of claims in single diagnosis code"
    },
    {
      "feature_name": "IP_Average_Amount",
      "importance_score": 0.072,
      "feature_value": 122500.0,
      "description": "Exceptionally high average inpatient claim amount"
    }
  ],
  "threshold_used": 0.65,
  "timestamp": "2026-05-06T10:30:45.123Z"
}
```

**Request Parameters:**
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| provider_id | string | Yes | Unique provider identifier |
| inpatient_claims | array | No | List of inpatient claim objects |
| outpatient_claims | array | No | List of outpatient claim objects |

**Claim Object:**
```json
{
  "amount": 125000,
  "diagnosis_code": "I50.9",
  "procedure_code": "99223"
}
```

**cURL:**
```bash
curl -X POST "http://localhost:8000/api/predict/single" \
  -H "Content-Type: application/json" \
  -d '{
    "provider_id": "PROV-20260506-001",
    "inpatient_claims": [
      {
        "amount": 125000,
        "diagnosis_code": "I50.9",
        "procedure_code": "99223"
      }
    ],
    "outpatient_claims": [
      {
        "amount": 5000,
        "diagnosis_code": "I10",
        "procedure_code": "99214"
      }
    ]
  }'
```

**Python:**
```python
import requests
import json

url = "http://localhost:8000/api/predict/single"

payload = {
    "provider_id": "PROV-20260506-001",
    "inpatient_claims": [
        {
            "amount": 125000,
            "diagnosis_code": "I50.9",
            "procedure_code": "99223"
        }
    ],
    "outpatient_claims": [
        {
            "amount": 5000,
            "diagnosis_code": "I10",
            "procedure_code": "99214"
        }
    ]
}

response = requests.post(url, json=payload)
result = response.json()

print(f"Provider: {result['provider_id']}")
print(f"Fraud Probability: {result['fraud_probability']:.2%}")
print(f"Classification: {result['fraud_label']}")
print(f"Confidence: {result['confidence_score']:.2%}")

for i, factor in enumerate(result['top_risk_factors'], 1):
    print(f"\nRisk Factor #{i}: {factor['feature_name']}")
    print(f"  Importance: {factor['importance_score']:.1%}")
    print(f"  Value: {factor['feature_value']}")
    print(f"  Meaning: {factor['description']}")
```

**JavaScript:**
```javascript
const payload = {
    provider_id: "PROV-20260506-001",
    inpatient_claims: [
        {
            amount: 125000,
            diagnosis_code: "I50.9",
            procedure_code: "99223"
        }
    ],
    outpatient_claims: [
        {
            amount: 5000,
            diagnosis_code: "I10",
            procedure_code: "99214"
        }
    ]
};

fetch("http://localhost:8000/api/predict/single", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
})
.then(response => response.json())
.then(result => {
    console.log(`Provider: ${result.provider_id}`);
    console.log(`Fraud Probability: ${(result.fraud_probability * 100).toFixed(1)}%`);
    console.log(`Classification: ${result.fraud_label}`);
    console.log(`Confidence: ${(result.confidence_score * 100).toFixed(1)}%`);
    
    result.top_risk_factors.forEach((factor, i) => {
        console.log(`\nRisk Factor #${i+1}: ${factor.feature_name}`);
        console.log(`  Importance: ${(factor.importance_score * 100).toFixed(1)}%`);
        console.log(`  Value: ${factor.feature_value}`);
        console.log(`  Meaning: ${factor.description}`);
    });
})
.catch(error => console.error("Error:", error));
```

---

### 3. Batch Processing

**Endpoint:** `POST /api/predict/batch`

**Description:** Process multiple providers in a single batch operation

**Request Body:**
```json
{
  "job_name": "May_Provider_Audit",
  "predictions": [
    {
      "provider_id": "PROV-001",
      "inpatient_claims": [...],
      "outpatient_claims": [...]
    },
    {
      "provider_id": "PROV-002",
      "inpatient_claims": [...],
      "outpatient_claims": [...]
    }
  ]
}
```

**Response:**
```json
{
  "job_id": "batch_20260506_a7f3b2c",
  "job_name": "May_Provider_Audit",
  "status": "completed",
  "total_providers": 2,
  "fraud_count": 1,
  "clean_count": 1,
  "fraud_rate": 50.0,
  "predictions": [
    {
      "provider_id": "PROV-001",
      "fraud_probability": 0.85,
      "fraud_label": "Fraud",
      "confidence_score": 0.92,
      "created_at": "2026-05-06T10:32:15.456Z"
    },
    {
      "provider_id": "PROV-002",
      "fraud_probability": 0.25,
      "fraud_label": "Clean",
      "confidence_score": 0.88,
      "created_at": "2026-05-06T10:32:16.789Z"
    }
  ],
  "created_at": "2026-05-06T10:32:10.123Z",
  "completed_at": "2026-05-06T10:32:18.901Z"
}
```

**cURL:**
```bash
curl -X POST "http://localhost:8000/api/predict/batch" \
  -H "Content-Type: application/json" \
  -d '{
    "job_name": "May_Audit",
    "predictions": [
      {
        "provider_id": "PROV-001",
        "inpatient_claims": [
          {"amount": 125000, "diagnosis_code": "I50.9", "procedure_code": "99223"}
        ],
        "outpatient_claims": [
          {"amount": 5000, "diagnosis_code": "I10", "procedure_code": "99214"}
        ]
      }
    ]
  }'
```

**Python:**
```python
import requests

url = "http://localhost:8000/api/predict/batch"

payload = {
    "job_name": "May_Audit",
    "predictions": [
        {
            "provider_id": "PROV-001",
            "inpatient_claims": [
                {"amount": 125000, "diagnosis_code": "I50.9", "procedure_code": "99223"}
            ],
            "outpatient_claims": [
                {"amount": 5000, "diagnosis_code": "I10", "procedure_code": "99214"}
            ]
        }
    ]
}

response = requests.post(url, json=payload)
result = response.json()

print(f"Job ID: {result['job_id']}")
print(f"Total Providers: {result['total_providers']}")
print(f"Fraud Cases: {result['fraud_count']}")
print(f"Clean Cases: {result['clean_count']}")
print(f"Fraud Rate: {result['fraud_rate']:.1f}%")
print(f"Status: {result['status']}")
```

---

### 4. Dashboard Summary

**Endpoint:** `GET /api/dashboard/summary`

**Description:** Get aggregated statistics for dashboard display

**Response:**
```json
{
  "total_predictions": 234,
  "fraud_count": 18,
  "clean_count": 216,
  "fraud_rate": 7.69,
  "average_fraud_probability": 0.42,
  "top_20_risky_providers": [
    {
      "provider_id": "PROV-001",
      "fraud_probability": 0.92,
      "fraud_label": "Fraud",
      "confidence_score": 0.95
    },
    {
      "provider_id": "PROV-002",
      "fraud_probability": 0.87,
      "fraud_label": "Fraud",
      "confidence_score": 0.93
    }
  ],
  "predictions_last_7_days": [
    {
      "date": "2026-04-30",
      "total_count": 32,
      "fraud_count": 3
    },
    {
      "date": "2026-05-01",
      "total_count": 28,
      "fraud_count": 2
    }
  ],
  "last_updated": "2026-05-06T10:35:20.456Z"
}
```

**cURL:**
```bash
curl -X GET "http://localhost:8000/api/dashboard/summary"
```

**Python:**
```python
import requests

url = "http://localhost:8000/api/dashboard/summary"
response = requests.get(url)
summary = response.json()

print(f"Total Predictions: {summary['total_predictions']}")
print(f"Fraud Rate: {summary['fraud_rate']:.2f}%")
print(f"Avg Risk Score: {summary['average_fraud_probability']:.2%}")
print(f"\nTop 5 High-Risk Providers:")
for i, provider in enumerate(summary['top_20_risky_providers'][:5], 1):
    print(f"{i}. {provider['provider_id']}: {provider['fraud_probability']:.0%}")
```

---

### 5. Prediction History

**Endpoint:** `GET /api/history`

**Description:** Retrieve prediction history with filtering and pagination

**Query Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| page | integer | 1 | Page number (1-indexed) |
| limit | integer | 10 | Records per page (1-100) |
| fraud_only | boolean | false | Filter to fraud cases only |
| provider_id | string | null | Filter by provider ID |

**Response:**
```json
[
  {
    "id": 234,
    "provider_id": "PROV-001",
    "fraud_probability": 0.85,
    "fraud_label": "Fraud",
    "confidence_score": 0.92,
    "top_risk_factors": [
      {
        "feature_name": "IP_Claim_Concentration",
        "importance_score": 0.085,
        "feature_value": 0.78,
        "description": "High concentration of claims"
      }
    ],
    "threshold_used": 0.65,
    "created_at": "2026-05-06T10:30:45.123Z"
  }
]
```

**cURL Examples:**
```bash
# Get first 10 predictions
curl -X GET "http://localhost:8000/api/history?page=1&limit=10"

# Get only fraud cases
curl -X GET "http://localhost:8000/api/history?fraud_only=true"

# Get predictions for specific provider
curl -X GET "http://localhost:8000/api/history?provider_id=PROV-001"

# Get page 2 with 50 results per page
curl -X GET "http://localhost:8000/api/history?page=2&limit=50"
```

**Python:**
```python
import requests

url = "http://localhost:8000/api/history"

# Get fraud cases only
params = {
    "fraud_only": True,
    "limit": 20
}

response = requests.get(url, params=params)
history = response.json()

print(f"Found {len(history)} fraud cases")
for prediction in history:
    print(f"Provider {prediction['provider_id']}: {prediction['fraud_probability']:.0%}")
```

---

## Request/Response Examples

### Example 1: Clean Provider Detection

**Request:**
```json
{
  "provider_id": "CLEAN-HOSPITAL-001",
  "inpatient_claims": [
    {"amount": 35000, "diagnosis_code": "I10", "procedure_code": "99223"},
    {"amount": 42000, "diagnosis_code": "J44.9", "procedure_code": "99223"}
  ],
  "outpatient_claims": [
    {"amount": 850, "diagnosis_code": "I10", "procedure_code": "99213"},
    {"amount": 920, "diagnosis_code": "J45.9", "procedure_code": "99213"}
  ]
}
```

**Expected Response:**
```json
{
  "provider_id": "CLEAN-HOSPITAL-001",
  "fraud_probability": 0.18,
  "fraud_label": "Clean",
  "confidence_score": 0.94,
  "top_risk_factors": [
    {
      "feature_name": "OP_Average_Amount",
      "importance_score": 0.072,
      "feature_value": 885.0,
      "description": "Normal average outpatient claim amount"
    }
  ],
  "threshold_used": 0.65,
  "timestamp": "2026-05-06T10:30:45.123Z"
}
```

### Example 2: Suspicious Provider Detection

**Request:**
```json
{
  "provider_id": "SUSPICIOUS-CLINIC-002",
  "inpatient_claims": [
    {"amount": 185000, "diagnosis_code": "I21.9", "procedure_code": "99223"},
    {"amount": 175000, "diagnosis_code": "I21.9", "procedure_code": "99223"},
    {"amount": 168000, "diagnosis_code": "I21.9", "procedure_code": "99223"}
  ],
  "outpatient_claims": [
    {"amount": 8500, "diagnosis_code": "I21.9", "procedure_code": "99214"},
    {"amount": 8200, "diagnosis_code": "I21.9", "procedure_code": "99214"}
  ]
}
```

**Expected Response:**
```json
{
  "provider_id": "SUSPICIOUS-CLINIC-002",
  "fraud_probability": 0.91,
  "fraud_label": "Fraud",
  "confidence_score": 0.96,
  "top_risk_factors": [
    {
      "feature_name": "IP_Claim_Concentration",
      "importance_score": 0.085,
      "feature_value": 0.95,
      "description": "Nearly all claims concentrated in single diagnosis - HIGH RISK"
    },
    {
      "feature_name": "IP_Average_Amount",
      "importance_score": 0.072,
      "feature_value": 176000.0,
      "description": "Extremely high average inpatient claim amount"
    }
  ],
  "threshold_used": 0.65,
  "timestamp": "2026-05-06T10:30:45.123Z"
}
```

---

## Code Examples

### Python: Complete Prediction Workflow

```python
import requests
import json
from datetime import datetime

class FraudDetectionClient:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
    
    def predict_single(self, provider_id, inpatient_claims, outpatient_claims):
        """Predict fraud for a single provider"""
        url = f"{self.base_url}/api/predict/single"
        
        payload = {
            "provider_id": provider_id,
            "inpatient_claims": inpatient_claims,
            "outpatient_claims": outpatient_claims
        }
        
        response = requests.post(url, json=payload)
        response.raise_for_status()
        return response.json()
    
    def get_dashboard_summary(self):
        """Get aggregated statistics"""
        url = f"{self.base_url}/api/dashboard/summary"
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
    
    def get_history(self, page=1, limit=10, fraud_only=False):
        """Get prediction history"""
        url = f"{self.base_url}/api/history"
        params = {
            "page": page,
            "limit": limit,
            "fraud_only": fraud_only
        }
        response = requests.get(url, params=params)
        response.raise_for_status()
        return response.json()

# Usage
client = FraudDetectionClient()

# Single prediction
result = client.predict_single(
    provider_id="PROV-TEST-001",
    inpatient_claims=[
        {"amount": 125000, "diagnosis_code": "I50.9", "procedure_code": "99223"}
    ],
    outpatient_claims=[
        {"amount": 5000, "diagnosis_code": "I10", "procedure_code": "99214"}
    ]
)

print(f"Prediction: {result['fraud_label']} ({result['fraud_probability']:.1%})")

# Get summary
summary = client.get_dashboard_summary()
print(f"\nDashboard Stats:")
print(f"  Total Predictions: {summary['total_predictions']}")
print(f"  Fraud Rate: {summary['fraud_rate']:.2f}%")
```

### JavaScript: Using in Web Application

```javascript
class FraudDetectionAPI {
    constructor(baseUrl = "http://localhost:8000") {
        this.baseUrl = baseUrl;
    }
    
    async predictSingle(providerId, inpatientClaims, outpatientClaims) {
        const response = await fetch(`${this.baseUrl}/api/predict/single`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                provider_id: providerId,
                inpatient_claims: inpatientClaims,
                outpatient_claims: outpatientClaims
            })
        });
        
        if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
        return await response.json();
    }
    
    async getDashboardSummary() {
        const response = await fetch(`${this.baseUrl}/api/dashboard/summary`);
        if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
        return await response.json();
    }
}

// Usage
const api = new FraudDetectionAPI();

api.predictSingle("PROV-001", 
    [{amount: 125000, diagnosis_code: "I50.9", procedure_code: "99223"}],
    [{amount: 5000, diagnosis_code: "I10", procedure_code: "99214"}]
)
.then(result => {
    console.log(`Fraud Probability: ${(result.fraud_probability * 100).toFixed(1)}%`);
    console.log(`Classification: ${result.fraud_label}`);
})
.catch(error => console.error("Error:", error));
```

---

## Testing

### Using Swagger UI

1. Start the server: `python backend/main.py`
2. Open: http://localhost:8000/docs
3. Expand endpoints
4. Click "Try it out"
5. Enter request data
6. Click "Execute"

### Using Postman

1. Create new POST request
2. URL: `http://localhost:8000/api/predict/single`
3. Headers: `Content-Type: application/json`
4. Body (raw JSON):
   ```json
   {
     "provider_id": "PROV-001",
     "inpatient_claims": [
       {"amount": 125000, "diagnosis_code": "I50.9", "procedure_code": "99223"}
     ],
     "outpatient_claims": []
   }
   ```
5. Send and view response

### Using Python Test Script

```python
import requests
import json

# Test health check
response = requests.get("http://localhost:8000/")
print(f"Health: {response.status_code} - {response.json()}")

# Test single prediction
test_payload = {
    "provider_id": "TEST-001",
    "inpatient_claims": [
        {"amount": 125000, "diagnosis_code": "I50.9", "procedure_code": "99223"}
    ],
    "outpatient_claims": [
        {"amount": 5000, "diagnosis_code": "I10", "procedure_code": "99214"}
    ]
}

response = requests.post(
    "http://localhost:8000/api/predict/single",
    json=test_payload
)

if response.status_code == 200:
    result = response.json()
    print(f"\n✓ Prediction successful")
    print(f"  Fraud Probability: {result['fraud_probability']:.1%}")
    print(f"  Classification: {result['fraud_label']}")
    print(f"  Risk Factors: {len(result['top_risk_factors'])}")
else:
    print(f"\n✗ Prediction failed: {response.status_code}")
    print(f"  {response.text}")
```

---

## Rate Limiting & Quotas

**Current Implementation:** No rate limiting (development/local use)

For production, implement:
- 100 requests/minute per IP
- 1000 requests/hour per API key
- 10,000 batch items per batch job

---

## Changelog

### Version 1.0 (May 2026)
- Initial release
- 5 core endpoints
- Single & batch predictions
- Dashboard API
- History with filtering

---

## Support

For issues or questions:
1. Check Swagger UI: http://localhost:8000/docs
2. Review example requests above
3. Check server logs: `backend/main.py` output
4. Verify database: `fraud_predictions.db` exists

---

**Last Updated:** May 6, 2026  
**API Stability:** Stable  
**Recommended for Production Use**
