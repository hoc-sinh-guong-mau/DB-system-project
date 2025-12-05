# app.py
import streamlit as st

from components.layout import inject_css, render_top_bar
from pages.login import page_login
from pages.seller_dashboard import page_seller_dashboard
from pages.seller_products import page_seller_products
from pages.seller_revenue import page_seller_revenue
from pages.total_for_buyers import page_total_for_buyers
from pages.buyer_demo import page_buyer_home
from pages.admin_demo import page_admin_home

st.set_page_config(
    page_title="KQNN E-commerce Seller",
    layout="wide",
)


def init_session():
    defaults = {
        "user_id": None,
        "role": None,
        "ho_ten": None,
        "current_page": "login",
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


def render_sidebar():
    role = st.session_state.get("role")
    if not role:
        return

    with st.sidebar:
        st.markdown("##Chức Năng")

        if role == "Người bán":
            choice = st.radio(
                "Chọn trang",
                [
                    "Bảng điều khiển",
                    "Quản lý sản phẩm",
                    "Thống kê doanh số",
                    "Tổng tiền đã mua (theo người mua)",
                ],
            )
            mapping = {
                "Bảng điều khiển": "seller_dashboard",
                "Quản lý sản phẩm": "seller_products",
                "Thống kê doanh số": "seller_revenue",
                "Tổng tiền đã mua (theo người mua)": "tong_tien_nm",
            }
        elif role == "Người mua":
            choice = st.radio("Chọn trang", ["Trang Người mua"])
            mapping = {"Trang Người mua": "buyer_home"}
        else:
            choice = st.radio("Chọn trang", ["Trang Admin"])
            mapping = {"Trang Admin": "admin_home"}

        st.session_state["current_page"] = mapping[choice]


def main():
    init_session()
    inject_css()

    # Nếu chưa login => chỉ hiển thị màn login, không sidebar, không top bar
    if not st.session_state["user_id"]:
        page_login()
        return

    # Đã login:
    render_sidebar()
    render_top_bar()

    page = st.session_state.get("current_page")

    if st.session_state["role"] == "Người bán":
        if page == "seller_dashboard":
            page_seller_dashboard()
        elif page == "seller_products":
            page_seller_products()
        elif page == "seller_revenue":
            page_seller_revenue()
        elif page == "tong_tien_nm":
            page_total_for_buyers()
        else:
            page_seller_dashboard()

    elif st.session_state["role"] == "Người mua":
        page_buyer_home()
    else:
        page_admin_home()


if __name__ == "__main__":
    main()
