
import streamlit as st
import pyodbc
from db import get_engine


def check_login(username: str, password: str):
    # Dùng pyodbc trực tiếp cho đơn giản
    import urllib.parse
    conn_str = urllib.parse.quote_plus(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        "SERVER=KHIL;"
        "DATABASE=Thuongmai;"
        "Trusted_Connection=yes;"
        "Encrypt=yes;"
        "TrustServerCertificate=yes;"
    )
    conn = pyodbc.connect(urllib.parse.unquote_plus(conn_str))
    try:
        cur = conn.cursor()
        cur.execute(
            """
            SELECT MaNguoiDung, HoTen, VaiTro
            FROM NguoiDung
            WHERE TenDangNhap = ? AND MatKhau = ?
            """,
            (username, password),
        )
        row = cur.fetchone()
        return row
    finally:
        conn.close()


def page_login():
    st.title("Đăng nhập hệ thống")

    col1, col2 = st.columns([2, 3])
    with col1:
        username = st.text_input("Tên đăng nhập")
        password = st.text_input("Mật khẩu", type="password")

        if st.button("Đăng nhập", key="btn_login"):
            if not username or not password:
                st.error("Vui lòng nhập đầy đủ tên đăng nhập và mật khẩu.")
                return

            row = check_login(username, password)
            if row:
                st.session_state["user_id"] = row.MaNguoiDung
                st.session_state["role"] = row.VaiTro
                st.session_state["ho_ten"] = row.HoTen

                if row.VaiTro == "Người bán":
                    st.session_state["current_page"] = "seller_dashboard"
                elif row.VaiTro == "Người mua":
                    st.session_state["current_page"] = "buyer_home"
                else:
                    st.session_state["current_page"] = "admin_home"

                st.success("Đăng nhập thành công.")
                st.rerun()
            else:
                st.error("Sai tên đăng nhập hoặc mật khẩu.")

    with col2:
        st.markdown("### Tài khoản demo")
        st.markdown(
            """
            - Người mua: `nguyenvana` / `pass123`  
            - Người bán: `shopthoitrang` / `pass123`, `shopdientu` / `pass123`  
            - Admin: `admin01` / `adminpass`
            """
        )
