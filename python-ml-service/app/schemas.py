from pydantic import BaseModel, Field


class TokenRequest(BaseModel):
    username: str = Field(..., examples=["admin"])
    password: str = Field(..., examples=["change-me"])


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class SalaryPredictionInput(BaseModel):
    rating: float = Field(..., examples=[4.1])
    size: str = Field(..., examples=["1001 to 5000 employees"])
    type_of_ownership: str = Field(..., examples=["Company - Private"])
    industry: str = Field(..., examples=["Information Technology"])
    sector: str = Field(..., examples=["Technology"])
    revenue: str = Field(..., examples=["$1 to $5 billion (USD)"])
    job_title: str = Field(..., examples=["Data Scientist"])
    location: str = Field(..., examples=["New York, NY"])


class PredictionResponse(BaseModel):
    predicted_salary: float
    currency: str = "USD"
    unit: str = "yearly"
    cached: bool = False


class BatchPredictionRequest(BaseModel):
    items: list[SalaryPredictionInput]


class BatchPredictionResponse(BaseModel):
    predictions: list[PredictionResponse]
    count: int
