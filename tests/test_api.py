"""Kiểm thử tích hợp các endpoint của FastAPI."""

from fastapi.testclient import TestClient

from app.api import app


def test_health_predict_feedback_history_stats():
    with TestClient(app) as client:
        health_res = client.get("/health")
        assert health_res.status_code == 200
        assert health_res.json()["status"] == "ok"

        pred_res = client.post(
            "/predict",
            json={"message": "CHÚC MỪNG! Bạn trúng thưởng iPhone 16, bấm http://win.example.com nhận ngay!"},
        )
        assert pred_res.status_code == 200
        pred_data = pred_res.json()
        assert pred_data["label"] in ("spam", "ham")
        assert 0.0 <= pred_data["confidence"] <= 1.0
        assert "prediction_id" in pred_data

        fb_res = client.post(
            "/feedback",
            json={
                "prediction_id": pred_data["prediction_id"],
                "message_text": "CHÚC MỪNG! Bạn trúng thưởng iPhone 16",
                "predicted_label": pred_data["label"],
                "is_correct": True,
                "corrected_label": pred_data["label"],
            },
        )
        assert fb_res.status_code == 200
        assert fb_res.json()["status"] == "saved"

        history_res = client.get("/history?limit=10")
        assert history_res.status_code == 200
        assert len(history_res.json()) >= 1

        stats_res = client.get("/stats")
        assert stats_res.status_code == 200
        assert stats_res.json()["total_predictions"] >= 1
