"""Quản lý cơ sở dữ liệu SQLite cho lịch sử dự đoán và phản hồi người dùng."""

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from src.config import DB_PATH


def get_connection(db_path: Path = DB_PATH) -> sqlite3.Connection:
    """Tạo kết nối SQLite với row_factory dạng dict-like."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: Path = DB_PATH) -> None:
    """Khởi tạo các bảng predictions và feedback nếu chưa tồn tại."""
    with get_connection(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS predictions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                message_text TEXT NOT NULL,
                cleaned_text TEXT NOT NULL,
                predicted_label TEXT NOT NULL,
                confidence REAL NOT NULL,
                risk_signals TEXT NOT NULL,
                model_name TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                prediction_id INTEGER,
                message_text TEXT NOT NULL,
                predicted_label TEXT NOT NULL,
                corrected_label TEXT NOT NULL,
                is_correct INTEGER NOT NULL,
                note TEXT DEFAULT '',
                created_at TEXT NOT NULL,
                FOREIGN KEY (prediction_id) REFERENCES predictions(id)
            )
            """
        )
        conn.commit()


def save_prediction(
    message_text: str,
    cleaned_text: str,
    predicted_label: str,
    confidence: float,
    risk_signals: List[str],
    model_name: str,
    db_path: Path = DB_PATH,
) -> int:
    """Lưu kết quả phân loại vào bảng predictions và trả về ID."""
    now = datetime.now(timezone.utc).isoformat()
    with get_connection(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO predictions (
                message_text, cleaned_text, predicted_label,
                confidence, risk_signals, model_name, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                message_text,
                cleaned_text,
                predicted_label,
                round(float(confidence), 4),
                json.dumps(risk_signals, ensure_ascii=False),
                model_name,
                now,
            ),
        )
        conn.commit()
        return int(cur.lastrowid)


def get_history(
    limit: int = 50,
    label_filter: Optional[str] = None,
    db_path: Path = DB_PATH,
) -> List[Dict[str, Any]]:
    """Lấy danh sách lịch sử dự đoán mới nhất."""
    query = "SELECT * FROM predictions"
    params: List[Any] = []
    if label_filter in ("ham", "spam"):
        query += " WHERE predicted_label = ?"
        params.append(label_filter)
    query += " ORDER BY id DESC LIMIT ?"
    params.append(limit)

    with get_connection(db_path) as conn:
        rows = conn.execute(query, params).fetchall()

    results: List[Dict[str, Any]] = []
    for row in rows:
        item = dict(row)
        item["risk_signals"] = json.loads(item["risk_signals"])
        results.append(item)
    return results


def save_feedback(
    prediction_id: Optional[int],
    message_text: str,
    predicted_label: str,
    is_correct: bool,
    corrected_label: Optional[str] = None,
    note: str = "",
    db_path: Path = DB_PATH,
) -> int:
    """Lưu phản hồi của người dùng để cải thiện mô hình khi retrain."""
    final_label = corrected_label if corrected_label in ("ham", "spam") else (
        predicted_label if is_correct else ("ham" if predicted_label == "spam" else "spam")
    )
    now = datetime.now(timezone.utc).isoformat()
    with get_connection(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO feedback (
                prediction_id, message_text, predicted_label,
                corrected_label, is_correct, note, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                prediction_id,
                message_text,
                predicted_label,
                final_label,
                1 if is_correct else 0,
                note,
                now,
            ),
        )
        conn.commit()
        return int(cur.lastrowid)


def get_feedback_list(limit: int = 50, db_path: Path = DB_PATH) -> List[Dict[str, Any]]:
    """Lấy danh sách phản hồi gần đây."""
    with get_connection(db_path) as conn:
        rows = conn.execute(
            "SELECT * FROM feedback ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return [dict(row) for row in rows]


def get_stats(db_path: Path = DB_PATH) -> Dict[str, Any]:
    """Tổng hợp số liệu thống kê dự đoán và phản hồi từ SQLite."""
    with get_connection(db_path) as conn:
        total_preds = conn.execute("SELECT COUNT(*) FROM predictions").fetchone()[0]
        spam_count = conn.execute(
            "SELECT COUNT(*) FROM predictions WHERE predicted_label = 'spam'"
        ).fetchone()[0]
        ham_count = conn.execute(
            "SELECT COUNT(*) FROM predictions WHERE predicted_label = 'ham'"
        ).fetchone()[0]
        avg_conf = conn.execute(
            "SELECT COALESCE(AVG(confidence), 0.0) FROM predictions"
        ).fetchone()[0]
        total_feedback = conn.execute("SELECT COUNT(*) FROM feedback").fetchone()[0]
        incorrect_feedback = conn.execute(
            "SELECT COUNT(*) FROM feedback WHERE is_correct = 0"
        ).fetchone()[0]

    return {
        "total_predictions": int(total_preds),
        "spam_count": int(spam_count),
        "ham_count": int(ham_count),
        "avg_confidence": round(float(avg_conf), 4),
        "total_feedback": int(total_feedback),
        "incorrect_feedback": int(incorrect_feedback),
    }
