import datetime
import importlib
import time

import streamlit as st
import extra_streamlit_components as stx

from dotenv import load_dotenv

# Load environment variables before importing session_auth.
load_dotenv()

from src.auth import authenticate_user

from src.session_auth import (
    COOKIE_NAME,
    COOKIE_SECURE,
    SESSION_MAX_AGE,
    create_session_token,
    load_user_from_token,
)

from pages.student_dashboard import show_student_dashboard
from pages.instructor_dashboard import show_instructor_dashboard
from pages.admin_dashboard import show_admin_dashboard
ai_assistant_module = importlib.import_module(
    "pages.ai_assistant"
)
ai_assistant_module = importlib.reload(ai_assistant_module)
show_ai_assistant = ai_assistant_module.show_ai_assistant


# ==========================================
# 1. Page Configuration
# ==========================================

st.set_page_config(
    page_title="Dreams University",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# ==========================================
# 2. Cookie Manager
# ==========================================

if "cookie_manager" not in st.session_state:

    st.session_state.cookie_manager = stx.CookieManager(
        key="dreams_university_cookie_manager"
    )

cookie_manager = st.session_state.cookie_manager

browser_cookies = cookie_manager.get_all(
    key="refresh_dreams_university_cookies"
)

if not isinstance(browser_cookies, dict):
    browser_cookies = {}


# ==========================================
# 3. Custom CSS
# ==========================================

st.markdown("""
<style>

.stApp {
    background-color: #f4f7fc;
}

.block-container {
    max-width: 1150px;
    padding-top: 3rem;
    padding-bottom: 3rem;
}

[data-testid="stVerticalBlockBorderWrapper"] {
    background: linear-gradient(145deg, #173b72, #2867b2);
    border: none !important;
    border-radius: 18px;
    padding: 30px;
    min-height: 480px;
}

[data-testid="stVerticalBlockBorderWrapper"] h1,
[data-testid="stVerticalBlockBorderWrapper"] h2,
[data-testid="stVerticalBlockBorderWrapper"] h3,
[data-testid="stVerticalBlockBorderWrapper"] p {
    color: white !important;
}

.login-heading {
    color: #25334b;
    font-size: 30px;
    font-weight: 700;
    margin-bottom: 8px;
}

.login-description {
    color: #778197;
    font-size: 15px;
    margin-bottom: 25px;
}

[data-testid="stForm"] {
    background-color: white;
    padding: 28px;
    border: 1px solid #e3e9f2;
    border-radius: 17px;
}

[data-testid="stTextInput"] input {
    border-radius: 8px;
    min-height: 45px;
}

[data-testid="stSelectbox"] > div > div {
    border-radius: 8px;
    min-height: 45px;
}

[data-testid="stFormSubmitButton"] button {
    background-color: #2457a7;
    color: white;
    border: none;
    border-radius: 8px;
    min-height: 46px;
    font-weight: 600;
}

[data-testid="stFormSubmitButton"] button:hover {
    background-color: #194581;
    color: white;
}

[data-testid="stSidebar"] {
    background-color: #f0f4fa;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# 4. Session State
# ==========================================

if "user" not in st.session_state:
    st.session_state.user = None

if "logout_in_progress" not in st.session_state:
    st.session_state.logout_in_progress = False


# ==========================================
# 5. Restore Login Session
# ==========================================

def restore_login_session():

    if st.session_state.user is not None:
        return

    # Do not restore a session after explicit logout.
    if st.session_state.logout_in_progress:
        return

    saved_token = browser_cookies.get(COOKIE_NAME)

    if not saved_token:
        return

    user = load_user_from_token(saved_token)

    if user is not None:

        st.session_state.user = user

    else:

        cookie_manager.delete(
            COOKIE_NAME,
            key="delete_invalid_dreams_session",
        )


restore_login_session()


# ==========================================
# 6. Login Page
# ==========================================

def login_page():

    left_column, right_column = st.columns(
        [1, 1],
        gap="large",
        vertical_alignment="center",
    )

    with left_column:

        with st.container(border=True):

            st.markdown("## 🎓")

            st.title("Dreams University")

            st.markdown(
                """
                Your university experience,
                made smarter.

                Access academic information,
                track performance, and get
                assistance through one
                intelligent platform.
                """
            )

            st.write(" ")
            st.write(" ")

            st.caption("SMART UNIVERSITY ASSISTANT")
            st.caption("© 2026 Dreams University")

    with right_column:

        st.markdown(
            '<div class="login-heading">Welcome Back</div>',
            unsafe_allow_html=True,
        )

        st.markdown(
            '<div class="login-description">'
            'Sign in to continue to your account.'
            '</div>',
            unsafe_allow_html=True,
        )

        role_options = {
            "Student": "student",
            "Instructor": "instructor",
            "Administrator": "admin",
        }

        with st.form("login_form"):

            email = st.text_input(
                "University Email",
                placeholder="example@university.edu",
            )

            password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter your password",
            )

            selected_role_label = st.selectbox(
                "I am signing in as",
                options=list(role_options.keys()),
            )

            remember_me = st.checkbox(
                "Remember me on this device",
                value=True,
            )

            submitted = st.form_submit_button(
                "Sign In",
                use_container_width=True,
            )

            if submitted:

                if not email.strip() or not password:

                    st.error(
                        "Please enter your email and password."
                    )

                else:

                    selected_role = role_options[
                        selected_role_label
                    ]

                    user = authenticate_user(
                        email.strip(),
                        password,
                        selected_role,
                    )

                    if user is None:

                        st.error(
                            "Invalid email, password, "
                            "or account role."
                        )

                    else:

                        if remember_me:

                            try:

                                token = create_session_token(
                                    user["user_id"]
                                )

                                expires_at = (
                                    datetime.datetime.now()
                                    + datetime.timedelta(
                                        seconds=SESSION_MAX_AGE
                                    )
                                )

                                cookie_manager.set(
                                    cookie=COOKIE_NAME,
                                    val=token,
                                    key="save_dreams_auth_session",
                                    path="/",
                                    expires_at=expires_at,
                                    secure=COOKIE_SECURE,
                                    same_site="lax",
                                )

                                time.sleep(0.3)

                            except (RuntimeError, ValueError):

                                st.error(
                                    "Persistent login could not be "
                                    "configured. Check AUTH_SECRET_KEY "
                                    "in your .env file."
                                )

                                st.stop()

                        else:

                            if COOKIE_NAME in browser_cookies:

                                cookie_manager.delete(
                                    COOKIE_NAME,
                                    key="remove_previous_dreams_session",
                                )

                                time.sleep(0.3)

                        st.session_state.logout_in_progress = False

                        st.session_state.user = user

                        st.rerun()


# ==========================================
# 7. Application Navigation
# ==========================================

def application_page():

    user = st.session_state.user
    role = user["role"]

    navigation = {
        "student": [
            "Dashboard",
            "AI Assistant",
        ],

        "instructor": [
            "Dashboard",
            "AI Assistant",
        ],

        "admin": [
            "Overview",
            "Students",
            "Instructors",
            "Courses",
            "Documents",
            "Usage Analytics",
            "AI Assistant",
        ],
    }

    portal_titles = {
        "student": "Student Portal",
        "instructor": "Instructor Portal",
        "admin": "Administration Portal",
    }

    with st.sidebar:

        st.title("🎓 Dreams University")

        st.caption(portal_titles[role])

        st.divider()

        st.write("**Signed in as**")
        st.write(user["email"])

        st.write("**Account type**")
        st.write(role.capitalize())

        st.divider()

        selected_page = st.radio(
            "Navigation",
            navigation[role],
        )

        st.divider()

        if st.button(
            "Logout",
            use_container_width=True,
        ):

            st.session_state.logout_in_progress = True

            cookie_manager.delete(
                COOKIE_NAME,
                key="logout_dreams_auth_session",
            )

            st.session_state.user = None

            st.rerun()

    # --------------------------------------
    # Student
    # --------------------------------------

    if role == "student":

        if selected_page == "Dashboard":

            show_student_dashboard(user)

        elif selected_page == "AI Assistant":

            show_ai_assistant(user)

    # --------------------------------------
    # Instructor
    # --------------------------------------

    elif role == "instructor":

        if selected_page == "Dashboard":

            show_instructor_dashboard(user)

        elif selected_page == "AI Assistant":

            show_ai_assistant(user)

    # --------------------------------------
    # Administrator
    # --------------------------------------

    elif role == "admin":

        if selected_page == "AI Assistant":

            show_ai_assistant(user)

        else:

            show_admin_dashboard(
                user,
                selected_page,
            )


# ==========================================
# 8. Main Application
# ==========================================

def main():

    if st.session_state.user is None:

        login_page()

    else:

        application_page()


# ==========================================
# 9. Hidden Streamlit Navigation
# ==========================================

page = st.navigation(
    [
        st.Page(
            main,
            title="Dreams University",
            default=True,
        )
    ],
    position="hidden",
)

page.run()