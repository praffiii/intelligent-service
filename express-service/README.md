# Express.js Integration Service

Express.js service yang menjadi penghubung antara client dan FastAPI Python ML Service.

## Setup

```bash
npm install
```

## Menjalankan Service

Pastikan FastAPI service berjalan di port `3121`, lalu jalankan Express.js:

```bash
npm run dev
```

Atau mode biasa:

```bash
npm start
```

Service berjalan di:

```text
http://localhost:3122
```

## Environment Variables

| Variable | Default | Keterangan |
| --- | --- | --- |
| `PORT` | `3122` | Port Express.js service |
| `PYTHON_SERVICE_URL` | `http://localhost:3121` | URL FastAPI service |
| `PYTHON_AUTH_USERNAME` | `admin` | Username untuk mengambil JWT token |
| `PYTHON_AUTH_PASSWORD` | `change-me` | Password untuk mengambil JWT token |
| `REQUEST_TIMEOUT_MS` | `5000` | Timeout request ke FastAPI |
| `CIRCUIT_FAILURE_THRESHOLD` | `3` | Jumlah gagal sebelum circuit open |
| `CIRCUIT_RESET_TIMEOUT_MS` | `30000` | Waktu tunggu sebelum half-open |

## Endpoint

- `GET /health`
- `POST /api/salary-prediction`
- `POST /api/salary-prediction/batch`
- `GET /api/circuit-breaker`

## Contoh Request

```json
{
  "rating": 4.1,
  "size": "1001 to 5000 employees",
  "type_of_ownership": "Company - Private",
  "industry": "Information Technology",
  "sector": "Technology",
  "revenue": "$1 to $5 billion (USD)",
  "job_title": "Data Scientist",
  "location": "New York, NY"
}
```

## Contoh Response

```json
{
  "service": "express-integration-service",
  "status": "success",
  "data": {
    "predicted_salary": 97225,
    "currency": "USD",
    "unit": "yearly",
    "cached": false
  },
  "source": {
    "ml_service": "fastapi-python-ml-service",
    "model": "RandomForestRegressor"
  }
}
```
