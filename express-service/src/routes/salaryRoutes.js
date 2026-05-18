const express = require('express');
const {
  batchPredictSalary,
  getCircuitState,
  predictSalary,
} = require('../services/pythonService');

const router = express.Router();

function buildSuccessResponse(data) {
  return {
    service: 'express-integration-service',
    status: 'success',
    data,
    source: {
      ml_service: 'fastapi-python-ml-service',
      model: 'RandomForestRegressor',
    },
    circuit_breaker: getCircuitState(),
  };
}

function handleServiceError(error, res) {
  return res.status(error.statusCode || 500).json({
    service: 'express-integration-service',
    status: 'error',
    message: error.message || 'Internal server error',
    details: error.details,
    circuit_state: error.circuitState || getCircuitState().state,
  });
}

router.post('/salary-prediction', async (req, res) => {
  try {
    const prediction = await predictSalary(req.body);
    return res.json(buildSuccessResponse(prediction));
  } catch (error) {
    return handleServiceError(error, res);
  }
});

router.post('/salary-prediction/batch', async (req, res) => {
  try {
    const items = Array.isArray(req.body) ? req.body : req.body.items;

    if (!Array.isArray(items) || items.length === 0) {
      return res.status(400).json({
        service: 'express-integration-service',
        status: 'error',
        message: 'Request body must contain a non-empty items array',
      });
    }

    const predictions = await batchPredictSalary(items);
    return res.json(buildSuccessResponse(predictions));
  } catch (error) {
    return handleServiceError(error, res);
  }
});

router.get('/circuit-breaker', (req, res) => {
  return res.json({
    service: 'express-integration-service',
    status: 'success',
    circuit_breaker: getCircuitState(),
  });
});

module.exports = router;
