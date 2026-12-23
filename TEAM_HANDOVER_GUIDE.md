# 📘 TÀI LIỆU BÀN GIAO DỰ ÁN CHO NHÓM (`TEAM_HANDOVER_GUIDE.md`)

> Tài liệu này được viết dành riêng cho **3 thành viên còn lại trong nhóm**, giúp mọi người hiểu toàn bộ sản phẩm, tự chạy được hệ thống trên máy cá nhân, biết cách demo và bắt tay vào viết báo cáo ngay mà **không cần tự đọc hết source code**.

---

## A. Tổng quan sản phẩm

### 1. Dự án giải quyết vấn đề gì?
Người dùng điện thoại và mạng xã hội hiện nay thường xuyên nhận phải:
- **Tin nhắn quảng cáo (Spam):** Rác, mời chào mua hàng, vay vốn, trúng thưởng ảo.
- **Tin nhắn độc hại / Lừa đảo (Phishing):** Giả mạo ngân hàng, công an, bưu điện, sàn thương mại điện tử gửi đường link giả hoặc dụ nhập mã OTP, mật khẩu, tải file `.apk`/`.exe`.

Hệ thống của nhóm giúp **tự động phân loại tin nhắn** thành **An toàn (`ham`)** hoặc **Spam / Tin nhắn độc hại (`spam`)** theo thời gian thực, kèm **độ tin cậy (%)** và **các dấu hiệu cảnh báo rủi ro** dễ hiểu cho người dùng.

### 2. Người dùng sử dụng hệ thống như thế nào?
1. Mở giao diện web **Streamlit** (`http://localhost:8501`).
2. Dán nội dung tin nhắn vào ô kiểm tra (hoặc chọn nhanh mẫu thử ở thanh bên trái).
3. Nhấn **Phân tích tin nhắn** -> Xem kết quả (An toàn hay Spam/Độc hại), độ tin cậy (%) và lý do cảnh báo.
4. Nếu thấy máy đoán đúng hoặc sai, bấm **👍 Dự đoán đúng** hoặc **👎 Dự đoán sai** để lưu phản hồi.
5. Xem lại toàn bộ lịch sử, thống kê, biểu đồ EDA, bảng so sánh 3 mô hình AI và có thể bấm **Huấn luyện lại mô hình (Retrain)** ngay trên giao diện.

### 3. Hệ thống phân biệt tin nhắn bình thường, quảng cáo và lừa đảo ra sao?
Hệ thống kết hợp **2 lớp**:
1. **Mô hình Học máy (Machine Learning):** Học từ 140 tin nhắn mẫu (gồm tin nhắn bình thường, tin nhắn quảng cáo và tin nhắn lừa đảo song ngữ Việt - Anh) bằng kỹ thuật TF-IDF + thuật toán phân loại.
2. **Bộ trích xuất dấu hiệu rủi ro (`extract_risk_signals`):** Kiểm tra thêm các dấu hiệu nguy hiểm đặc trưng như:
   - Có chứa đường link (URL) bên ngoài.
   - Nhắc tới file cài đặt/nén nguy hiểm (`.apk`, `.exe`, `.scr`, `.zip`).
   - Đòi hỏi thông tin nhạy cảm (`OTP`, `CVV`, `mật khẩu`, `CCCD`, `Internet Banking`).
   - Dùng từ ngữ hù dọa, ép khẩn cấp (`bị khóa`, `vô hiệu hóa`, `triệu tập`, `ngay lập tức`).
   - Dùng từ khóa trúng thưởng/quảng cáo bất thường (`trúng thưởng`, `khuyến mãi`, `lãi suất 0%`).

---

## B. Công nghệ sử dụng

| Công nghệ | Vai trò trong dự án (giải thích ngắn gọn) |
|---|---|
| **Python** | Ngôn ngữ lập trình chính cho toàn bộ hệ thống. |
| **Scikit-learn** | Thư viện Machine Learning dùng để biến đổi văn bản (TF-IDF) và huấn luyện 3 mô hình (Naive Bayes, Logistic Regression, Random Forest). |
| **TF-IDF** | Kỹ thuật biến đổi câu chữ thành các con số (vector) dựa trên tần suất xuất hiện của từ và mức độ quan trọng của từ đó. |
| **FastAPI** | Tạo Backend API (nhận tin nhắn từ giao diện, gọi mô hình AI dự đoán, lưu SQLite và trả kết quả). |
| **Streamlit** | Tạo giao diện Web demo trực quan bằng Python (4 tab chức năng) mà không cần viết HTML/CSS/JS phức tạp. |
| **SQLite** | Cơ sở dữ liệu gọn nhẹ dạng 1 file (`app.db`) để lưu lịch sử dự đoán và phản hồi của người dùng. |
| **Docker & Docker Compose** | Đóng gói toàn bộ môi trường (Python + thư viện + API + UI) để máy nào cài Docker cũng chạy giống hệt nhau chỉ với 1 câu lệnh. |

