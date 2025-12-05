
import streamlit as st
from db import exec_proc_select
import pandas as pd


def page_seller_dashboard():
    st.title("Bảng điều khiển người bán")

    ma_nguoi_ban = st.session_state.get("user_id")
    if not ma_nguoi_ban:
        st.error("Phiên đăng nhập không hợp lệ. Vui lòng đăng nhập lại.")
        return

    st.markdown("#### Tổng quan sản phẩm của bạn")

    # GỌI PROC: lấy toàn bộ sản phẩm của seller, không filter
    params = {
        "@MaNguoiBan": ma_nguoi_ban,
        "@TuKhoaTen": None,
        "@MaDanhMuc": None,
        "@TrangThaiFilter": None,
        "@SapXepTheo": "Ten",
    }

    try:
        df = exec_proc_select("sp_TimKiemSanPham_ChoNguoiBan", params)
    except Exception as e:
        st.error(f"Lỗi khi tải danh sách sản phẩm: {e}")
        return

    if df is None or df.empty:
        st.info("Bạn chưa có sản phẩm nào. Hãy vào mục **Quản lý sản phẩm** để tạo mới.")
        return

    # Một chút thống kê nhanh
    col_m1, col_m2, col_m3 = st.columns(3)
    with col_m1:
        st.metric("Tổng số sản phẩm", len(df))
    with col_m2:
        st.metric("Sản phẩm còn hàng",
                  int((df["TrangThaiSanPham"] == "Còn hàng").sum()))
    with col_m3:
        st.metric("Sản phẩm ngừng bán",
                  int((df["TrangThaiSanPham"] == "Ngừng bán").sum()))

    st.markdown("---")
    st.subheader("Danh sách sản phẩm")

    # GRID CARD HIỂN THỊ SẢN PHẨM
    num_cols = 3
    for i in range(0, len(df), num_cols):
        row_chunk = df.iloc[i:i + num_cols]
        cols = st.columns(len(row_chunk))
        for col, (_, sp) in zip(cols, row_chunk.iterrows()):
            with col:
                st.markdown(
                    f"""
                    <div class="product-card">
                        <div class="product-header">
                            <span class="product-id">{sp['MaSanPham']}</span>
                            <span class="product-status badge status-{sp['TrangThaiSanPham']}">
                                {sp['TrangThaiSanPham']}
                            </span>
                        </div>
                        <div class="product-title">{sp['TenSanPham']}</div>
                        <div class="product-meta">
                            <span class="price">{sp['GiaBan']:,} đ</span><br/>
                            <span class="category">{sp['TenDanhMuc']}</span>
                        </div>
                        <div class="product-footer">
                            <span class="shop-name">{sp['TenCuaHang']}</span><br/>
                            <span class="owner">Chủ shop: {sp['TenChuShop']}</span>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
