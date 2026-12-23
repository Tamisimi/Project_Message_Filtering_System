"""Giao diện Streamlit hiện đại cho Hệ thống Lọc Spam và Tin nhắn Độc hại."""

import os
from pathlib import Path
from typing import Any, Dict, Optional

import pandas as pd
import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000").rstrip("/")
FIGURES_DIR = Path(__file__).resolve().parent.parent / "reports" / "figures"

SAMPLE_MESSAGES = {
    "-- Chọn tin nhắn mẫu để thử nhanh --": "",
    "Tin nhắn bình thường (Ham)": "Chiều nay 4h nhóm mình họp ở thư viện tầng 3 để ghép slide báo cáo nhé.",
    "Tin nhắn quảng cáo (Spam)": "CHÚC MỪNG! Thuê bao của bạn trúng thưởng iPhone 16 Pro Max. Soạn DK gửi 8099 ngay!",
    "Tin nhắn độc hại / Lừa đảo (Phishing)": "CẢNH BÁO BẢO MẬT: Tài khoản ngân hàng của bạn bị khóa tạm thời. Truy cập http://bank-verify-login.example.com và nhập mã OTP ngay!",
}

st.set_page_config(
    page_title="Hệ thống Lọc Spam & Tin nhắn Độc hại",
    page_icon="🛡️",
    layout="wide",
)


def api_get(endpoint: str, params: Optional[Dict[str, Any]] = None) -> Optional[Any]:
    try:
        resp = requests.get(f"{API_URL}{endpoint}", params=params, timeout=10)
        resp.raise_for_status()
        return resp.json()
    except requests.RequestException as exc:
        st.error(f"Không thể kết nối tới FastAPI ({API_URL}{endpoint}): {exc}")
        return None


def api_post(endpoint: str, payload: Optional[Dict[str, Any]] = None, timeout: int = 30) -> Optional[Any]:
    try:
        resp = requests.post(f"{API_URL}{endpoint}", json=payload, timeout=timeout)
        resp.raise_for_status()
        return resp.json()
    except requests.RequestException as exc:
        st.error(f"Lỗi khi gọi API ({API_URL}{endpoint}): {exc}")
        return None


# --- Sidebar ---
with st.sidebar:
    st.title("🛡️ Spam & Phishing Guard")
    st.caption("Hệ thống Lọc Spam và Tin nhắn Độc hại trên Nền tảng Nhắn tin")
    health = api_get("/health")
    if health and health.get("status") == "ok":
        st.success(f"Backend: Online\n\nModel: **{health.get('model_name')}**")
    else:
        st.warning("Backend chưa sẵn sàng. Hãy chạy FastAPI trước.")

    st.divider()
    st.subheader("🧪 Mẫu thử nhanh")
    selected_sample = st.selectbox("Chọn mẫu tin nhắn:", list(SAMPLE_MESSAGES.keys()))
    if st.button("Nạp mẫu vào ô kiểm tra", use_container_width=True):
        if SAMPLE_MESSAGES[selected_sample]:
            st.session_state["input_message"] = SAMPLE_MESSAGES[selected_sample]

    st.divider()
    st.info(
        "💡 **Hướng dẫn demo:**\n"
        "1. Nhập hoặc chọn mẫu tin nhắn.\n"
        "2. Nhấn **Phân tích tin nhắn**.\n"
        "3. Gửi phản hồi Đúng/Sai để lưu vào SQLite.\n"
        "4. Vào tab **MLOps** để Retrain mô hình."
    )

st.title("🛡️ Hệ thống Lọc Spam và Tin nhắn Độc hại")

tab_predict, tab_stats, tab_eda, tab_mlops = st.tabs([
    "🔍 Kiểm tra Tin nhắn",
    "📊 Thống kê & Lịch sử",
    "🧠 EDA & So sánh Mô hình",
    "⚙️ MLOps & Cải tiến",
])

