
import streamlit as st


def inject_css():
    css = """
    <style>
    /* Toàn app */
    .stApp {
        background-color: #050910;
        color: #ffffff;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    }
    /* Top bar */
    .top-bar {
        background: linear-gradient(90deg, #2196F3, #42A5F5);
        padding: 12px 20px;
        border-radius: 12px;
        margin-bottom: 20px;
        color: #fff;
        font-weight: 500;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    .top-bar-user {
        opacity: 0.9;
        font-size: 14px;
    }
    /* Card */
    .card {
        background-color: #0b1220;
        border-radius: 12px;
        padding: 16px 18px;
        margin-bottom: 16px;
        border: 1px solid #1e293b;
        box-shadow: 0 8px 20px rgba(15,23,42,0.6);
    }
    .card-title {
        font-weight: 600;
        font-size: 16px;
        margin-bottom: 8px;
        color: #e3f2fd;
    }
    .subheader-muted {
        font-size: 13px;
        color: #9ca3af;
    }
    /* Sidebar */
    section[data-testid="stSidebar"] {
        background-color: #020617;
        border-right: 1px solid #1e293b;
    }
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)


def render_top_bar():
    user = st.session_state.get("ho_ten") or "Guest"
    role = st.session_state.get("role") or "Chưa đăng nhập"
    with st.container():
        st.markdown(
            f"""
            <div class="top-bar">
                <div> Xin chào, <b>{user}</b> &nbsp; <span class="top-bar-user">({role})</span></div>
                <div class="top-bar-user">KQNN E-commerce Seller</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    col1, col2 = st.columns([1, 4])
    with col1:
        if st.button(" Trang chủ", key="btn_home", type="secondary"):
            if role == "Người bán":
                st.session_state["current_page"] = "seller_dashboard"
            elif role == "Người mua":
                st.session_state["current_page"] = "buyer_home"
            else:
                st.session_state["current_page"] = "admin_home"
            st.rerun()
    with col2:
        if st.button(" Đăng xuất", key="btn_logout", type="secondary"):
            st.session_state["user_id"] = None
            st.session_state["role"] = None
            st.session_state["ho_ten"] = None
            st.session_state["current_page"] = "login"
            st.rerun()
    st.markdown("---")
