import streamlit as st
from db import exec_proc_select, exec_proc_non_query, run_query
import pandas as pd


def _load_products(ma_nguoi_ban, tu_khoa, ma_danh_muc, trang_thai, sap_xep):
    """
    Gọi proc sp_TimKiemSanPham_ChoNguoiBan với đủ filter:
    - @MaNguoiBan
    - @TuKhoaTen
    - @MaDanhMuc
    - @TrangThaiFilter
    - @SapXepTheo
    """
    params = {
        "@MaNguoiBan": ma_nguoi_ban,
        "@TuKhoaTen": tu_khoa if tu_khoa else None,
        "@MaDanhMuc": ma_danh_muc,  # đã truyền đúng mã danh mục (hoặc None)
        "@TrangThaiFilter": None if trang_thai == "(Tất cả)" else trang_thai,
        "@SapXepTheo": sap_xep,
    }
    return exec_proc_select("sp_TimKiemSanPham_ChoNguoiBan", params)


def get_all_categories():
    sql = "SELECT MaDanhMuc, TenDanhMuc FROM DanhMuc ORDER BY TenDanhMuc"
    return run_query(sql)


def page_seller_products():
    st.title("Quản lý sản phẩm")

    ma_nguoi_ban = st.session_state.get("user_id")
    if not ma_nguoi_ban:
        st.error("Phiên đăng nhập không hợp lệ. Vui lòng đăng nhập lại.")
        return

    # ====== STATE CHO UI ======
    if "show_add_form" not in st.session_state:
        st.session_state["show_add_form"] = False
    if "editing_product_id" not in st.session_state:
        st.session_state["editing_product_id"] = None

    # ====== THANH TIÊU ĐỀ + NÚT THÊM ======
    head_col1, head_col2 = st.columns([4, 1])
    with head_col1:
        st.markdown("#### Danh sách & thao tác sản phẩm")
    with head_col2:
        if st.button("Thêm sản phẩm", key="btn_toggle_add", type="primary"):
            st.session_state["show_add_form"] = not st.session_state["show_add_form"]

    # ====== FORM THÊM (ẨN / HIỆN THEO NÚT) ======
    if st.session_state["show_add_form"]:
        st.markdown("##### Thêm sản phẩm mới")
        with st.form("form_add_product"):
            ma_sp = st.text_input("Mã sản phẩm (CHAR(10))")
            ten_sp = st.text_input("Tên sản phẩm")
            mo_ta = st.text_area("Mô tả (tuỳ chọn)")
            gia = st.number_input("Giá bán", min_value=0.0, step=1000.0)

            submitted_add = st.form_submit_button("Lưu sản phẩm")
        if submitted_add:
            if not ma_sp or not ten_sp:
                st.error("Mã sản phẩm và Tên sản phẩm không được để trống.")
            else:
                try:
                    params = {
                        "@MaSanPham": ma_sp,
                        "@MaNguoiBan": ma_nguoi_ban,
                        "@TenSanPham": ten_sp,
                        "@MoTa": mo_ta if mo_ta else None,
                        "@GiaBan": gia,
                    }
                    exec_proc_non_query("sp_ThemSanPham_ChoNguoiBan", params)
                    st.success("Thêm sản phẩm thành công.")
                    st.session_state["show_add_form"] = False
                    st.rerun()
                except Exception as e:
                    st.error(f"Lỗi khi thêm sản phẩm: {e}")

        st.markdown("---")

    # ====== LOAD DANH MỤC ĐỂ FILTER ======
    try:
        df_dm = get_all_categories()
    except Exception as e:
        st.error(f"Lỗi khi tải danh mục: {e}")
        df_dm = pd.DataFrame(columns=["MaDanhMuc", "TenDanhMuc"])

    if df_dm is None or df_dm.empty:
        danh_muc_options = ["(Tất cả)"]
    else:
        danh_muc_options = ["(Tất cả)"] + [
            f"{row.MaDanhMuc} - {row.TenDanhMuc}" for _, row in df_dm.iterrows()
        ]

    # ====== FILTER / SEARCH (TỰ ĐỘNG LOAD) ======
    col_f1, col_f2, col_f3, col_f4 = st.columns([2, 2, 2, 1])
    with col_f1:
        tu_khoa = st.text_input("Tìm theo tên sản phẩm", placeholder="Nhập từ khoá...")
    with col_f2:
        danh_muc_chon = st.selectbox(
            "Danh mục",
            danh_muc_options,
            index=0,
        )
    with col_f3:
        trang_thai = st.selectbox(
            "Trạng thái",
            ["(Tất cả)", "Còn hàng", "Hết hàng", "Ngừng bán"],
            index=0,
        )
    with col_f4:
        sap_xep = st.selectbox(
            "Sắp xếp",
            ["Ten", "GiaTang", "GiaGiam"],
            index=0,
            help="Tên / Giá tăng dần / Giá giảm dần",
        )

    # Lấy mã danh mục từ lựa chọn
    ma_danh_muc = None
    if danh_muc_chon != "(Tất cả)":
        ma_danh_muc = danh_muc_chon.split(" - ")[0].strip()

    # luôn load theo filter hiện tại
    try:
        df = _load_products(ma_nguoi_ban, tu_khoa, ma_danh_muc, trang_thai, sap_xep)
    except Exception as e:
        st.error(f"Lỗi khi tải danh sách sản phẩm: {e}")
        return

    if df is None or df.empty:
        st.info("Không tìm thấy sản phẩm nào với bộ lọc hiện tại.")
        return

    st.markdown("##### Kết quả")

    # ====== GRID PRODUCT CARDS + NÚT SỬA / XÓA TRỰC TIẾP ======
    num_cols = 3
    for i in range(0, len(df), num_cols):
        row_chunk = df.iloc[i:i + num_cols]
        cols = st.columns(len(row_chunk))

        for col, (_, sp) in zip(cols, row_chunk.iterrows()):
            ma_sp = sp["MaSanPham"]
            with col:
                # CARD VIEW
                st.markdown(
                    f"""
                    <div class="product-card">
                        <div class="product-header">
                            <span class="product-id">{ma_sp}</span>
                            <span class="product-status badge status-{sp['TrangThaiSanPham']}">
                                {sp['TrangThaiSanPham']}
                            </span>
                        </div>
                        <div class="product-title">{sp['TenSanPham']}</div>
                        <div class="product-meta">
                            <span class="price">{sp['GiaBan']:,} đ</span><br/>
                            <span class="category">{sp.get('TenDanhMuc', '')}</span>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                # HÀNG NÚT SỬA / XOÁ TRONG CARD
                bcol1, bcol2 = st.columns(2)
                with bcol1:
                    if st.button("Sửa", key=f"btn_edit_{ma_sp}", width="stretch"):
                        st.session_state["editing_product_id"] = ma_sp
                with bcol2:
                    if st.button("Xoá / Ngừng bán", key=f"btn_del_{ma_sp}", width="stretch"):
                        try:
                            params = {
                                "@MaSanPham": ma_sp,
                                "@MaNguoiBan": ma_nguoi_ban,
                            }
                            exec_proc_non_query("sp_XoaSanPham_ChoNguoiBan", params)
                            st.success(f"Đã xử lý xoá / ngừng bán sản phẩm {ma_sp}.")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Lỗi khi xoá / ngừng bán: {e}")

                # FORM SỬA ẨN/HIỆN THEO editing_product_id
                if st.session_state.get("editing_product_id") == ma_sp:
                    st.markdown(
                        f"<div class='edit-form-title'>Cập nhật sản phẩm {ma_sp}</div>",
                        unsafe_allow_html=True,
                    )
                    with st.form(f"form_edit_{ma_sp}"):
                        ten_moi = st.text_input(
                            "Tên sản phẩm",
                            value=sp["TenSanPham"],
                        )
                        mo_ta_moi = st.text_area(
                            "Mô tả",
                            value="",
                            placeholder="Nhập mô tả mới (tuỳ chọn)",
                        )
                        gia_moi = st.number_input(
                            "Giá bán",
                            min_value=0.0,
                            step=1000.0,
                            value=float(sp["GiaBan"]),
                        )
                        trang_thai_moi = st.selectbox(
                            "Trạng thái",
                            ["(Giữ nguyên)", "Còn hàng", "Hết hàng", "Ngừng bán"],
                            index=0,
                        )
                        submit_edit = st.form_submit_button("Lưu thay đổi")

                    if submit_edit:
                        if not ten_moi:
                            st.error("Tên sản phẩm không được để trống.")
                        else:
                            try:
                                tt_val = None if trang_thai_moi == "(Giữ nguyên)" else trang_thai_moi
                                params = {
                                    "@MaSanPham": ma_sp,
                                    "@MaNguoiBan": ma_nguoi_ban,
                                    "@TenSanPhamMoi": ten_moi,
                                    "@MoTaMoi": mo_ta_moi if mo_ta_moi else None,
                                    "@GiaBanMoi": gia_moi,
                                    "@TrangThaiMoi": tt_val,
                                }
                                exec_proc_non_query("sp_SuaSanPham_ChoNguoiBan", params)
                                st.success(f"Cập nhật sản phẩm {ma_sp} thành công.")
                                st.session_state["editing_product_id"] = None
                                st.rerun()
                            except Exception as e:
                                st.error(f"Lỗi khi cập nhật: {e}")