---

## C. Hướng dẫn chạy dự án trên máy cá nhân

### 1. Cần cài đặt phần mềm gì?
- **Git** (để tải code từ GitHub).
- **Docker Desktop** (khuyên dùng vì chạy 1 lệnh là xong, không lỗi thư viện).
  - *Lưu ý trên Windows:* Sau khi cài Docker Desktop, nhớ **khởi động lại máy** và mở sẵn app **Docker Desktop** cho đến khi thấy trạng thái *Engine running*.

### 2. Cách tải source code từ GitHub
Mở Terminal (PowerShell trên Windows hoặc Terminal trên macOS) và chạy:
```bash
git clone https://github.com/Tamisimi/Project_Message_Filtering_System.git
cd Project_Message_Filtering_System
```

### 3. Cách chạy bằng Docker Compose
```bash
docker compose up --build
```
*(Lần đầu build sẽ mất khoảng 1–2 phút để tải Python image và cài thư viện. Khi thấy log hiện `Uvicorn running on http://0.0.0.0:8000` và `You can now view your Streamlit app in your browser` là thành công).*

### 4. Đường dẫn truy cập
- **Giao diện Demo (Streamlit):** http://localhost:8501
- **Tài liệu API (FastAPI Swagger):** http://localhost:8000/docs
- **Kiểm tra trạng thái Backend:** http://localhost:8000/health

### 5. Cách dừng hệ thống
- Nếu đang chạy ở cửa sổ terminal: nhấn `Ctrl + C`.
- Hoặc mở terminal khác tại thư mục dự án và chạy:
```bash
docker compose down
```

### 6. Cách xử lý các lỗi thường gặp
| Lỗi gặp phải | Nguyên nhân & Cách khắc phục |
|---|---|
| `docker : The term 'docker' is not recognized` | Chưa cài Docker hoặc mới cài chưa khởi động lại máy. Hãy restart máy và mở Docker Desktop. |
| `error during connect...` / Docker daemon chưa chạy | Bạn chưa mở ứng dụng **Docker Desktop**. Hãy mở lên và đợi 30 giây cho Docker khởi động xong. |
| Nhập sai lệnh `docker compose ip build` | Lệnh đúng là `docker compose up --build` (chữ `up` và có hai dấu gạch ngang `--`). |
| Cổng `8000` hoặc `8501` đang bị chiếm | Tắt các chương trình/container cũ bằng `docker compose down` rồi chạy lại. |
| Giao diện báo *Backend chưa sẵn sàng* | Đợi 5–10 giây để container `api` khởi động xong rồi nhấn F5 tải lại trang. |

---

## D. Hướng dẫn sử dụng và demo

1. **Kiểm tra tin nhắn (Tab 1 - 🔍 Kiểm tra Tin nhắn):**
   - Nhập tin nhắn vào ô văn bản hoặc chọn 1 mẫu ở thanh **Mẫu thử nhanh** bên trái.
   - Bấm **🚀 Phân tích tin nhắn**.
   - Quan sát kết quả: thẻ màu xanh (An toàn - Ham) hoặc màu đỏ (Cảnh báo Spam/Độc hại), thanh % độ tin cậy, danh sách dấu hiệu rủi ro và chi tiết tiền xử lý.
2. **Gửi phản hồi (Tab 1 - cột bên phải):**
   - Bấm **👍 Dự đoán đúng** hoặc **👎 Dự đoán sai** để lưu phản hồi vào SQLite.
3. **Xem thống kê & lịch sử (Tab 2 - 📊 Thống kê & Lịch sử):**
   - Xem tổng số lượt kiểm tra, số lượng Spam/Ham, độ tin cậy trung bình, biểu đồ cột và bảng lịch sử có bộ lọc.
4. **Xem EDA & So sánh mô hình (Tab 3 - 🧠 EDA & So sánh Mô hình):**
   - Xem bảng so sánh Accuracy, Precision, Recall, F1-score của 3 mô hình và 5 biểu đồ trực quan.
5. **Huấn luyện lại mô hình - MLOps (Tab 4 - ⚙️ MLOps & Cải tiến):**
   - Xem danh sách phản hồi mới từ người dùng và bấm **🔄 Huấn luyện lại mô hình (Retrain Pipeline)** để mô hình học thêm từ dữ liệu phản hồi.

