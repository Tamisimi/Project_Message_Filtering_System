# 🎬 KỊCH BẢN DEMO SẢN PHẨM (`DEMO_SCRIPT.md`)

> Thời lượng gợi ý: **5 – 7 phút** khi thuyết trình bảo vệ trước giảng viên.

---

## Bước 0: Chuẩn bị trước khi lên thuyết trình
1. Bật sẵn Docker Desktop và chạy `docker compose up` trước khi vào phòng/lên bảng.
2. Mở sẵn 2 tab trình duyệt:
   - Tab 1: `http://localhost:8501` (Giao diện chính Streamlit).
   - Tab 2: `http://localhost:8000/docs` (API Swagger để giảng viên thấy backend thực tế).

---

## Bước 1: Giới thiệu nhanh kiến trúc (30 giây)
- **Lời dẫn:** *"Thưa thầy/cô, hệ thống của nhóm em gồm Frontend bằng Streamlit, Backend API bằng FastAPI, cơ sở dữ liệu SQLite và lõi Machine Learning dùng Scikit-learn (TF-IDF + 3 mô hình), toàn bộ được đóng gói chạy ổn định qua Docker Compose."*
- Chỉ vào thanh bên trái Streamlit cho thấy trạng thái **Backend: Online** và mô hình tốt nhất đang chạy (**Multinomial Naive Bayes**).

---

## Bước 2: Demo phân loại tin nhắn theo thời gian thực (2 phút)
Ở **Tab 1 (`🔍 Kiểm tra Tin nhắn`)**, thử lần lượt 3 trường hợp:

1. **Tin nhắn bình thường (Ham):**
   - Chọn mẫu *"Tin nhắn bình thường (Ham)"* hoặc gõ: `Chiều nay 4h nhóm mình họp ở thư viện tầng 3 để ghép slide báo cáo nhé.`
   - Bấm **🚀 Phân tích tin nhắn**.
   - **Chỉ ra:** Kết quả màu xanh **AN TOÀN (HAM)** kèm độ tin cậy %.

2. **Tin nhắn quảng cáo (Spam):**
   - Chọn mẫu *"Tin nhắn quảng cáo (Spam)"*: `CHÚC MỪNG! Thuê bao của bạn trúng thưởng iPhone 16 Pro Max. Soạn DK gửi 8099 ngay!`
   - Bấm **🚀 Phân tích tin nhắn**.
   - **Chỉ ra:** Kết quả màu đỏ **SPAM / TIN NHẮN ĐỘC HẠI**, độ tin cậy và dấu hiệu từ khóa quảng cáo/trúng thưởng.

3. **Tin nhắn lừa đảo / Độc hại (Phishing):**
   - Chọn mẫu *"Tin nhắn độc hại / Lừa đảo (Phishing)"*: `CẢNH BÁO BẢO MẬT: Tài khoản ngân hàng của bạn bị khóa tạm thời. Truy cập http://bank-verify-login.example.com và nhập mã OTP ngay!`
   - Bấm **🚀 Phân tích tin nhắn**.
   - **Chỉ ra:** Hệ thống không chỉ phân loại `spam` mà còn giải thích được **3 dấu hiệu rủi ro**: chứa URL bên ngoài, yêu cầu thông tin nhạy cảm (OTP), ngôn ngữ gây áp lực khẩn cấp. Mở phần *Xem chi tiết tiền xử lý & xác suất* để minh họa `token_url`.

---

## Bước 3: Demo lưu phản hồi & Thống kê lịch sử (1 phút)
1. Ở cột bên phải của kết quả vừa dự đoán, bấm **👍 Dự đoán đúng** (hoặc **👎 Dự đoán sai** với một câu khó để minh họa việc sửa nhãn).
2. Chuyển sang **Tab 2 (`📊 Thống kê & Lịch sử`)**:
   - Chỉ ra số lượng tin nhắn vừa kiểm tra đã được cập nhật ngay vào **SQLite** (Tổng lượt kiểm tra, Spam/Ham, Độ tin cậy TB, biểu đồ và bảng lịch sử bên dưới).

---

## Bước 4: Demo EDA & So sánh 3 mô hình (1 phút)
1. Chuyển sang **Tab 3 (`🧠 EDA & So sánh Mô hình`)**:
   - Giới thiệu bảng so sánh **Multinomial Naive Bayes**, **Logistic Regression**, **Random Forest** với 4 chỉ số `Accuracy`, `Precision`, `Recall`, `F1-score`.
   - Giải thích vì sao chọn **Multinomial Naive Bayes** (đạt F1-score cao nhất **93.33%** và Recall **100%** trên tập test gốc, không bỏ lọt tin nhắn độc hại).
   - Kéo xuống chỉ nhanh 2 biểu đồ đánh giá (`Model Comparison`, `Confusion Matrix`) và 3 biểu đồ EDA.

---

## Bước 5: Demo vòng lặp MLOps Retrain (1 phút)
1. Chuyển sang **Tab 4 (`⚙️ MLOps & Cải tiến`)**:
   - Cho thấy danh sách phản hồi vừa lưu ở Bước 3 đã xuất hiện trong bảng.
   - Bấm **🔄 Huấn luyện lại mô hình (Retrain Pipeline)** -> hệ thống tự động gộp dữ liệu phản hồi mới vào dataset gốc, chạy lại EDA, train lại cả 3 mô hình và cập nhật `metrics.json` ngay lập tức.

---

## Bước 6: Kết thúc & Chuyển sang API Swagger (30 giây)
- Chuyển nhanh sang tab `http://localhost:8000/docs` để chứng minh hệ thống có REST API chuẩn, tách biệt Backend/Frontend và có bộ test tự động (`pytest` 5/5 pass) + GitHub Actions CI/CD.
