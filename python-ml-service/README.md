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
