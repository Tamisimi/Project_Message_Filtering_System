"""Phân tích dữ liệu khám phá (EDA) và sinh biểu đồ phục vụ báo cáo & demo."""

from pathlib import Path
from typing import Dict, Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from sklearn.feature_extraction.text import CountVectorizer

from src.config import DATASET_PATH, FIGURES_DIR
from src.preprocess import clean_text

sns.set_theme(style="whitegrid", palette="Set2")


def run_eda(dataset_path: Path = DATASET_PATH, output_dir: Path = FIGURES_DIR) -> Dict[str, Any]:
    """Thực hiện EDA trên tập dữ liệu tin nhắn và lưu các biểu đồ PNG."""
    output_dir.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(dataset_path)
    df["cleaned_text"] = df["text"].apply(clean_text)
    df["char_length"] = df["text"].astype(str).str.len()
    df["word_count"] = df["text"].astype(str).str.split().str.len()

    # 1. Biểu đồ phân bố nhãn và nhóm tin nhắn
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    label_counts = df["label"].value_counts()
    axes[0].bar(label_counts.index, label_counts.values, color=["#2ecc71", "#e74c3c"])
    axes[0].set_title("Phân bố nhãn chính (Ham vs Spam/Độc hại)")
    axes[0].set_xlabel("Nhãn")
    axes[0].set_ylabel("Số lượng tin nhắn")
    for idx, val in enumerate(label_counts.values):
        axes[0].text(idx, val + 1, str(val), ha="center", fontweight="bold")

    if "category" in df.columns:
        cat_counts = df["category"].value_counts()
        axes[1].bar(cat_counts.index, cat_counts.values, color=["#2ecc71", "#f39c12", "#c0392b"])
        axes[1].set_title("Phân bố chi tiết theo loại tin nhắn")
        axes[1].set_xlabel("Nhóm")
        axes[1].set_ylabel("Số lượng")
        for idx, val in enumerate(cat_counts.values):
            axes[1].text(idx, val + 1, str(val), ha="center", fontweight="bold")

    plt.tight_layout()
    plt.savefig(output_dir / "eda_class_distribution.png", dpi=150)
    plt.close()

    # 2. Biểu đồ độ dài tin nhắn theo nhãn
    plt.figure(figsize=(8, 4.5))
    sns.histplot(data=df, x="char_length", hue="label", bins=25, kde=True, palette={"ham": "#2ecc71", "spam": "#e74c3c"})
    plt.title("Phân bố độ dài ký tự của tin nhắn theo nhãn")
    plt.xlabel("Số ký tự")
    plt.ylabel("Tần suất")
    plt.tight_layout()
    plt.savefig(output_dir / "eda_message_length.png", dpi=150)
    plt.close()

    # 3. Top từ khóa phổ biến trong tin nhắn Spam/Độc hại
    spam_texts = df[df["label"] == "spam"]["cleaned_text"]
    vec = CountVectorizer(max_features=15, stop_words="english")
    matrix = vec.fit_transform(spam_texts)
    word_freq = pd.DataFrame({
        "word": vec.get_feature_names_out(),
        "count": matrix.toarray().sum(axis=0),
    }).sort_values("count", ascending=True)

    plt.figure(figsize=(8, 5))
    plt.barh(word_freq["word"], word_freq["count"], color="#e74c3c")
    plt.title("Top 15 từ/token xuất hiện nhiều nhất trong Spam & Tin nhắn Độc hại")
    plt.xlabel("Số lần xuất hiện")
    plt.tight_layout()
    plt.savefig(output_dir / "eda_top_keywords.png", dpi=150)
    plt.close()

    summary = {
        "total_messages": int(len(df)),
        "label_counts": {str(k): int(v) for k, v in label_counts.items()},
        "avg_char_length": {
            str(k): round(float(v), 2)
            for k, v in df.groupby("label")["char_length"].mean().items()
        },
        "avg_word_count": {
            str(k): round(float(v), 2)
            for k, v in df.groupby("label")["word_count"].mean().items()
        },
    }
    return summary


if __name__ == "__main__":
    stats = run_eda()
    print("EDA hoàn tất:", stats)
