# Intelligent Service

Sistem microservice terintegrasi untuk prediksi salary menggunakan dataset Kaggle **Salary Prediction / Jobs Dataset from Glassdoor**.

Project ini terdiri dari:

- **Python ML Service** menggunakan FastAPI, scikit-learn, joblib, JWT, dan Redis caching.
- **Express.js Integration Service** yang memanggil endpoint FastAPI dan menerapkan circuit breaker sederhana.

## Prerequisites

Pastikan environment memiliki tools berikut:

- Python 3.9 atau versi kompatibel lainnya
- Node.js dan npm
- Redis, opsional untuk caching
- Docker, opsional jika ingin menjalankan Redis melalui container
- Postman, opsional untuk testing API

## Clone dan Masuk Project

```bash
git clone <URL_REPOSITORY>
cd intelligent-service
```

Jika project sudah tersedia secara lokal, cukup masuk ke folder:

```bash
cd intelligent-service
```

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
Client / Postman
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

## Environment Variables

Setiap service memiliki file `.env.example`.

Copy file tersebut menjadi `.env` sebelum menjalankan service:

```bash
cp python-ml-service/.env.example python-ml-service/.env
cp express-service/.env.example express-service/.env
```

Catatan:

- File `.env` digunakan untuk konfigurasi lokal.
- File `.env` tidak boleh di-commit ke GitHub.
- Jika username/password FastAPI diubah, konfigurasi auth di Express juga harus disesuaikan.

## Setup Python ML Service

```bash
cd python-ml-service
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Train model:

```bash
python scripts/train_model.py
```

Output model:

```text
python-ml-service/models/salary_model.pkl
```

Kembali ke root project:

```bash
cd ..
```

## Setup Express.js Service

```bash
cd express-service
npm install
cd ..
```

## Setup Concurrent Runner

Dari folder root `intelligent-service/`:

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

Untuk menghentikan service:

```text
Ctrl + C
```

## Redis

Redis digunakan sebagai cache hasil prediksi. Jika Redis tidak berjalan, service tetap berjalan dan prediksi tetap bisa dilakukan tanpa cache.

### Menjalankan Redis dengan Docker

```bash
docker run -d --name intelligent-service-redis -p 6379:6379 redis:7
```

Jika container sudah pernah dibuat:

```bash
docker start intelligent-service-redis
```

Cek Redis:

```bash
docker exec -it intelligent-service-redis redis-cli ping
```

Expected output:

```text
PONG
```

Untuk menghentikan Redis:

```bash
docker stop intelligent-service-redis
```

### Membuktikan Redis Cache Berjalan

Kirim request prediksi yang sama dua kali melalui FastAPI atau Express.

Jika Redis berjalan, response kedua akan menunjukkan:

```json
"cached": true
```

Pada endpoint Express, field tersebut berada di:

```text
data.cached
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

### Authentication FastAPI

Endpoint `POST /auth/token` menggunakan format:

```text
application/x-www-form-urlencoded
```

Field yang dikirim:

| Key | Value default |
| --- | --- |
| `username` | `admin` |
| `password` | `change-me` |
| `grant_type` | `password` |

Swagger UI dapat menggunakan tombol **Authorize** dengan credential:

```text
username: admin
password: change-me
```

Setelah token didapat, endpoint protected menggunakan header:

```http
Authorization: Bearer <token>
```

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

## Testing API

### Swagger UI

Swagger UI tersedia di:

```text
http://localhost:3121/docs
```

Swagger digunakan untuk menguji endpoint FastAPI secara langsung.

### Postman Collection

Postman Collection tersedia di:

```text
postman/intelligent-service.postman_collection.json
```

Import file tersebut ke Postman untuk testing:

- FastAPI health check
- FastAPI auth token
- FastAPI predict
- FastAPI batch predict
- Express health check
- Express salary prediction
- Express batch prediction
- Circuit breaker state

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

Untuk melihat state circuit breaker:

```text
GET http://localhost:3122/api/circuit-breaker
```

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
