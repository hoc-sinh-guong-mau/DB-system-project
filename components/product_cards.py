
import streamlit as st
import pyodbc
from db import exec_proc_non_query
from schemas import ProductUpdate, ValidationErrorType


def render_product_cards(df, ma_nguoi_ban: str):
    """
    Hiển thị danh sách sản phẩm dạng thẻ.
    Mỗi thẻ có form sửa & nút Xóa/Ngừng bán -> gọi proc 2.1.
    """
    for _, row in df.iterrows():
        with st.container():
            st.markdown(
                f"""
                <div class="card">
                    <div class="card-title">Mã SP: {row['MaSanPham']} – {row['TenSanPham']}</div>
                    <b>Giá hiện tại:</b> {row['GiaBan']:,.0f} đ<br>
                    <b>Trạng thái:</b> {row['TrangThaiSanPham']}<br>
                    <b>Danh mục:</b> {row['TenDanhMuc']}<br>
                    <span class="subheader-muted">
                        Chỉnh sửa thông tin hoặc ngừng bán trực tiếp từ thẻ sản phẩm.
                    </span>
                </div>
                """,
                unsafe_allow_html=True,
            )

            with st.form(f"form_card_{row['MaSanPham']}"):
                col_l, col_r = st.columns(2)

                with col_l:
                    ten_moi = st.text_input(
                        "Tên sản phẩm",
                        value=row["TenSanPham"],
                        key=f"ten_{row['MaSanPham']}",
                    )
                    gia_moi = st.number_input(
                        "Giá bán",
                        min_value=0.0,
                        step=1000.0,
                        value=float(row["GiaBan"]),
                        key=f"gia_{row['MaSanPham']}",
                    )

                with col_r:
                    mo_ta_moi = st.text_area(
                        "Mô tả (có thể bỏ trống)",
                        value="",
                        key=f"mota_{row['MaSanPham']}",
                    )
                    trang_thai_moi = st.selectbox(
                        "Trạng thái",
                        ["(Giữ nguyên)", "Còn hàng", "Hết hàng", "Ngừng bán"],
                        index=(
                            ["(Giữ nguyên)", "Còn hàng", "Hết hàng", "Ngừng bán"].index(
                                row["TrangThaiSanPham"]
                            )
                            if row["TrangThaiSanPham"] in ["Còn hàng", "Hết hàng", "Ngừng bán"]
                            else 0
                        ),
                        key=f"status_{row['MaSanPham']}",
                    )

                col_b1, col_b2 = st.columns(2)
                with col_b1:
                    btn_update = st.form_submit_button("Lưu thay đổi")
                with col_b2:
                    btn_delete = st.form_submit_button("Xóa / Ngừng bán")

            # --- xử lý UPDATE ---
            if btn_update:
                try:
                    model = ProductUpdate(
                        ma_san_pham=row["MaSanPham"],
                        ten_san_pham=ten_moi,
                        mo_ta=mo_ta_moi if mo_ta_moi else None,
                        gia_ban=gia_moi,
                        trang_thai=None if trang_thai_moi == "(Giữ nguyên)" else trang_thai_moi,
                    )
                except ValidationErrorType as ve:
                    st.error(f"Lỗi nhập liệu: {ve.errors()[0]['msg']}")
                    continue

                try:
                    params_update = {
                        "@MaSanPham": model.ma_san_pham,
                        "@MaNguoiBan": ma_nguoi_ban,
                        "@TenSanPhamMoi": model.ten_san_pham,
                        "@MoTaMoi": model.mo_ta,
                        "@GiaBanMoi": model.gia_ban,
                        "@TrangThaiMoi": model.trang_thai,
                    }
                    exec_proc_non_query("sp_SuaSanPham_ChoNguoiBan", params_update)
                    st.success(f"Đã cập nhật {model.ma_san_pham}.")
                    st.rerun()
                except pyodbc.Error as e:
                    st.error(f"Lỗi khi cập nhật {row['MaSanPham']}: {e}")

            # --- xử lý DELETE ---
            if btn_delete:
                try:
                    params_delete = {
                        "@MaSanPham": row["MaSanPham"],
                        "@MaNguoiBan": ma_nguoi_ban,
                    }
                    exec_proc_non_query("sp_XoaSanPham_ChoNguoiBan", params_delete)
                    st.success(f"Đã xử lý xóa / ngừng bán {row['MaSanPham']}.")
                    st.rerun()
                except pyodbc.Error as e:
                    st.error(f"Lỗi khi xóa / ngừng bán: {e}")
