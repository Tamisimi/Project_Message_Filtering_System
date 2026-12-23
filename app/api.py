"""FastAPI backend cho Hệ thống Lọc Spam và Tin nhắn Độc hại."""

import json
from contextlib import asynccontextmanager
from typing import Any, Dict, List, Optional

import joblib
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

from src.config import BEST_MODEL_PATH, DB_PATH, METRICS_PATH
from src.database import (
    get_feedback_list,
    get_history,
    get_stats,
    init_db,
    save_feedback,
    save_prediction,
)
from src.preprocess import clean_text, extract_risk_signals
from src.train import train_and_evaluate


class PredictRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=5000, description="Nội dung tin nhắn cần kiểm tra")


class PredictResponse(BaseModel):
    prediction_id: int
    label: str
    is_spam: bool
    confidence: float
    probabilities: Dict[str, float]
    risk_signals: List[str]
    cleaned_text: str
    model_name: str


class FeedbackRequest(BaseModel):
    prediction_id: Optional[int] = None
    message_text: str = Field(..., min_length=1)
    predicted_label: str = Field(..., pattern="^(ham|spam)$")
    is_correct: bool
    corrected_label: Optional[str] = Field(default=None, pattern="^(ham|spam)$")
    note: str = ""


class ModelState:
    pipeline: Any = None
    model_name: str = "Unknown"


state = ModelState()


def load_or_train_model() -> None:
    """Nạp mô hình đã huấn luyện hoặc tự động huấn luyện nếu chưa có."""
    if not BEST_MODEL_PATH.exists() or not METRICS_PATH.exists():
        train_and_evaluate()

    state.pipeline = joblib.load(BEST_MODEL_PATH)
    metrics = json.loads(METRICS_PATH.read_text(encoding="utf-8"))
    state.model_name = metrics.get("best_model", "Best Model")


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db(DB_PATH)
    load_or_train_model()
    yield


app = FastAPI(
    title="Spam & Malicious Message Filter API",
    description="API phân loại tin nhắn Spam/Độc hại sử dụng Scikit-learn, FastAPI và SQLite.",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/health")
def health_check() -> Dict[str, Any]:
    return {
        "status": "ok",
        "model_loaded": state.pipeline is not None,
        "model_name": state.model_name,
    }


@app.post("/predict", response_model=PredictResponse)
def predict_message(payload: PredictRequest) -> PredictResponse:
    if state.pipeline is None:
        load_or_train_model()

    cleaned = clean_text(payload.message)
    if not cleaned:
        raise HTTPException(status_code=400, detail="Tin nhắn không có nội dung hợp lệ sau tiền xử lý.")

    proba = state.pipeline.predict_proba([cleaned])[0]
    classes = list(state.pipeline.classes_)
    prob_map = {str(cls): round(float(p), 4) for cls, p in zip(classes, proba)}

    predicted_label = max(prob_map, key=prob_map.get)
    confidence = prob_map[predicted_label]
    risk_signals = extract_risk_signals(payload.message)

    pred_id = save_prediction(
        message_text=payload.message,
        cleaned_text=cleaned,
        predicted_label=predicted_label,
        confidence=confidence,
        risk_signals=risk_signals,
        model_name=state.model_name,
        db_path=DB_PATH,
    )

    return PredictResponse(
        prediction_id=pred_id,
        label=predicted_label,
        is_spam=(predicted_label == "spam"),
        confidence=confidence,
        probabilities=prob_map,
        risk_signals=risk_signals,
        cleaned_text=cleaned,
        model_name=state.model_name,
    )


@app.post("/feedback")
def submit_feedback(payload: FeedbackRequest) -> Dict[str, Any]:
    fb_id = save_feedback(
        prediction_id=payload.prediction_id,
        message_text=payload.message_text,
        predicted_label=payload.predicted_label,
        is_correct=payload.is_correct,
        corrected_label=payload.corrected_label,
        note=payload.note,
        db_path=DB_PATH,
    )
    return {"status": "saved", "feedback_id": fb_id}


@app.get("/history")
def read_history(
    limit: int = Query(default=50, ge=1, le=500),
    label: Optional[str] = Query(default=None),
) -> List[Dict[str, Any]]:
    return get_history(limit=limit, label_filter=label, db_path=DB_PATH)


@app.get("/feedback")
def read_feedback(limit: int = Query(default=50, ge=1, le=500)) -> List[Dict[str, Any]]:
    return get_feedback_list(limit=limit, db_path=DB_PATH)


@app.get("/stats")
def read_stats() -> Dict[str, Any]:
    return get_stats(db_path=DB_PATH)


@app.get("/models")
def read_models_info() -> Dict[str, Any]:
    if not METRICS_PATH.exists():
        train_and_evaluate()
    return json.loads(METRICS_PATH.read_text(encoding="utf-8"))


@app.post("/retrain")
def retrain_models() -> Dict[str, Any]:
    report = train_and_evaluate()
    load_or_train_model()
    return {
        "status": "retrained",
        "best_model": report["best_model"],
        "dataset_size": report["dataset_size"],
        "feedback_samples_used": report["feedback_samples_used"],
        "models": report["models"],
    }
