"""Huấn luyện, so sánh 3 mô hình Scikit-learn và lưu mô hình tốt nhất."""

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Any, Tuple

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline

from src.config import (
    BEST_MODEL_PATH,
    DATASET_PATH,
    DB_PATH,
    FIGURES_DIR,
    METRICS_PATH,
    MODELS_DIR,
    RANDOM_STATE,
    TEST_SIZE,
)
from src.eda import run_eda
from src.preprocess import clean_text


def load_training_data(dataset_path: Path = DATASET_PATH, db_path: Path = DB_PATH) -> Tuple[pd.DataFrame, int]:
    """Đọc dataset gốc và gộp thêm dữ liệu phản hồi từ SQLite (nếu có)."""
    df = pd.read_csv(dataset_path)[["text", "label"]].copy()
    feedback_used = 0

    if db_path.exists():
        try:
            conn = sqlite3.connect(db_path)
            fb_df = pd.read_sql_query(
                "SELECT message_text AS text, corrected_label AS label FROM feedback WHERE corrected_label IN ('ham', 'spam')",
                conn,
            )
            conn.close()
            if not fb_df.empty:
                feedback_used = len(fb_df)
                df = pd.concat([df, fb_df], ignore_index=True)
        except (sqlite3.Error, pd.errors.DatabaseError):
            pass

    df["cleaned_text"] = df["text"].apply(clean_text)
    df = df[df["cleaned_text"].str.len() > 0].reset_index(drop=True)
    return df, feedback_used


def build_pipelines() -> Dict[str, Pipeline]:
    """Khởi tạo 3 pipeline phân loại: Naive Bayes, Logistic Regression, Random Forest."""
    return {
        "Multinomial Naive Bayes": Pipeline([
            ("tfidf", TfidfVectorizer(ngram_range=(1, 2), max_features=5000)),
            ("clf", MultinomialNB(alpha=0.5)),
        ]),
        "Logistic Regression": Pipeline([
            ("tfidf", TfidfVectorizer(ngram_range=(1, 2), max_features=5000)),
            ("clf", LogisticRegression(max_iter=1000, C=2.0, random_state=RANDOM_STATE)),
        ]),
        "Random Forest": Pipeline([
            ("tfidf", TfidfVectorizer(ngram_range=(1, 2), max_features=5000)),
            ("clf", RandomForestClassifier(n_estimators=150, random_state=RANDOM_STATE)),
        ]),
    }


def _plot_model_comparison(results: Dict[str, Dict[str, float]], output_dir: Path) -> None:
    """Vẽ biểu đồ cột so sánh Accuracy, Precision, Recall, F1-score của 3 mô hình."""
    rows = []
    for model_name, metrics in results.items():
        for metric_name in ("accuracy", "precision", "recall", "f1_score"):
            rows.append({
                "Model": model_name,
                "Metric": metric_name.upper(),
                "Score": metrics[metric_name],
            })
    plot_df = pd.DataFrame(rows)

    plt.figure(figsize=(9, 4.8))
    ax = sns.barplot(data=plot_df, x="Model", y="Score", hue="Metric", palette="viridis")
    ax.set_ylim(0, 1.12)
    ax.set_title("So sánh hiệu năng các mô hình học máy")
    ax.set_ylabel("Giá trị (0 - 1)")
    for container in ax.containers:
        ax.bar_label(container, fmt="%.2f", fontsize=8, padding=2)
    plt.tight_layout()
    plt.savefig(output_dir / "model_comparison.png", dpi=150)
    plt.close()


def _plot_confusion_matrix(cm, model_name: str, output_dir: Path) -> None:
    """Vẽ ma trận nhầm lẫn (Confusion Matrix) cho mô hình tốt nhất."""
    plt.figure(figsize=(5.5, 4.5))
    sns.heatmap(
        cm,
        annot=True,
        fmt="d",
        cmap="Blues",
        xticklabels=["Ham", "Spam/Độc hại"],
        yticklabels=["Ham", "Spam/Độc hại"],
    )
    plt.title(f"Confusion Matrix - {model_name}")
    plt.xlabel("Dự đoán")
    plt.ylabel("Thực tế")
    plt.tight_layout()
    plt.savefig(output_dir / "confusion_matrix.png", dpi=150)
    plt.close()


def train_and_evaluate(
    dataset_path: Path = DATASET_PATH,
    db_path: Path = DB_PATH,
    models_dir: Path = MODELS_DIR,
    figures_dir: Path = FIGURES_DIR,
) -> Dict[str, Any]:
    """Chạy EDA, huấn luyện 3 mô hình, đánh giá và lưu mô hình tốt nhất."""
    models_dir.mkdir(parents=True, exist_ok=True)
    figures_dir.mkdir(parents=True, exist_ok=True)

    eda_summary = run_eda(dataset_path=dataset_path, output_dir=figures_dir)
    df, feedback_used = load_training_data(dataset_path=dataset_path, db_path=db_path)

    X_train, X_test, y_train, y_test = train_test_split(
        df["cleaned_text"],
        df["label"],
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
        stratify=df["label"],
    )

    pipelines = build_pipelines()
    results: Dict[str, Dict[str, float]] = {}
    best_name = ""
    best_f1 = -1.0
    best_pipeline = None
    best_cm = None

    for name, pipeline in pipelines.items():
        pipeline.fit(X_train, y_train)
        y_pred = pipeline.predict(X_test)

        acc = float(accuracy_score(y_test, y_pred))
        prec = float(precision_score(y_test, y_pred, pos_label="spam", zero_division=0))
        rec = float(recall_score(y_test, y_pred, pos_label="spam", zero_division=0))
        f1 = float(f1_score(y_test, y_pred, pos_label="spam", zero_division=0))
        cm = confusion_matrix(y_test, y_pred, labels=["ham", "spam"])

        results[name] = {
            "accuracy": round(acc, 4),
            "precision": round(prec, 4),
            "recall": round(rec, 4),
            "f1_score": round(f1, 4),
        }

        if f1 > best_f1:
            best_f1 = f1
            best_name = name
            best_pipeline = pipeline
            best_cm = cm

    joblib.dump(best_pipeline, BEST_MODEL_PATH)
    _plot_model_comparison(results, figures_dir)
    if best_cm is not None:
        _plot_confusion_matrix(best_cm, best_name, figures_dir)

    report = {
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "dataset_size": int(len(df)),
        "train_size": int(len(X_train)),
        "test_size": int(len(X_test)),
        "feedback_samples_used": int(feedback_used),
        "best_model": best_name,
        "models": results,
        "eda_summary": eda_summary,
    }
    METRICS_PATH.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return report


if __name__ == "__main__":
    summary = train_and_evaluate()
    print(f"Huấn luyện xong! Mô hình tốt nhất: {summary['best_model']}")
    print(json.dumps(summary["models"], indent=2, ensure_ascii=False))