# --- TAB 1: DỰ ĐOÁN ---
with tab_predict:
    st.subheader("Phân loại tin nhắn theo thời gian thực")
    message_input = st.text_area(
        "Nhập nội dung tin nhắn cần kiểm tra:",
        value=st.session_state.get("input_message", ""),
        height=130,
        placeholder="Ví dụ: Tài khoản của bạn bị khóa, vui lòng bấm vào link để xác minh OTP...",
    )

    if st.button("🚀 Phân tích tin nhắn", type="primary"):
        if not message_input.strip():
            st.warning("Vui lòng nhập nội dung tin nhắn trước khi phân tích.")
        else:
            result = api_post("/predict", {"message": message_input.strip()})
            if result:
                st.session_state["last_result"] = result
                st.session_state["last_message"] = message_input.strip()
                st.session_state["feedback_sent"] = False

    if "last_result" in st.session_state:
        res = st.session_state["last_result"]
        conf_pct = round(res["confidence"] * 100, 2)
        col_left, col_right = st.columns([2, 1])

        with col_left:
            if res["is_spam"]:
                st.error(f"### 🚨 CẢNH BÁO: SPAM / TIN NHẮN ĐỘC HẠI ({conf_pct}%)")
            else:
                st.success(f"### ✅ AN TOÀN: TIN NHẮN BÌNH THƯỜNG - HAM ({conf_pct}%)")

            st.progress(min(max(float(res["confidence"]), 0.0), 1.0))

            if res["risk_signals"]:
                st.markdown("**Dấu hiệu rủi ro phát hiện được:**")
                for sig in res["risk_signals"]:
                    st.markdown(f"- ⚠️ {sig}")
            else:
                st.markdown("- 🟢 Không phát hiện dấu hiệu rủi ro rõ ràng từ từ khóa/URL.")

            with st.expander("Xem chi tiết tiền xử lý & xác suất"):
                st.write("**Văn bản sau tiền xử lý:**", f"`{res['cleaned_text']}`")
                st.write("**Mô hình sử dụng:**", res["model_name"])
                st.json(res["probabilities"])

        with col_right:
            st.markdown("#### 💬 Phản hồi kết quả")
            st.caption("Phản hồi được lưu vào SQLite để cải thiện mô hình.")
            if st.session_state.get("feedback_sent"):
                st.success("Đã ghi nhận phản hồi của bạn!")
            else:
                c1, c2 = st.columns(2)
                if c1.button("👍 Dự đoán đúng", use_container_width=True):
                    fb = api_post("/feedback", {
                        "prediction_id": res["prediction_id"],
                        "message_text": st.session_state["last_message"],
                        "predicted_label": res["label"],
                        "is_correct": True,
                        "corrected_label": res["label"],
                    })
                    if fb:
                        st.session_state["feedback_sent"] = True
                        st.rerun()

                if c2.button("👎 Dự đoán sai", use_container_width=True):
                    flipped = "ham" if res["label"] == "spam" else "spam"
                    fb = api_post("/feedback", {
                        "prediction_id": res["prediction_id"],
                        "message_text": st.session_state["last_message"],
                        "predicted_label": res["label"],
                        "is_correct": False,
                        "corrected_label": flipped,
                    })
                    if fb:
                        st.session_state["feedback_sent"] = True
                        st.rerun()

# --- TAB 2: THỐNG KÊ & LỊCH SỬ ---
with tab_stats:
    st.subheader("Thống kê hoạt động & Lịch sử phân loại")
    stats = api_get("/stats")
    if stats:
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Tổng lượt kiểm tra", stats["total_predictions"])
        m2.metric("Spam / Độc hại", stats["spam_count"])
        m3.metric("An toàn (Ham)", stats["ham_count"])
        m4.metric("Độ tin cậy TB", f"{round(stats['avg_confidence'] * 100, 1)}%")

        if stats["total_predictions"] > 0:
            chart_df = pd.DataFrame({
                "Loại": ["An toàn (Ham)", "Spam / Độc hại"],
                "Số lượng": [stats["ham_count"], stats["spam_count"]],
            }).set_index("Loại")
            st.bar_chart(chart_df)

    st.divider()
    filter_opt = st.selectbox("Lọc lịch sử theo nhãn:", ["Tất cả", "spam", "ham"])
    params = {"limit": 100}
    if filter_opt != "Tất cả":
        params["label"] = filter_opt

    history = api_get("/history", params=params)
    if history:
        hist_df = pd.DataFrame(history)
        display_cols = ["id", "predicted_label", "confidence", "message_text", "model_name", "created_at"]
        available_cols = [c for c in display_cols if c in hist_df.columns]
        st.dataframe(hist_df[available_cols], use_container_width=True, hide_index=True)
    else:
        st.info("Chưa có lịch sử dự đoán nào.")

