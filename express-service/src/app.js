require('dotenv').config();

const express = require('express');
const cors = require('cors');
const salaryRoutes = require('./routes/salaryRoutes');

const app = express();
const PORT = process.env.PORT || 3122;

app.use(cors());
app.use(express.json());

app.get('/health', (req, res) => {
  return res.json({
    service: 'express-integration-service',
    status: 'healthy',
    port: Number(PORT),
  });
});

app.use('/api', salaryRoutes);

app.use((req, res) => {
  return res.status(404).json({
    service: 'express-integration-service',
    status: 'error',
    message: 'Route not found',
  });
});

app.use((error, req, res, next) => {
  return res.status(500).json({
    service: 'express-integration-service',
    status: 'error',
    message: error.message || 'Internal server error',
  });
});

app.listen(PORT, () => {
  console.log(`Express integration service running on port ${PORT}`);
});
