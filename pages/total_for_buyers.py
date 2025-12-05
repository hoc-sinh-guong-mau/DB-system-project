
import streamlit as st
import pandas as pd
from db import exec_scalar
from schemas import TongTienFilter, ValidationErrorType


def page_total_for_buyers():
    st.title("Tổng tiền đã mua của người mua")

    col1, col2, col3 = st.columns(3)
    with col1:
        ma_nguoi_mua = st.text_input("Mã người mua (VD: ND001)")
    with col2:
        ngay_bd = st.date_input("Ngày bắt đầu", value=pd.to_datetime("2025-01-01"))
    with col3:
        ngay_kt = st.date_input("Ngày kết thúc", value=pd.to_datetime("2025-12-31"))

    if st.button("Tính tổng tiền", key="btn_calc_tong_tien"):
        try:
            filt = TongTienFilter(
                ma_nguoi_mua=ma_nguoi_mua, ngay_bat_dau=ngay_bd, ngay_ket_thuc=ngay_kt
            )
        except ValidationErrorType as ve:
            st.error(f"Lỗi tham số: {ve.errors()[0]['msg']}")
            return

        value = exec_scalar(
            "SELECT dbo.fn_TongTienDaMua_CuaNguoiMua(:ma, :bd, :kt)",
            {"ma": filt.ma_nguoi_mua, "bd": filt.ngay_bat_dau, "kt": filt.ngay_ket_thuc},
        )

        if value is None:
            st.warning("Không có giá trị trả về.")
        elif value == -1:
            st.error("Người mua không tồn tại.")
        elif value == -2:
            st.error("Khoảng ngày không hợp lệ (ngày bắt đầu > ngày kết thúc).")
        else:
            st.success(f"Tổng tiền đã mua: {value:,.0f} đ (đã tính khuyến mãi nếu đủ điều kiện).")
