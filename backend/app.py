from contextlib import asynccontextmanager
import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

try:
    from backend.schemas import (
        BatchPredictRequest,
        BatchPredictResponse,
        LoadModelRequest,
        ModelInfoResponse,
        PredictRequest,
        PredictResponse,
        TrainRequest,
        TrainResponse,
    )
    from backend.service import SentimentService
except ModuleNotFoundError:
    from schemas import (
        BatchPredictRequest,
        BatchPredictResponse,
        LoadModelRequest,
        ModelInfoResponse,
        PredictRequest,
        PredictResponse,
        TrainRequest,
        TrainResponse,
    )
    from service import SentimentService


service = SentimentService()


def get_allowed_origins() -> list[str]:
    configured = os.getenv("ALLOWED_ORIGINS", "")
    if configured.strip():
        return [origin.strip() for origin in configured.split(",") if origin.strip()]

    return [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]


@asynccontextmanager
async def lifespan(_: FastAPI):
    service.load_model()
    yield


app = FastAPI(
    title="NLP Sentiment Analysis API",
    description="FastAPI backend for training and serving a movie review sentiment model.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=get_allowed_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {
        "message": "NLP Sentiment Analysis API is running",
        "docs": "/docs",
    }


@app.get("/health")
def health_check():
    model_info = service.get_model_info()
    return {
        "status": "ok",
        "model_loaded": model_info["is_trained"],
    }


@app.get("/model-info", response_model=ModelInfoResponse)
def model_info():
    return service.get_model_info()


@app.post("/train", response_model=TrainResponse)
def train_model(request: TrainRequest):
    try:
        metrics = service.train(
            sample_size=request.sample_size,
            test_size=request.test_size,
            use_lemmatization=request.use_lemmatization,
            feature_method=request.feature_method,
            max_features=request.max_features,
            model_type=request.model_type,
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return {
        "message": "Training completed successfully",
        "metrics": metrics,
        "model_path": service.model_path or service.default_model_path,
    }


@app.post("/load-model")
def load_model(request: LoadModelRequest):
    loaded = service.load_model(request.model_path)
    if not loaded:
        raise HTTPException(
            status_code=404,
            detail=f"Model file not found: {request.model_path}",
        )

    return {
        "message": "Model loaded successfully",
        "model_path": request.model_path,
    }


@app.post("/predict", response_model=PredictResponse)
def predict(request: PredictRequest):
    try:
        return service.predict(request.text)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.post("/predict/batch", response_model=BatchPredictResponse)
def predict_batch(request: BatchPredictRequest):
    try:
        predictions = service.predict_batch(request.texts)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return {"predictions": predictions}
