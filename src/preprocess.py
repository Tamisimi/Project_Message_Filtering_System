"""Tiền xử lý văn bản và trích xuất dấu hiệu rủi ro cho tin nhắn tiếng Việt & tiếng Anh."""

import re
from typing import List

URL_PATTERN = re.compile(r"(https?://\S+|www\.\S+)", re.IGNORECASE)
PHONE_PATTERN = re.compile(r"\b(\+?\d[\d\-\.\s]{6,}\d)\b")
NUMBER_PATTERN = re.compile(r"\b\d+\b")
MULTI_SPACE_PATTERN = re.compile(r"\s+")
SPECIAL_CHAR_PATTERN = re.compile(r"[^\w\s<>]", re.UNICODE)

SUSPICIOUS_EXTENSIONS = (".apk", ".exe", ".scr", ".zip", ".bat")
URGENCY_KEYWORDS = (
    "khẩn", "gấp", "ngay lập tức", "bị khóa", "vô hiệu hóa", "triệu tập",
    "urgent", "immediately", "suspended", "limited", "verify", "cancel now",
)
SENSITIVE_KEYWORDS = (
    "otp", "cvv", "mật khẩu", "password", "seed phrase", "recovery phrase",
    "cccd", "ssn", "credit card", "internet banking", "số thẻ",
)
PROMO_KEYWORDS = (
    "trúng thưởng", "khuyến mãi", "giảm giá", "vay tiền", "lãi suất 0%",
    "free", "win", "winner", "gift card", "bonus", "claim", "100%",
)


def clean_text(text: str) -> str:
    """Chuẩn hóa nội dung tin nhắn trước khi đưa vào mô hình TF-IDF.

    Các bước thực hiện:
    1. Chuyển về chữ thường.
    2. Thay thế URL bằng token `<url>` và số điện thoại bằng `<phone>`.
    3. Thay thế các chuỗi số rời rạc bằng `<num>`.
    4. Loại bỏ ký tự đặc biệt dư thừa nhưng giữ nguyên dấu tiếng Việt.
    5. Chuẩn hóa khoảng trắng.
    """
    if not isinstance(text, str):
        return ""

    cleaned = text.lower().strip()
    cleaned = URL_PATTERN.sub(" token_url ", cleaned)
    cleaned = PHONE_PATTERN.sub(" token_phone ", cleaned)
    cleaned = NUMBER_PATTERN.sub(" token_num ", cleaned)
    cleaned = SPECIAL_CHAR_PATTERN.sub(" ", cleaned)
    cleaned = MULTI_SPACE_PATTERN.sub(" ", cleaned).strip()
    return cleaned


def extract_risk_signals(text: str) -> List[str]:
    """Trích xuất các dấu hiệu rủi ro dễ giải thích để hiển thị kèm kết quả dự đoán."""
    if not isinstance(text, str) or not text.strip():
        return []

    lowered = text.lower()
    signals: List[str] = []

    if URL_PATTERN.search(lowered):
        signals.append("Chứa liên kết (URL) bên ngoài")
    if any(ext in lowered for ext in SUSPICIOUS_EXTENSIONS):
        signals.append("Nhắc tới tệp cài đặt/nén có nguy cơ cao (.apk, .exe, .zip...)")
    if any(kw in lowered for kw in SENSITIVE_KEYWORDS):
        signals.append("Yêu cầu thông tin nhạy cảm (OTP, mật khẩu, thẻ, CCCD)")
    if any(kw in lowered for kw in URGENCY_KEYWORDS):
        signals.append("Sử dụng ngôn ngữ gây áp lực khẩn cấp / đe dọa khóa tài khoản")
    if any(kw in lowered for kw in PROMO_KEYWORDS):
        signals.append("Chứa từ khóa quảng cáo / trúng thưởng / ưu đãi bất thường")

    return signals
