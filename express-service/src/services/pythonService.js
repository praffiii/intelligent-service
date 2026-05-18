require('dotenv').config();

const axios = require('axios');
const CircuitBreaker = require('../utils/circuitBreaker');

const PYTHON_SERVICE_URL = process.env.PYTHON_SERVICE_URL || 'http://localhost:3121';
const PYTHON_AUTH_USERNAME = process.env.PYTHON_AUTH_USERNAME || 'admin';
const PYTHON_AUTH_PASSWORD = process.env.PYTHON_AUTH_PASSWORD || 'change-me';
const REQUEST_TIMEOUT_MS = Number(process.env.REQUEST_TIMEOUT_MS || 5000);

const circuitBreaker = new CircuitBreaker({
  failureThreshold: Number(process.env.CIRCUIT_FAILURE_THRESHOLD || 3),
  resetTimeoutMs: Number(process.env.CIRCUIT_RESET_TIMEOUT_MS || 30000),
});

let tokenCache = {
  accessToken: null,
  createdAt: null,
};

const client = axios.create({
  baseURL: PYTHON_SERVICE_URL,
  timeout: REQUEST_TIMEOUT_MS,
});

function ensureCircuitAllowsRequest() {
  if (!circuitBreaker.canRequest()) {
    const error = new Error('Python ML service is currently unavailable');
    error.circuitState = circuitBreaker.getState().state;
    error.statusCode = 503;
    throw error;
  }
}

async function getAuthToken() {
  if (tokenCache.accessToken) {
    return tokenCache.accessToken;
  }

  const formData = new URLSearchParams();
  formData.append('username', PYTHON_AUTH_USERNAME);
  formData.append('password', PYTHON_AUTH_PASSWORD);
  formData.append('grant_type', 'password');

  const response = await client.post('/auth/token', formData, {
    headers: {
      'Content-Type': 'application/x-www-form-urlencoded',
    },
  });

  tokenCache = {
    accessToken: response.data.access_token,
    createdAt: Date.now(),
  };

  return tokenCache.accessToken;
}

async function callPythonService(endpoint, payload) {
  ensureCircuitAllowsRequest();

  try {
    const token = await getAuthToken();
    const response = await client.post(endpoint, payload, {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    });

    circuitBreaker.recordSuccess();
    return response.data;
  } catch (error) {
    if (error.response && error.response.status === 401) {
      tokenCache = { accessToken: null, createdAt: null };
    }

    circuitBreaker.recordFailure();
    const serviceError = new Error('Failed to call Python ML service');
    serviceError.statusCode = error.response?.status || 503;
    serviceError.circuitState = circuitBreaker.getState().state;
    serviceError.details = error.response?.data || error.message;
    throw serviceError;
  }
}

async function predictSalary(payload) {
  return callPythonService('/predict', payload);
}

async function batchPredictSalary(items) {
  return callPythonService('/batch-predict', { items });
}

function getCircuitState() {
  return circuitBreaker.getState();
}

module.exports = {
  predictSalary,
  batchPredictSalary,
  getCircuitState,
};
