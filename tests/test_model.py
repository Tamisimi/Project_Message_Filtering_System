"""Kiểm thử pipeline huấn luyện và đánh giá 3 mô hình."""

from pathlib import Path

from src.train import train_and_evaluate


def test_train_and_evaluate_generates_metrics_and_figures(tmp_path: Path):
    models_dir = tmp_path / "models"
    figures_dir = tmp_path / "figures"
    db_path = tmp_path / "test.db"

    report = train_and_evaluate(
        db_path=db_path,
        models_dir=models_dir,
        figures_dir=figures_dir,
    )

    assert len(report["models"]) == 3
    assert report["best_model"] in report["models"]
    for metrics in report["models"].values():
        assert 0.0 <= metrics["accuracy"] <= 1.0
        assert 0.0 <= metrics["precision"] <= 1.0
        assert 0.0 <= metrics["recall"] <= 1.0
        assert 0.0 <= metrics["f1_score"] <= 1.0

    assert (figures_dir / "eda_class_distribution.png").exists()
    assert (figures_dir / "eda_message_length.png").exists()
    assert (figures_dir / "eda_top_keywords.png").exists()
    assert (figures_dir / "model_comparison.png").exists()
    assert (figures_dir / "confusion_matrix.png").exists()
