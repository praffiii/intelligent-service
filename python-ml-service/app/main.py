from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm

from app.auth import authenticate_user, create_access_token, verify_token
from app.cache import build_cache_key, get_cached_prediction, set_cached_prediction
from app.predictor import get_model_metadata, load_model, model_is_ready, predict_batch, predict_salary
from app.schemas import (
    BatchPredictionRequest,
    BatchPredictionResponse,
    PredictionResponse,
    SalaryPredictionInput,
    TokenResponse,
)

app = FastAPI(
    title="Intelligent Salary Prediction ML Service",
    description="FastAPI service for salary prediction using a scikit-learn model trained on Glassdoor jobs dataset.",
    version="1.0.0",
)


@app.on_event("startup")
def startup_event() -> None:
    if model_is_ready():
        load_model()


@app.get("/health")
def health_check() -> dict:
    return {
        "service": "fastapi-python-ml-service",
        "status": "healthy",
        "model_ready": model_is_ready(),
    }


@app.post("/auth/token", response_model=TokenResponse)
def login(form_data: OAuth2PasswordRequestForm = Depends()) -> TokenResponse:
    if not authenticate_user(form_data.username, form_data.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
        )

    token = create_access_token(subject=form_data.username)
    return TokenResponse(access_token=token)


@app.post("/predict", response_model=PredictionResponse)
def predict(
    request: SalaryPredictionInput,
    _: str = Depends(verify_token),
) -> PredictionResponse:
    payload = request.model_dump()
    cache_key = build_cache_key("salary-predict", payload)

    cached = get_cached_prediction(cache_key)
    if cached is not None:
        cached["cached"] = True
        return PredictionResponse(**cached)

    predicted_salary = predict_salary(payload)
    response = PredictionResponse(predicted_salary=predicted_salary, cached=False)
    set_cached_prediction(cache_key, response.model_dump())
    return response


@app.post("/batch-predict", response_model=BatchPredictionResponse)
def batch_predict(
    request: BatchPredictionRequest,
    _: str = Depends(verify_token),
) -> BatchPredictionResponse:
    if not request.items:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="items cannot be empty",
        )

    payloads = [item.model_dump() for item in request.items]
    predictions: list[PredictionResponse] = []
    missing_payloads: list[dict] = []
    missing_indexes: list[int] = []

    for index, payload in enumerate(payloads):
        cache_key = build_cache_key("salary-predict", payload)
        cached = get_cached_prediction(cache_key)
        if cached is not None:
            cached["cached"] = True
            predictions.append(PredictionResponse(**cached))
        else:
            predictions.append(None)  # type: ignore[arg-type]
            missing_payloads.append(payload)
            missing_indexes.append(index)

    if missing_payloads:
        predicted_values = predict_batch(missing_payloads)
        for index, payload, predicted_salary in zip(missing_indexes, missing_payloads, predicted_values):
            response = PredictionResponse(predicted_salary=predicted_salary, cached=False)
            predictions[index] = response
            cache_key = build_cache_key("salary-predict", payload)
            set_cached_prediction(cache_key, response.model_dump())

    return BatchPredictionResponse(predictions=predictions, count=len(predictions))


@app.get("/model/metadata")
def model_metadata(_: str = Depends(verify_token)) -> dict:
    return get_model_metadata()