**Tin nhắn mẫu để demo nhanh:**
- **Ham:** `Chiều nay 4h nhóm mình họp ở thư viện tầng 3 để ghép slide báo cáo nhé.`
- **Spam quảng cáo:** `CHÚC MỪNG! Thuê bao của bạn trúng thưởng iPhone 16 Pro Max. Soạn DK gửi 8099 ngay!`
- **Tin nhắn độc hại (Phishing):** `CẢNH BÁO BẢO MẬT: Tài khoản ngân hàng của bạn bị khóa tạm thời. Truy cập http://bank-verify-login.example.com và nhập mã OTP ngay!`

---

## E. Giải thích Machine Learning (Mức dễ hiểu)

1. **Dataset & Phân chia dữ liệu:**
   - File `data/messages_dataset.csv` gồm **140 tin nhắn** (70 tin nhắn `ham` bình thường, 30 tin nhắn `spam_promo` quảng cáo, 40 tin nhắn `malicious_phishing` lừa đảo/độc hại) với cả tiếng Việt và tiếng Anh.
   - Dữ liệu được chia theo tỷ lệ **80% Train (112 mẫu)** để máy học và **20% Test (28 mẫu)** để chấm điểm khách quan (`stratify` giúp giữ cân bằng tỷ lệ Ham/Spam ở cả 2 tập).
2. **Tiền xử lý văn bản (`src/preprocess.py`):**
   - Chuyển toàn bộ chữ hoa thành chữ thường.
   - Thay mọi đường link (`https://...`) thành từ khóa chung `token_url`, số điện thoại thành `token_phone`, số rời rạc thành `token_num`. *Lý do:* Giúp mô hình nhận ra "cứ có link lạ + số lạ" là dấu hiệu spam thay vì phải nhớ từng đường link cụ thể.
   - Xóa ký tự đặc biệt thừa nhưng vẫn giữ nguyên dấu tiếng Việt.
3. **TF-IDF hoạt động ra sao?**
   - Máy tính không hiểu chữ nên TF-IDF chuyển mỗi tin nhắn thành dãy số. Từ nào xuất hiện nhiều trong tin nhắn đó (TF) nhưng ít xuất hiện ở các tin nhắn khác (IDF) sẽ có điểm số cao hơn (ví dụ: `otp`, `trúng thưởng`, `token_url`). Hệ thống dùng cả từ đơn và cụm 2 từ (`ngram_range=(1, 2)`).
4. **3 mô hình học máy được sử dụng:**
   - **Multinomial Naive Bayes:** Tính xác suất dựa trên tần suất từ xuất hiện (rất nhanh, cực kỳ phù hợp với bài toán phân loại văn bản/spam).
   - **Logistic Regression:** Học trọng số cho từng từ khóa rồi tính xác suất tin nhắn thuộc lớp Spam hay Ham.
   - **Random Forest:** Kết hợp nhiều "cây quyết định" bỏ phiếu để đưa ra kết quả cuối cùng.
5. **Các chỉ số đánh giá:**
   - **Accuracy:** Tỷ lệ đoán đúng trên tổng số tin nhắn test.
   - **Precision:** Trong các tin nhắn máy báo là Spam, có bao nhiêu % thực sự là Spam (giảm báo nhầm tin nhắn quan trọng).
   - **Recall:** Trong tất cả tin nhắn Spam thực tế, máy bắt được bao nhiêu % (tránh bỏ lọt tin nhắn lừa đảo).
   - **F1-score:** Trung bình điều hòa giữa Precision và Recall — dùng để chọn ra **mô hình tốt nhất**.
6. **Kết quả thực nghiệm thực tế (`models/metrics.json`):**
   - Khi chạy trên 140 mẫu gốc (112 train / 28 test):
     - **Multinomial Naive Bayes** đạt kết quả tốt nhất: **Accuracy = 92.86%**, **Precision = 87.50%**, **Recall = 100.00%**, **F1-score = 93.33%**.
     - **Logistic Regression:** Accuracy = 89.29%, Precision = 82.35%, Recall = 100.00%, F1-score = 90.32%.
     - **Random Forest:** Accuracy = 89.29%, Precision = 100.00%, Recall = 78.57%, F1-score = 88.00%.
   - *(Lưu ý: Nếu bạn bấm Retrain sau khi gửi thêm feedback, file `models/metrics.json` sẽ tự động cập nhật theo số liệu mới nhất).*

---

## F. Hướng dẫn làm báo cáo (Đối chiếu đề cương môn học)

### 1. Hướng dẫn từng mục trong Báo cáo
- **Mục 1. Giới thiệu (1.1 - 1.4):**
  - Trình bày bối cảnh vấn nạn tin nhắn rác và lừa đảo trực tuyến, lý do chọn đề tài, mục tiêu xây dựng hệ thống nhẹ, dễ triển khai.
  - Điền thông tin nhóm, vai trò thành viên và lịch trình thực hiện theo mẫu của giảng viên.
