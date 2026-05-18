# Python ML Service

FastAPI service untuk prediksi salary berdasarkan dataset Kaggle Glassdoor Jobs.

## Dataset

Download dataset dari Kaggle:

```text
https://www.kaggle.com/datasets/thedevastator/jobs-dataset-from-glassdoor
```

Simpan file CSV sebagai:

```text
data/glassdoor_jobs.csv
```

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Training Model

```bash
python scripts/train_model.py
```

Output model akan dibuat di:

```text
models/salary_model.pkl
```

## Fitur Model

Fitur yang digunakan:

- `Rating`
- `Size`
- `Type of ownership`
- `Industry`
- `Sector`
- `Revenue`
- `Job Title`
- `Location`

Target prediksi:

- `average_salary`, hasil cleaning dari kolom `Salary Estimate`.

## Environment Variables

Salin `.env.example` menjadi `.env` jika ingin mengubah konfigurasi lokal.

| Variable | Default | Keterangan |
| --- | --- | --- |
| `DEMO_USERNAME` | `admin` | Username demo untuk JWT |
| `DEMO_PASSWORD` | `change-me` | Password demo untuk JWT |
| `JWT_SECRET_KEY` | `change-me-before-production` | Secret key JWT |
| `REDIS_HOST` | `localhost` | Host Redis |
| `REDIS_PORT` | `6379` | Port Redis |
| `REDIS_DB` | `0` | Database Redis |
| `CACHE_TTL_SECONDS` | `3600` | TTL cache prediksi |

## Menjalankan FastAPI Service

Pastikan model sudah tersedia di `models/salary_model.pkl`, lalu jalankan:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 3121 --reload
```

Swagger UI tersedia di:

```text
http://localhost:3121/docs
```

## Demo Authentication

Ambil token melalui Swagger UI dengan tombol **Authorize**:

```text
username: admin
password: change-me
```

Atau panggil endpoint `POST /auth/token` menggunakan form field `username` dan `password`.

Untuk mengganti kredensial demo dan JWT secret, set environment variable `DEMO_USERNAME`, `DEMO_PASSWORD`, dan `JWT_SECRET_KEY`.

Gunakan token untuk endpoint prediksi:

```http
Authorization: Bearer <token>
```

## Endpoint

- `GET /health`
- `POST /auth/token`
- `POST /predict`
- `POST /batch-predict`
- `GET /model/metadata`
