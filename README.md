# WEB demo Hệ Cơ Sở Dữ Liệu (KQNN E-Commerce)

---

## 1. tạo môi trường ảo:

Windows: python -m venv .venv

Linux: python3 -m venv .venv

## 2. tải thử viện:

pip install -r requirements.txt

## 3. Điều chỉnh kết nối DB ở file db.py

"DRIVER={ODBC Driver 17 for SQL Server};" // kiểm tra phiên bản ODBC Driver
"SERVER= ;" // Tên Server
"DATABASE=Thuongmai;" // Tên DB ( mặc định là Thuongmai)
"Trusted_Connection=yes;"
"Encrypt=yes;"
"TrustServerCertificate=yes;"

Có thể thêm user và passwword nếu kết nối bằng SQL server. chi tiết:

https://docs.streamlit.io/develop/tutorials/databases

https://www.sqlalchemy.org/

## 4. Chạy streamlit

streamlit run app.py
