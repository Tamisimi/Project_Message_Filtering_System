"""Kiểm thử module tiền xử lý và trích xuất dấu hiệu rủi ro."""

from src.preprocess import clean_text, extract_risk_signals


def test_clean_text_normalizes_urls_and_numbers():
    raw = "URGENT! Visit https://phish-site.example.com or call 0901234567 now! 100%"
    cleaned = clean_text(raw)
    assert "token_url" in cleaned
    assert "token_phone" in cleaned
    assert "https://" not in cleaned
    assert cleaned == cleaned.lower()


def test_clean_text_preserves_vietnamese_diacritics():
    raw = "Chiều nay 4h họp nhóm ở thư viện nhé!"
    cleaned = clean_text(raw)
    assert "chiều" in cleaned
    assert "thư viện" in cleaned


def test_extract_risk_signals_detects_phishing():
    msg = "Tài khoản bị khóa! Truy cập http://bank-login.example.com và nhập mã OTP ngay."
    signals = extract_risk_signals(msg)
    assert len(signals) >= 2
