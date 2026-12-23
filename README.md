# 🛡️ Hệ thống Lọc Spam và Tin nhắn Độc hại trên Nền tảng Nhắn tin

Sản phẩm đồ án môn **Phát triển hệ thống thông minh**, xây dựng theo kiến trúc gọn nhẹ, dễ hiểu, dễ chạy và sẵn sàng demo/bảo vệ.

## 1. Tài liệu dành cho Nhóm & Thuyết trình
- 📘 **[TEAM_HANDOVER_GUIDE.md](TEAM_HANDOVER_GUIDE.md)** — Hướng dẫn đầy đủ cho 3 thành viên còn lại (công nghệ, cách chạy, giải thích ML và hướng dẫn viết từng mục báo cáo).
- 🎬 **[DEMO_SCRIPT.md](DEMO_SCRIPT.md)** — Kịch bản demo từng bước khi thuyết trình trước giảng viên.
- 📊 **[REPORT_DATA.md](REPORT_DATA.md)** — Tổng hợp số liệu thực nghiệm, bảng so sánh mô hình và danh sách hình ảnh đưa vào báo cáo.
- 📐 **[docs/ARCHITECTURE_AND_REPORT_GUIDE.md](docs/ARCHITECTURE_AND_REPORT_GUIDE.md)** — Sơ đồ kiến trúc Mermaid & ánh xạ chi tiết vào mẫu báo cáo.

## 2. Tech Stack
- **Ngôn ngữ:** Python 3.11
- **Machine Learning & EDA:** Scikit-learn (TF-IDF + Multinomial Naive Bayes, Logistic Regression, Random Forest), Pandas, Matplotlib, Seaborn
- **Backend API:** FastAPI + Uvicorn
- **Giao diện Demo:** Streamlit
- **Cơ sở dữ liệu:** SQLite (`data/app.db`)
- **MLOps / DevOps:** Vòng lặp Feedback -> Retrain, Docker, Docker Compose, GitHub Actions CI/CD, Pytest

## 3. Cấu trúc thư mục
```text
├── .github/workflows/ci.yml   # Pipeline CI/CD tự động lint, train & test
├── app/
│   ├── api.py                 # FastAPI backend (/predict, /feedback, /history, /stats, /models, /retrain)
│   └── ui.py                  # Giao diện Streamlit 4 tab
├── data/
│   └── messages_dataset.csv   # Dataset 140 tin nhắn (Ham, Spam quảng cáo, Tin nhắn độc hại/Phishing)
├── docs/
│   └── ARCHITECTURE_AND_REPORT_GUIDE.md
├── models/                    # Lưu mô hình tốt nhất (best_model.joblib) & kết quả (metrics.json)
├── reports/figures/           # 5 ảnh biểu đồ EDA & Đánh giá mô hình
├── src/
│   ├── config.py              # Đường dẫn và hằng số cấu hình
│   ├── database.py            # SQLite CRUD cho lịch sử & phản hồi
│   ├── eda.py                 # Phân tích dữ liệu khám phá & vẽ biểu đồ
│   ├── preprocess.py          # Tiền xử lý văn bản & trích xuất dấu hiệu rủi ro
│   └── train.py               # Huấn luyện & so sánh 3 mô hình Scikit-learn
├── tests/                     # Bộ kiểm thử Pytest (5 test cases)
├── DEMO_SCRIPT.md             # Kịch bản demo thuyết trình
├── REPORT_DATA.md             # Số liệu thực nghiệm & danh sách ảnh báo cáo
├── TEAM_HANDOVER_GUIDE.md     # Tài liệu bàn giao cho thành viên nhóm
├── Dockerfile
├── docker-compose.yml
├── pytest.ini
└── requirements.txt
```

## 4. Hướng dẫn chạy nhanh bằng Docker Compose (Khuyên dùng)

1. Tải source code về máy:
```bash
git clone https://github.com/Tamisimi/Project_Message_Filtering_System.git
cd Project_Message_Filtering_System
```

2. Khởi chạy toàn bộ hệ thống (mở sẵn Docker Desktop trước):
```bash
docker compose up --build
```

3. Truy cập:
- **Giao diện Demo (Streamlit):** http://localhost:8501
- **API Swagger Docs (FastAPI):** http://localhost:8000/docs

4. Chạy kiểm thử tự động trong container:
```bash
docker compose exec -T api python -m pytest -v
```

5. Dừng hệ thống:
```bash
docker compose down
```

## 5. Cách chạy trực tiếp bằng Python (Không dùng Docker)
```bash
python -m venv .venv
.\.venv\Scripts\Activate.ps1   # Windows PowerShell
pip install -r requirements.txt
python -m src.train
pytest -v
```
Mở 2 terminal để chạy Backend và Frontend:
```bash
uvicorn app.api:app --reload --port 8000
streamlit run app/ui.py
```
