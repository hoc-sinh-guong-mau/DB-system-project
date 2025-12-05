
import streamlit as st
import pyodbc
import pandas as pd
from db import exec_proc_select
from schemas import RevenueFilter, ValidationErrorType


def page_seller_revenue():
    if st.session_state.get("role") != "Người bán":
        st.error("Chỉ Người bán mới sử dụng được chức năng này.")
        return

    ma_nguoi_ban = st.session_state["user_id"]

    st.title(" Thống kê doanh số theo sản phẩm")

    col1, col2 = st.columns(2)
    with col1:
        ngay_bd = st.date_input("Ngày bắt đầu", value=pd.to_datetime("2025-01-01"))
    with col2:
        ngay_kt = st.date_input("Ngày kết thúc", value=pd.to_datetime("2025-12-31"))

    col3, col4 = st.columns(2)
    with col3:
        min_sl = st.number_input("Tổng số lượng tối thiểu (HAVING)", min_value=0, value=0)
    with col4:
        st.markdown(" ")

    if st.button("Xem thống kê", key="btn_view_revenue", type="primary"):
        try:
            filter_model = RevenueFilter(
                ma_nguoi_ban=ma_nguoi_ban,
                ngay_bat_dau=ngay_bd,
                ngay_ket_thuc=ngay_kt,
                min_so_luong=min_sl,
            )
        except ValidationErrorType as ve:
            st.error(f"Lỗi tham số: {ve.errors()[0]['msg']}")
            return

        params = {
            "@MaNguoiBan": filter_model.ma_nguoi_ban,
            "@NgayBatDau": filter_model.ngay_bat_dau,
            "@NgayKetThuc": filter_model.ngay_ket_thuc,
            "@MinSoLuongBan": filter_model.min_so_luong,
        }

        try:
            df = exec_proc_select("sp_ThongKeDoanhSoSanPham_ChoNguoiBan", params)
        except pyodbc.Error as e:
            st.error(f"Lỗi khi thống kê: {e}")
            return

        if df.empty:
            st.info("Không có dữ liệu phù hợp.")
            return

        st.subheader("Bảng thống kê")
        st.dataframe(df, width="stretch")

        if "TenSanPham" in df.columns and "TongDoanhThu" in df.columns:
            chart_df = df[["TenSanPham", "TongDoanhThu"]].set_index("TenSanPham")
            st.subheader("Biểu đồ doanh thu theo sản phẩm")
            st.bar_chart(chart_df)
