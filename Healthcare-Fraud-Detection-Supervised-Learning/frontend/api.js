/**
 * API client for Healthcare Fraud Detection System
 * Provides helper functions to call backend REST API
 */

const API_BASE_URL = 'http://localhost:8000/api';

/**
 * Make a single provider fraud prediction
 * @param {Object} data - Provider request data
 * @returns {Promise<Object>} Prediction response
 */
async function predictSingle(data) {
    const response = await fetch(`${API_BASE_URL}/predict/single`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(data)
    });

    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Prediction failed');
    }

    return await response.json();
}

/**
 * Process multiple providers in a batch
 * @param {Object} data - Batch request data
 * @returns {Promise<Object>} Batch processing response
 */
async function predictBatch(data) {
    const response = await fetch(`${API_BASE_URL}/predict/batch`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(data)
    });

    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Batch processing failed');
    }

    return await response.json();
}

/**
 * Get dashboard summary statistics
 * @returns {Promise<Object>} Dashboard summary
 */
async function getDashboardSummary() {
    const response = await fetch(`${API_BASE_URL}/dashboard/summary`, {
        method: 'GET',
        headers: {
            'Content-Type': 'application/json'
        }
    });

    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Failed to fetch dashboard summary');
    }

    return await response.json();
}

/**
 * Get paginated prediction history
 * @param {number} page - Page number
 * @param {number} limit - Records per page
 * @param {boolean} fraudOnly - Filter fraud cases only
 * @param {string} providerId - Filter by provider ID
 * @returns {Promise<Object>} History response
 */
async function getHistory(page = 1, limit = 50, fraudOnly = false, providerId = null) {
    let url = `${API_BASE_URL}/history?page=${page}&limit=${limit}`;
    
    if (fraudOnly) {
        url += `&fraud_only=true`;
    }
    
    if (providerId) {
        url += `&provider_id=${encodeURIComponent(providerId)}`;
    }

    const response = await fetch(url, {
        method: 'GET',
        headers: {
            'Content-Type': 'application/json'
        }
    });

    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Failed to fetch history');
    }

    return await response.json();
}

/**
 * Check API health
 * @returns {Promise<Object>} Health status
 */
async function checkHealth() {
    try {
        const response = await fetch('http://localhost:8000/', {
            method: 'GET'
        });
        return response.ok;
    } catch (e) {
        return false;
    }
}