- **Mục 2. Triển khai dự án (2.1 - 2.4):**
  - **2.1 Thu thập dữ liệu:** Mô tả dataset `data/messages_dataset.csv` (140 mẫu, 3 nhóm chi tiết `ham`, `spam_promo`, `malicious_phishing`, song ngữ Việt - Anh).
  - **2.2 Phương pháp huấn luyện:** Mô tả quy trình TF-IDF (`ngram_range=(1,2)`) và 3 mô hình trong `src/train.py`.
  - **2.3 & 2.4 Quy trình & Sơ đồ hệ thống:** Lấy sơ đồ kiến trúc và mô tả luồng xử lý từ `docs/ARCHITECTURE_AND_REPORT_GUIDE.md` (Streamlit -> FastAPI -> Preprocess/ML -> SQLite -> Feedback/Retrain).
- **Mục 3. Kết quả (3.1 - 3.5):**
  - **3.1 Tiền xử lý dữ liệu:** Giải thích các bước trong `src/preprocess.py` (chuẩn hóa URL, SĐT, chữ thường, giữ dấu tiếng Việt).
  - **3.2 EDA:** Chèn 3 ảnh từ `reports/figures/`: `eda_class_distribution.png`, `eda_message_length.png`, `eda_top_keywords.png` và số liệu độ dài trung bình từ `REPORT_DATA.md`.
  - **3.3 Xây dựng mô hình:** Chèn bảng so sánh 3 mô hình từ `REPORT_DATA.md` (hoặc `models/metrics.json`) và 2 ảnh: `model_comparison.png`, `confusion_matrix.png`.
  - **3.4 Giao diện người dùng:** Chạy Streamlit (`http://localhost:8501`) và chụp ảnh màn hình 4 tab để chèn vào báo cáo.
  - **3.5 Kiểm thử & Cải tiến:** Trình bày kết quả chạy `pytest -v` (5/5 test pass), CI/CD với GitHub Actions (`.github/workflows/ci.yml`), và vòng lặp MLOps Feedback -> Retrain.
- **Mục 4. Projected Impact & Mục 5. Kết luận:**
  - **4.1 Lợi ích:** Hỗ trợ người dùng phát hiện nhanh tin nhắn lừa đảo, giảm thiểu rủi ro mất tài khoản/OTP.
  - **4.2 Hướng phát triển:** Mở rộng bộ dữ liệu lớn hơn, tích hợp mô hình ngôn ngữ tiếng Việt (PhoBERT), kết nối webhook Telegram/Zalo.
  - **5. Kết luận:** Khẳng định sản phẩm đã hoàn thành đầy đủ chức năng cốt lõi, chạy ổn định bằng Docker.

### 2. Gợi ý phân công 3 thành viên viết báo cáo
- **Thành viên 1 (Phần Giới thiệu & Hệ thống):** Viết Mục 1 (Giới thiệu, phân công, lịch trình), Mục 2.3 & 2.4 (Quy trình & Sơ đồ kiến trúc), Mục 5 (Kết luận).
- **Thành viên 2 (Phần Dữ liệu & Mô hình AI):** Viết Mục 2.1, 2.2 và Mục 3.1, 3.2, 3.3 (Dữ liệu, Tiền xử lý, EDA, Bảng so sánh mô hình & biểu đồ).
- **Thành viên 3 (Phần Giao diện, Kiểm thử & Tác động):** Chụp ảnh giao diện demo viết Mục 3.4, Mục 3.5 (Kiểm thử Pytest, Docker, CI/CD, MLOps) và Mục 4 (Projected Impact).

### 3. Bảng ánh xạ File Source Code <-> Nội dung Báo cáo

| Nội dung trong Báo cáo | File Source Code liên quan |
|---|---|
| Dữ liệu đầu vào (Mục 2.1) | `data/messages_dataset.csv` |
| Tiền xử lý & dấu hiệu rủi ro (Mục 3.1) | `src/preprocess.py` |
| Phân tích EDA & 3 biểu đồ EDA (Mục 3.2) | `src/eda.py`, `reports/figures/eda_*.png` |
| Huấn luyện, so sánh 3 mô hình & Confusion Matrix (Mục 2.2, 3.3) | `src/train.py`, `models/metrics.json`, `reports/figures/model_comparison.png`, `reports/figures/confusion_matrix.png` |
| Lưu trữ SQLite (Mục 2.3) | `src/database.py` |
| Backend API & Retrain (Mục 2.3, 2.4) | `app/api.py` |
| Giao diện người dùng Streamlit (Mục 3.4) | `app/ui.py` |
| Kiểm thử & CI/CD, Docker (Mục 3.5) | `tests/*.py`, `Dockerfile`, `docker-compose.yml`, `.github/workflows/ci.yml` |
