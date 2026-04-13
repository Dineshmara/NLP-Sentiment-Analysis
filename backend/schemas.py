from typing import List, Optional

from pydantic import BaseModel, Field


class TrainRequest(BaseModel):
    sample_size: int = Field(default=2000, ge=100, le=25000)
    test_size: float = Field(default=0.2, gt=0, lt=1)
    use_lemmatization: bool = True
    feature_method: str = Field(default="tfidf", pattern="^(tfidf|bow)$")
    max_features: int = Field(default=5000, ge=100, le=50000)
    model_type: str = Field(
        default="logistic_regression",
        pattern="^(logistic_regression|naive_bayes|svm|random_forest)$"
    )


class TrainResponse(BaseModel):
    message: str
    metrics: dict
    model_path: str


class PredictRequest(BaseModel):
    text: str = Field(..., min_length=1)


class PredictResponse(BaseModel):
    sentiment: str
    label: int
    confidence: Optional[float] = None


class BatchPredictRequest(BaseModel):
    texts: List[str] = Field(..., min_length=1)


class BatchPredictionItem(BaseModel):
    text: str
    sentiment: str
    label: int
    confidence: Optional[float] = None


class BatchPredictResponse(BaseModel):
    predictions: List[BatchPredictionItem]


class LoadModelRequest(BaseModel):
    model_path: str = "sentiment_model.pkl"


class ModelInfoResponse(BaseModel):
    is_trained: bool
    model_path: Optional[str] = None
    use_lemmatization: Optional[bool] = None
    feature_method: Optional[str] = None
    max_features: Optional[int] = None
    model_type: Optional[str] = None
