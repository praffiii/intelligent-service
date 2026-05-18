# Intelligent Service

Sistem microservice terintegrasi untuk prediksi salary menggunakan dataset Kaggle **Salary Prediction / Jobs Dataset from Glassdoor**.

Project ini terdiri dari:

- **Python ML Service** menggunakan FastAPI, scikit-learn, joblib, JWT, dan Redis caching.
- **Express.js Integration Service** yang memanggil endpoint FastAPI dan menerapkan circuit breaker sederhana.

## Dataset

Dataset yang digunakan:

```text
https://www.kaggle.com/datasets/thedevastator/jobs-dataset-from-glassdoor
```

Simpan dataset sebagai:

```text
python-ml-service/data/glassdoor_jobs.csv
```

Dataset tidak disertakan di repository karena berasal dari Kaggle.

## Arsitektur

```text
Client
  |
  v
Express.js Integration Service :3122
  |
  | POST /predict atau /batch-predict
  v
FastAPI Python ML Service :3121
  |
  | joblib model + Redis cache
  v
scikit-learn RandomForestRegressor
```

## Port

| Service | Port |
| --- | --- |
| FastAPI Python ML Service | `3121` |
| Express.js Integration Service | `3122` |
| Redis | `6379` |

## Setup Python ML Service

```bash
cd python-ml-service
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Copy environment file:

```bash
cp .env.example .env
```

Train model:

```bash
python scripts/train_model.py
```

Output model:

```text
python-ml-service/models/salary_model.pkl
```

## Setup Express.js Service

```bash
cd express-service
npm install
cp .env.example .env
```

## Setup Concurrent Runner

Dari folder `intelligent-service/`:

```bash
npm install
```

Jalankan FastAPI dan Express.js sekaligus:

```bash
npm run dev
```

Service akan tersedia di:

- FastAPI: `http://localhost:3121`
- Swagger UI: `http://localhost:3121/docs`
- Express.js: `http://localhost:3122`

## Redis

Redis digunakan sebagai cache hasil prediksi. Jika Redis tidak berjalan, service tetap berjalan dan prediksi tetap bisa dilakukan tanpa cache.

Menggunakan Docker:

```bash
docker run -d --name intelligent-service-redis -p 6379:6379 redis:7
```

Cek Redis:

```bash
docker exec -it intelligent-service-redis redis-cli ping
```

Expected output:

```text
PONG
```

## FastAPI Endpoint

| Method | Endpoint | Auth | Keterangan |
| --- | --- | --- | --- |
| GET | `/health` | Tidak | Health check service |
| POST | `/auth/token` | Tidak | Ambil JWT token |
| POST | `/predict` | Ya | Prediksi salary satu data |
| POST | `/batch-predict` | Ya | Prediksi salary banyak data |
| GET | `/model/metadata` | Ya | Metadata model |
| GET | `/docs` | Tidak | Swagger UI |

## Express.js Endpoint

| Method | Endpoint | Keterangan |
| --- | --- | --- |
| GET | `/health` | Health check Express service |
| POST | `/api/salary-prediction` | Memanggil FastAPI `/predict` |
| POST | `/api/salary-prediction/batch` | Memanggil FastAPI `/batch-predict` |
| GET | `/api/circuit-breaker` | Melihat state circuit breaker |

## Contoh Request Express

```bash
curl -X POST http://localhost:3122/api/salary-prediction \
  -H "Content-Type: application/json" \
  -d '{
    "rating": 4.1,
    "size": "1001 to 5000 employees",
    "type_of_ownership": "Company - Private",
    "industry": "Information Technology",
    "sector": "Technology",
    "revenue": "$1 to $5 billion (USD)",
    "job_title": "Data Scientist",
    "location": "New York, NY"
  }'
```

Contoh response:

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
  },
  "circuit_breaker": {
    "state": "CLOSED"
  }
}
```

## Model Machine Learning

Model yang digunakan adalah `RandomForestRegressor` dari `scikit-learn`.

Target prediksi:

- `average_salary`

Target dibuat dari cleaning kolom `Salary Estimate`, misalnya:

```text
$53K-$91K (Glassdoor est.) -> 72000
```

Fitur yang digunakan:

- `Rating`
- `Size`
- `Type of ownership`
- `Industry`
- `Sector`
- `Revenue`
- `Job Title`
- `Location`

Model disimpan menggunakan `joblib` di:

```text
python-ml-service/models/salary_model.pkl
```

## Circuit Breaker

Circuit breaker berada di Express.js service.

Aturan awal:

- Jika FastAPI gagal 3 kali berturut-turut, circuit menjadi `OPEN`.
- Saat `OPEN`, Express tidak langsung memanggil FastAPI.
- Setelah 30 detik, circuit mencoba lagi dalam state `HALF_OPEN`.
- Jika berhasil, state kembali `CLOSED`.

## Deliverables

- FastAPI ML service
- Express.js integration service
- Script training model
- JWT authentication
- Redis caching
- Circuit breaker sederhana
- Swagger UI otomatis
- Postman Collection
- Dokumentasi dataset dan model
