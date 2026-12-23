# 📊 TỔNG HỢP SỐ LIỆU & HÌNH ẢNH CHO BÁO CÁO (`REPORT_DATA.md`)

> Tài liệu này tổng hợp **số liệu thực tế** trích xuất trực tiếp từ `models/metrics.json` và danh sách toàn bộ hình ảnh trong `reports/figures/` để các thành viên đưa vào báo cáo Word/Slide.

---

## 1. Thông tin Tập dữ liệu & EDA (`eda_summary`)

- **Nguồn dữ liệu:** `data/messages_dataset.csv`
- **Tổng số tin nhắn gốc:** `140` mẫu (song ngữ Việt - Anh)
- **Phân bố nhãn chính:**
  - `ham` (Tin nhắn bình thường): **70 mẫu** (50%)
  - `spam` (Spam quảng cáo & Tin nhắn độc hại): **70 mẫu** (50%, gồm 30 mẫu `spam_promo` và 40 mẫu `malicious_phishing`)
- **Độ dài trung bình tin nhắn:**
  - `ham`: **57.97** ký tự | **12.16** từ
  - `spam`: **103.61** ký tự | **17.76** từ
  - *Nhận xét đưa vào báo cáo:* Tin nhắn Spam và Lừa đảo thường dài gần gấp đôi tin nhắn bình thường do chứa nhiều thông tin mời chào, đường link URL và lời hù dọa/hướng dẫn thao tác.

---

## 2. Kết quả Huấn luyện & So sánh 3 Mô hình

### Bảng 1: Kết quả chuẩn trên Tập dữ liệu gốc (140 mẫu: 112 Train / 28 Test)
*(Kết quả khi build Docker image & chạy `python -m src.train` lần đầu)*

| Mô hình | Accuracy | Precision | Recall | F1-score | Ghi chú |
|---|---:|---:|---:|---:|---|
| **Multinomial Naive Bayes** | **0.9286** (92.86%) | **0.8750** (87.50%) | **1.0000** (100.00%) | **0.9333** (93.33%) | **Mô hình tốt nhất** |
| **Logistic Regression** | 0.8929 (89.29%) | 0.8235 (82.35%) | 1.0000 (100.00%) | 0.9032 (90.32%) | Đứng thứ 2 |
| **Random Forest** | 0.8929 (89.29%) | 1.0000 (100.00%) | 0.7857 (78.57%) | 0.8800 (88.00%) | Bỏ lọt một số mẫu spam |

### Bảng 2: Kết quả sau khi thử nghiệm MLOps Retrain với 1 mẫu phản hồi (141 mẫu: 112 Train / 29 Test)
*(Ghi nhận thực tế trong `models/metrics.json` sau khi test luồng `/feedback` -> `/retrain`)*

| Mô hình | Accuracy | Precision | Recall | F1-score |
|---|---:|---:|---:|---:|
| **Multinomial Naive Bayes** | **0.8966** | **0.8333** | **1.0000** | **0.9091** |
| **Logistic Regression** | 0.8621 | 0.8235 | 0.9333 | 0.8750 |
| **Random Forest** | 0.7241 | 0.8182 | 0.6000 | 0.6923 |

> **Gợi ý giải thích trong báo cáo:** Trong bài toán lọc tin nhắn độc hại/lừa đảo, chỉ số **Recall** rất quan trọng vì nếu bỏ lọt tin nhắn lừa đảo (False Negative) người dùng có thể bị mất tài khoản. **Multinomial Naive Bayes** đạt **Recall = 100%** và **F1-score cao nhất**, tốc độ huấn luyện và dự đoán cực nhanh nên được chọn làm mô hình chính.

---

## 3. Kết quả Kiểm thử Tự động (Pytest)
- Lệnh chạy: `docker compose exec -T api python -m pytest -v`
- Kết quả: **5/5 test cases PASSED** (`tests/test_preprocess.py`, `tests/test_model.py`, `tests/test_api.py`).

---

## 4. Danh sách Hình ảnh cần đưa vào Báo cáo

### A. Hình ảnh biểu đồ có sẵn trong `reports/figures/`
1. `reports/figures/eda_class_distribution.png` -> Chèn vào **Mục 3.2 (EDA)**: Phân bố nhãn Ham vs Spam và 3 nhóm chi tiết.
2. `reports/figures/eda_message_length.png` -> Chèn vào **Mục 3.2 (EDA)**: Phân bố độ dài ký tự của tin nhắn theo nhãn.
3. `reports/figures/eda_top_keywords.png` -> Chèn vào **Mục 3.2 (EDA)**: Top 15 từ/token xuất hiện nhiều nhất trong Spam & Tin nhắn độc hại.
4. `reports/figures/model_comparison.png` -> Chèn vào **Mục 3.3 (Xây dựng mô hình)**: Biểu đồ cột so sánh 4 chỉ số của 3 mô hình.
5. `reports/figures/confusion_matrix.png` -> Chèn vào **Mục 3.3 (Xây dựng mô hình)**: Ma trận nhầm lẫn của mô hình tốt nhất (Multinomial Naive Bayes).

### B. Ảnh chụp màn hình cần tự chụp khi mở `http://localhost:8501` (cho Mục 3.4)
1. **Ảnh 1:** Tab *Kiểm tra Tin nhắn* khi dự đoán 1 tin nhắn **Ham** (màu xanh).
2. **Ảnh 2:** Tab *Kiểm tra Tin nhắn* khi dự đoán 1 tin nhắn **Phishing / Độc hại** (màu đỏ, hiện đầy đủ dấu hiệu rủi ro & nút phản hồi).
3. **Ảnh 3:** Tab *Thống kê & Lịch sử* (có số liệu tổng hợp, biểu đồ và bảng lịch sử).
4. **Ảnh 4:** Tab *EDA & So sánh Mô hình* và Tab *MLOps & Cải tiến*.
5. **Ảnh 5 (tuỳ chọn):** Giao diện FastAPI Swagger tại `http://localhost:8000/docs`.