# --- TAB 3: EDA & SO SÁNH MÔ HÌNH ---
with tab_eda:
    st.subheader("Phân tích dữ liệu khám phá (EDA) & Đánh giá Mô hình")
    models_info = api_get("/models")
    if models_info:
        st.success(
            f"Mô hình tốt nhất hiện tại: **{models_info['best_model']}** | "
            f"Tổng dữ liệu: **{models_info['dataset_size']}** mẫu "
            f"(Train: {models_info['train_size']}, Test: {models_info['test_size']})"
        )

        metrics_rows = []
        for name, m in models_info["models"].items():
            metrics_rows.append({
                "Mô hình": name,
                "Accuracy": m["accuracy"],
                "Precision": m["precision"],
                "Recall": m["recall"],
                "F1-score": m["f1_score"],
            })
        st.markdown("#### Bảng so sánh 3 mô hình")
        st.dataframe(pd.DataFrame(metrics_rows), use_container_width=True, hide_index=True)

    st.markdown("#### Biểu đồ Đánh giá Mô hình")
    c_eval1, c_eval2 = st.columns(2)
    comp_img = FIGURES_DIR / "model_comparison.png"
    cm_img = FIGURES_DIR / "confusion_matrix.png"
    if comp_img.exists():
        c_eval1.image(str(comp_img), caption="So sánh Accuracy, Precision, Recall, F1-score", use_container_width=True)
    if cm_img.exists():
        c_eval2.image(str(cm_img), caption="Confusion Matrix mô hình tốt nhất", use_container_width=True)

    st.markdown("#### Biểu đồ Phân tích Dữ liệu (EDA)")
    c_eda1, c_eda2 = st.columns(2)
    dist_img = FIGURES_DIR / "eda_class_distribution.png"
    len_img = FIGURES_DIR / "eda_message_length.png"
    kw_img = FIGURES_DIR / "eda_top_keywords.png"
    if dist_img.exists():
        c_eda1.image(str(dist_img), caption="Phân bố nhãn dữ liệu", use_container_width=True)
    if len_img.exists():
        c_eda2.image(str(len_img), caption="Phân bố độ dài tin nhắn", use_container_width=True)
    if kw_img.exists():
        st.image(str(kw_img), caption="Top 15 từ khóa phổ biến trong Spam/Độc hại", use_container_width=True)

# --- TAB 4: MLOPS & RETRAIN ---
with tab_mlops:
    st.subheader("Vòng lặp MLOps: Phản hồi & Huấn luyện lại mô hình")
    st.write(
        "Khi người dùng đánh dấu dự đoán sai ở tab **Kiểm tra Tin nhắn**, dữ liệu sẽ được lưu vào bảng `feedback` "
        "trong SQLite. Nhấn nút bên dưới để gộp dữ liệu phản hồi mới và huấn luyện lại cả 3 mô hình."
    )

    if st.button("🔄 Huấn luyện lại mô hình (Retrain Pipeline)", type="primary"):
        with st.spinner("Đang chạy EDA, huấn luyện và đánh giá lại 3 mô hình..."):
            retrain_res = api_post("/retrain", timeout=60)
        if retrain_res:
            st.success(
                f"Retrain thành công! Mô hình tốt nhất: **{retrain_res['best_model']}** | "
                f"Số mẫu phản hồi đã dùng: **{retrain_res['feedback_samples_used']}**"
            )
            st.json(retrain_res["models"])

    st.divider()
    st.markdown("#### Danh sách phản hồi gần đây từ người dùng")
    fb_list = api_get("/feedback", params={"limit": 50})
    if fb_list:
        st.dataframe(pd.DataFrame(fb_list), use_container_width=True, hide_index=True)
    else:
        st.info("Chưa có phản hồi nào được ghi nhận.")
