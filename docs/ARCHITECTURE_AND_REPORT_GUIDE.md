# Tài liệu Kiến trúc & Hướng dẫn Hoàn thiện Kế hoạch / Báo cáo Dự án

Tài liệu này ánh xạ trực tiếp mã nguồn và kết quả của hệ thống vào từng mục trong **Mẫu Kế hoạch dự án** và **Mẫu Báo cáo dự án cuối khóa** của giảng viên.

---

## 1. Sơ đồ Kiến trúc & Quy trình Xử lý Hệ thống (Mục 2.3 & 2.4 Báo cáo)

```mermaid
flowchart LR
    U["Người dùng (Streamlit UI)"] -->|"1. Nhập tin nhắn"| API["FastAPI Backend (/predict)"]
    API -->|"2. Tiền xử lý (clean_text)"| ML["Scikit-learn Pipeline (TF-IDF + Best Model)"]
    ML -->|"3. Nhãn + Độ tin cậy + Dấu hiệu rủi ro"| API
    API -->|"4. Lưu lịch sử"| DB[("SQLite (data/app.db)")]
    API -->|"5. Trả kết quả"| U
    U -->|"6. Gửi phản hồi Đúng/Sai (/feedback)"| DB
    U -->|"7. Kích hoạt Retrain (/retrain)"| TRAIN["Huấn luyện lại (src/train.py)"]
    CSV[("Dataset gốc (messages_dataset.csv)")] --> TRAIN
    DB -->|"Dữ liệu phản hồi"| TRAIN
    TRAIN -->|"Cập nhật model & metrics"| ML
```

### Quy trình xử lý chi tiết:
1. **Tiền xử lý (`src/preprocess.py`)**: Chuyển chữ thường, chuẩn hóa URL (`token_url`), số điện thoại (`token_phone`), số rời rạc (`token_num`), loại bỏ ký tự đặc biệt dư thừa nhưng giữ dấu tiếng Việt, đồng thời trích xuất các dấu hiệu rủi ro giải thích được (URL, tệp `.apk/.exe`, từ khóa OTP/mật khẩu, ngôn ngữ khẩn cấp).
2. **Vector hóa & Phân loại (`src/train.py`)**: Biến đổi văn bản thành vector bằng `TfidfVectorizer(ngram_range=(1, 2), max_features=5000)` và phân loại qua 3 mô hình: **Multinomial Naive Bayes**, **Logistic Regression**, **Random Forest**.
3. **Lưu trữ & Vòng lặp MLOps (`src/database.py`, `app/api.py`)**: Mọi lượt dự đoán và phản hồi Đúng/Sai được lưu vào SQLite. Khi kích hoạt `/retrain`, hệ thống gộp dữ liệu phản hồi với dataset gốc để huấn luyện lại và cập nhật mô hình tốt nhất.

---

## 2. Ánh xạ chi tiết vào Mẫu Báo cáo Dự án Cuối khóa

| Mục trong Báo cáo | Nguồn dữ liệu / Minh chứng từ dự án |
|---|---|
| **1. Giới thiệu (1.1 - 1.4)** | Mô tả bài toán lọc tin nhắn Spam & Phishing; mục tiêu xây dựng hệ thống nhẹ, dễ triển khai; thành viên & lịch trình tự điền theo nhóm. |
| **2.1. Thu thập dữ liệu** | Dataset `data/messages_dataset.csv` gồm **140 mẫu** (70 `ham`, 30 `spam_promo`, 40 `malicious_phishing`) song ngữ Việt - Anh. |
| **2.2. Phương pháp huấn luyện** | Pipeline TF-IDF (unigram + bigram) kết hợp 3 thuật toán: Multinomial Naive Bayes, Logistic Regression, Random Forest; chia Train/Test 80/20 có phân tầng (`stratify`). |
| **2.3 & 2.4. Quy trình & Sơ đồ hệ thống** | Dùng sơ đồ Mermaid ở Mục 1 tài liệu này và luồng FastAPI <-> Streamlit <-> SQLite. |
| **3.1. Tiền xử lý dữ liệu** | Trình bày hàm `clean_text()` và `extract_risk_signals()` trong `src/preprocess.py`. |
| **3.2. Phân tích dữ liệu khám phá (EDA)** | Chèn 3 ảnh sinh ra tại `reports/figures/`: `eda_class_distribution.png`, `eda_message_length.png`, `eda_top_keywords.png`. |
| **3.3. Xây dựng mô hình** | Chèn bảng so sánh 4 chỉ số (Accuracy, Precision, Recall, F1-score) từ `models/metrics.json` và 2 ảnh: `model_comparison.png`, `confusion_matrix.png`. |
| **3.4. Giao diện người dùng** | Chụp ảnh màn hình 4 tab trên Streamlit (`http://localhost:8501`): Kiểm tra tin nhắn, Thống kê & Lịch sử, EDA & So sánh mô hình, MLOps & Cải tiến. |
| **3.5. Kiểm thử và cải tiến** | Trình bày kết quả chạy `pytest -v` (3 file test trong `tests/`), pipeline GitHub Actions (`.github/workflows/ci.yml`), và cơ chế Feedback -> Retrain. |
| **4. Projected Impact (4.1 - 4.2)** | Lợi ích giảm rủi ro lừa đảo qua tin nhắn; hướng phát triển: mở rộng dataset lớn hơn, hỗ trợ mô hình ngôn ngữ (PhoBERT), tích hợp webhook Telegram/Zalo. |
| **5. Kết luận** | Tổng kết hệ thống đã đáp ứng đầy đủ mục tiêu phân loại, đánh giá, lưu trữ và MLOps cơ bản. |

---

## 3. Ánh xạ nhanh vào Mẫu Kế hoạch Dự án
- **Tên đề tài:** Hệ thống Lọc Spam và Tin nhắn Độc hại trên Nền tảng Nhắn tin.
- **Mục tiêu:** Xây dựng ứng dụng web phân loại tin nhắn bình thường (Ham) và Spam/Độc hại theo thời gian thực với độ tin cậy rõ ràng, có lưu lịch sử, thống kê và vòng lặp cải tiến mô hình.
- **Phương pháp:** Tiền xử lý văn bản + TF-IDF + So sánh 3 mô hình Scikit-learn (Naive Bayes, Logistic Regression, Random Forest) đánh giá bằng Accuracy, Precision, Recall, F1-score.
- **Dữ liệu:** Tập dữ liệu tin nhắn `data/messages_dataset.csv` (140 mẫu đa dạng tiếng Việt & tiếng Anh) và dữ liệu phản hồi thực tế từ SQLite.
- **Đầu ra mong muốn:** API FastAPI, Giao diện Streamlit demo hoàn chỉnh, bộ biểu đồ EDA & đánh giá mô hình, Dockerfile và CI/CD pipeline.
