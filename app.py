"""Personal Reality Dashboard - Streamlit application."""

import streamlit as st
from datetime import date, datetime
from typing import Optional
from database import DatabaseManager
from auth import UserManager
from models import User, Entry
from analyzer import Analyzer
from visualization import mood_vs_sleep_scatter, productivity_over_time, energy_trend


class EntryManager:
    """Manages daily entries: create, fetch, validate. One entry per day per user."""

    def __init__(self, db: DatabaseManager):
        self.db = db

    def validate(
        self,
        mood: float,
        sleep_hours: float,
        screen_time: float,
        study_hours: float,
    ) -> tuple[bool, str]:
        """Validate entry fields. Returns (valid, error_message)."""
        if mood is None or not (1 <= mood <= 10):
            return False, "Mood must be between 1 and 10."
        if sleep_hours is None or sleep_hours < 0 or sleep_hours > 24:
            return False, "Sleep hours must be between 0 and 24."
        if screen_time is None or screen_time < 0:
            return False, "Screen time cannot be negative."
        if study_hours is None or study_hours < 0:
            return False, "Study hours cannot be negative."
        return True, ""

    def add_entry(
        self,
        user_id: int,
        entry_date: str,
        mood: float,
        sleep_hours: float,
        screen_time: float,
        study_hours: float,
        journal_text: str = "",
    ) -> tuple[bool, str]:
        """Add or replace entry for user and date. One entry per day."""
        valid, msg = self.validate(mood, sleep_hours, screen_time, study_hours)
        if not valid:
            return False, msg
        try:
            self.db.execute(
                """
                INSERT INTO entries (user_id, date, mood, sleep_hours, screen_time, study_hours, journal_text)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(user_id, date) DO UPDATE SET
                    mood=excluded.mood,
                    sleep_hours=excluded.sleep_hours,
                    screen_time=excluded.screen_time,
                    study_hours=excluded.study_hours,
                    journal_text=excluded.journal_text
                """,
                (user_id, entry_date, mood, sleep_hours, screen_time, study_hours, journal_text),
            )
            return True, "Entry saved."
        except Exception as e:
            return False, str(e)

    def get_entries(self, user_id: int) -> list:
        """Return list of entry dicts for user, ordered by date."""
        rows = self.db.execute(
            "SELECT id, user_id, date, mood, sleep_hours, screen_time, study_hours, journal_text "
            "FROM entries WHERE user_id = ? ORDER BY date",
            (user_id,),
        )
        result = []
        for row in rows:
            result.append({
                "id": row["id"],
                "user_id": row["user_id"],
                "date": row["date"],
                "mood": row["mood"],
                "sleep_hours": row["sleep_hours"],
                "screen_time": row["screen_time"],
                "study_hours": row["study_hours"],
                "journal_text": row["journal_text"],
            })
        return result

    def get_entry_by_date(self, user_id: int, entry_date: str) -> Optional[dict]:
        """Get single entry for user and date."""
        row = self.db.execute(
            "SELECT id, user_id, date, mood, sleep_hours, screen_time, study_hours, journal_text "
            "FROM entries WHERE user_id = ? AND date = ?",
            (user_id, entry_date),
            fetch_one=True,
        )
        if row is None:
            return None
        return {
            "id": row["id"],
            "user_id": row["user_id"],
            "date": row["date"],
            "mood": row["mood"],
            "sleep_hours": row["sleep_hours"],
            "screen_time": row["screen_time"],
            "study_hours": row["study_hours"],
            "journal_text": row["journal_text"],
        }


def inject_custom_css(is_login: bool = False):
    login_styles = ""
    if is_login:
        login_styles = """
        /* Login Page - Premium Glassmorphism Design */
        .stApp {
            background: linear-gradient(135deg, #0c0c0c 0%, #1a1a2e 25%, #16213e 50%, #0f3460 75%, #1a1a2e 100%) !important;
            background-attachment: fixed;
        }

        /* Enhanced Glassmorphism Card */
        body:has(.login-marker) [data-testid="stAppViewContainer"] section [class*="block-container"] {
            max-width: 480px;
            margin: 3rem auto !important;
            padding: 3rem !important;
            background: rgba(255, 255, 255, 0.08) !important;
            backdrop-filter: blur(20px) !important;
            -webkit-backdrop-filter: blur(20px) !important;
            border-radius: 24px !important;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.4), 0 0 0 1px rgba(255, 255, 255, 0.1) !important;
            border: 1px solid rgba(255, 255, 255, 0.15) !important;
            position: relative;
        }

        body:has(.login-marker) [data-testid="stAppViewContainer"] section [class*="block-container"]::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 4px;
            background: linear-gradient(90deg, #00d4ff, #007bff, #00d4ff);
            border-radius: 24px 24px 0 0;
        }

        /* Login Form Elements */
        body:has(.login-marker) .stTextInput input,
        body:has(.login-marker) .stTextInput input:focus {
            background: rgba(255, 255, 255, 0.12) !important;
            border-radius: 12px !important;
            border: 2px solid rgba(255, 255, 255, 0.2) !important;
            color: #ffffff !important;
            font-size: 16px !important;
            padding: 12px 16px !important;
            transition: all 0.3s ease !important;
        }

        body:has(.login-marker) .stTextInput input:focus {
            border-color: #00d4ff !important;
            box-shadow: 0 0 20px rgba(0, 212, 255, 0.3) !important;
            background: rgba(255, 255, 255, 0.15) !important;
        }

        body:has(.login-marker) .stTextInput label {
            color: #e0e6ff !important;
            font-weight: 600 !important;
            font-size: 14px !important;
            margin-bottom: 8px !important;
        }

        /* Login Buttons */
        body:has(.login-marker) [data-testid="stVerticalBlock"] .stButton:nth-of-type(1) > button {
            background: linear-gradient(135deg, #00d4ff 0%, #007bff 100%) !important;
            color: white !important;
            border: none !important;
            font-weight: 700 !important;
            font-size: 16px !important;
            padding: 14px 24px !important;
            border-radius: 12px !important;
            box-shadow: 0 8px 25px rgba(0, 212, 255, 0.4) !important;
            transition: all 0.3s ease !important;
        }

        body:has(.login-marker) [data-testid="stVerticalBlock"] .stButton:nth-of-type(1) > button:hover {
            transform: translateY(-2px) !important;
            box-shadow: 0 12px 35px rgba(0, 212, 255, 0.6) !important;
        }

        body:has(.login-marker) [data-testid="stVerticalBlock"] .stButton:nth-of-type(2) > button {
            background: transparent !important;
            color: #00d4ff !important;
            border: 2px solid #00d4ff !important;
            font-weight: 600 !important;
            border-radius: 12px !important;
            padding: 12px 24px !important;
            transition: all 0.3s ease !important;
        }

        body:has(.login-marker) [data-testid="stVerticalBlock"] .stButton:nth-of-type(2) > button:hover {
            background: rgba(0, 212, 255, 0.1) !important;
            border-color: #4dd0ff !important;
        }

        .login-marker { position: absolute; left: -9999px; }
        """

    st.markdown(
        f"""
        <style>
        {login_styles}

        /* ===== GLOBAL DESIGN SYSTEM ===== */

        /* Root Variables */
        :root {{
            --primary-gradient: linear-gradient(135deg, #00d4ff 0%, #007bff 100%);
            --secondary-gradient: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            --accent-color: #00d4ff;
            --text-primary: #ffffff;
            --text-secondary: #e0e6ff;
            --text-muted: #b8c5d6;
            --bg-primary: #0f1419;
            --bg-secondary: #1a1f26;
            --bg-tertiary: #242b35;
            --border-color: rgba(255, 255, 255, 0.1);
            --border-hover: rgba(255, 255, 255, 0.2);
            --shadow-light: 0 4px 12px rgba(0, 0, 0, 0.15);
            --shadow-medium: 0 8px 25px rgba(0, 0, 0, 0.25);
            --shadow-strong: 0 20px 60px rgba(0, 0, 0, 0.4);
            --radius-sm: 8px;
            --radius-md: 12px;
            --radius-lg: 16px;
            --radius-xl: 24px;
        }}

        /* ===== MAIN APP BACKGROUND ===== */
        .stApp {{
            background: linear-gradient(135deg, #0c0c0c 0%, #1a1a2e 25%, #16213e 50%, #0f3460 75%, #1a1a2e 100%) !important;
            background-attachment: fixed !important;
            color: var(--text-primary) !important;
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif !important;
        }}

        /* ===== SIDEBAR STYLING ===== */
        [data-testid="stSidebar"] {{
            background: linear-gradient(180deg, #16213e 0%, #0f3460 50%, #1a1a2e 100%) !important;
            border-right: 1px solid var(--border-color) !important;
            backdrop-filter: blur(10px) !important;
            box-shadow: var(--shadow-medium) !important;
        }}

        [data-testid="stSidebar"] .stMarkdown {{
            color: var(--text-primary) !important;
        }}

        /* ===== TYPOGRAPHY SYSTEM ===== */
        h1 {{
            font-size: 2.5rem !important;
            font-weight: 700 !important;
            letter-spacing: -0.025em !important;
            color: var(--text-primary) !important;
            margin-bottom: 1rem !important;
            background: var(--primary-gradient) !important;
            -webkit-background-clip: text !important;
            -webkit-text-fill-color: transparent !important;
            background-clip: text !important;
        }}

        h2 {{
            font-size: 1.875rem !important;
            font-weight: 600 !important;
            letter-spacing: -0.02em !important;
            color: var(--text-primary) !important;
            margin-bottom: 1rem !important;
        }}

        h3 {{
            font-size: 1.5rem !important;
            font-weight: 600 !important;
            letter-spacing: -0.015em !important;
            color: var(--text-primary) !important;
            margin-bottom: 0.75rem !important;
        }}

        .stMarkdown p {{
            color: var(--text-secondary) !important;
            font-size: 1rem !important;
            line-height: 1.6 !important;
            margin-bottom: 1rem !important;
        }}

        /* ===== METRIC CARDS - PREMIUM DESIGN ===== */
        [data-testid="metric-container"] {{
            background: linear-gradient(135deg, rgba(22, 33, 62, 0.8) 0%, rgba(15, 52, 96, 0.8) 100%) !important;
            backdrop-filter: blur(10px) !important;
            border: 1px solid var(--border-color) !important;
            border-radius: var(--radius-lg) !important;
            padding: 1.5rem !important;
            box-shadow: var(--shadow-medium) !important;
            transition: all 0.3s ease !important;
            position: relative !important;
            overflow: hidden !important;
        }}

        [data-testid="metric-container"]:hover {{
            transform: translateY(-2px) !important;
            box-shadow: var(--shadow-strong) !important;
            border-color: var(--border-hover) !important;
        }}

        [data-testid="metric-container"]::before {{
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 3px;
            background: var(--primary-gradient) !important;
        }}

        [data-testid="stMetricValue"] {{
            color: var(--accent-color) !important;
            font-weight: 800 !important;
            font-size: 2rem !important;
            margin-bottom: 0.25rem !important;
            text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3) !important;
        }}

        [data-testid="stMetricLabel"] {{
            color: var(--text-secondary) !important;
            font-size: 0.875rem !important;
            font-weight: 500 !important;
            text-transform: uppercase !important;
            letter-spacing: 0.05em !important;
        }}

        /* ===== FORM ELEMENTS - ENHANCED ===== */
        .stTextInput input,
        .stNumberInput input,
        .stTextArea textarea {{
            background: rgba(255, 255, 255, 0.08) !important;
            border: 2px solid var(--border-color) !important;
            border-radius: var(--radius-md) !important;
            color: var(--text-primary) !important;
            font-size: 16px !important;
            padding: 12px 16px !important;
            transition: all 0.3s ease !important;
            backdrop-filter: blur(5px) !important;
        }}

        .stTextInput input:focus,
        .stNumberInput input:focus,
        .stTextArea textarea:focus {{
            border-color: var(--accent-color) !important;
            box-shadow: 0 0 20px rgba(0, 212, 255, 0.2) !important;
            background: rgba(255, 255, 255, 0.12) !important;
        }}

        .stTextInput label,
        .stNumberInput label,
        .stTextArea label {{
            color: var(--text-secondary) !important;
            font-weight: 600 !important;
            font-size: 14px !important;
            margin-bottom: 8px !important;
        }}

        .stTextArea textarea {{
            min-height: 120px !important;
            resize: vertical !important;
        }}

        /* ===== BUTTONS - PREMIUM DESIGN ===== */
        .stButton > button {{
            border-radius: var(--radius-md) !important;
            font-weight: 600 !important;
            font-size: 14px !important;
            padding: 12px 20px !important;
            transition: all 0.3s ease !important;
            border: 2px solid transparent !important;
            position: relative !important;
            overflow: hidden !important;
        }}

        .stButton > button::before {{
            content: '';
            position: absolute;
            top: 0;
            left: -100%;
            width: 100%;
            height: 100%;
            background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.1), transparent);
            transition: left 0.5s ease;
        }}

        .stButton > button:hover::before {{
            left: 100%;
        }}

        .stButton > button[kind="primary"] {{
            background: var(--primary-gradient) !important;
            color: white !important;
            border: none !important;
            box-shadow: 0 4px 15px rgba(0, 212, 255, 0.3) !important;
        }}

        .stButton > button[kind="primary"]:hover {{
            transform: translateY(-2px) !important;
            box-shadow: 0 8px 25px rgba(0, 212, 255, 0.5) !important;
        }}

        .stButton > button {{
            background: rgba(255, 255, 255, 0.08) !important;
            color: var(--text-secondary) !important;
            border: 2px solid var(--border-color) !important;
        }}

        .stButton > button:hover {{
            background: rgba(255, 255, 255, 0.12) !important;
            border-color: var(--border-hover) !important;
            transform: translateY(-1px) !important;
        }}

        /* ===== ALERTS AND NOTIFICATIONS ===== */
        [data-testid="stAlert"] {{
            border-radius: var(--radius-lg) !important;
            border: 1px solid var(--border-color) !important;
            background: rgba(255, 255, 255, 0.05) !important;
            color: var(--text-primary) !important;
            backdrop-filter: blur(10px) !important;
            box-shadow: var(--shadow-light) !important;
        }}

        /* ===== PROGRESS BARS ===== */
        [data-testid="stProgress"] > div > div {{
            background: var(--primary-gradient) !important;
            border-radius: 4px !important;
            box-shadow: 0 2px 8px rgba(0, 212, 255, 0.3) !important;
        }}

        /* ===== SPECIAL SECTIONS ===== */
        [data-testid="column"]:has(#qe-section) {{
            background: linear-gradient(135deg, rgba(22, 33, 62, 0.6) 0%, rgba(15, 52, 96, 0.6) 100%) !important;
            backdrop-filter: blur(15px) !important;
            border: 1px solid var(--border-color) !important;
            border-radius: var(--radius-xl) !important;
            padding: 2rem !important;
            box-shadow: var(--shadow-strong) !important;
        }}

        /* ===== DATA VISUALIZATION ===== */
        .stDataFrame {{
            background: rgba(255, 255, 255, 0.03) !important;
            border-radius: var(--radius-lg) !important;
            border: 1px solid var(--border-color) !important;
            backdrop-filter: blur(10px) !important;
        }}

        .stDataFrame thead th {{
            background: rgba(0, 212, 255, 0.1) !important;
            color: var(--accent-color) !important;
            font-weight: 600 !important;
            border-bottom: 1px solid var(--border-color) !important;
        }}

        .stDataFrame tbody td {{
            color: var(--text-secondary) !important;
            border-bottom: 1px solid rgba(255, 255, 255, 0.05) !important;
        }}

        /* ===== SELECT BOXES ===== */
        .stSelectbox div[data-baseweb="select"] {{
            background: rgba(255, 255, 255, 0.08) !important;
            border: 2px solid var(--border-color) !important;
            border-radius: var(--radius-md) !important;
            backdrop-filter: blur(5px) !important;
        }}

        .stSelectbox div[data-baseweb="select"] * {{
            color: var(--text-primary) !important;
        }}

        /* ===== TABS - ENHANCED ===== */
        .stTabs [data-baseweb="tab-list"] {{
            background: rgba(255, 255, 255, 0.05) !important;
            border-radius: var(--radius-lg) !important;
            padding: 4px !important;
            backdrop-filter: blur(10px) !important;
        }}

        .stTabs [data-baseweb="tab"] {{
            background: transparent !important;
            color: var(--text-secondary) !important;
            border-radius: var(--radius-md) !important;
            transition: all 0.3s ease !important;
        }}

        .stTabs [data-baseweb="tab"][aria-selected="true"] {{
            background: var(--primary-gradient) !important;
            color: white !important;
            box-shadow: 0 4px 12px rgba(0, 212, 255, 0.3) !important;
        }}

        /* ===== DIVIDERS ===== */
        hr {{
            border: none !important;
            height: 2px !important;
            background: linear-gradient(90deg, transparent, var(--border-color), transparent) !important;
            margin: 2rem 0 !important;
        }}

        /* ===== RESPONSIVE DESIGN ===== */
        @media (max-width: 768px) {{
            h1 {{ font-size: 2rem !important; }}
            h2 {{ font-size: 1.5rem !important; }}
            [data-testid="metric-container"] {{ padding: 1rem !important; }}
            [data-testid="stMetricValue"] {{ font-size: 1.5rem !important; }}
        }}

        /* ===== ANIMATIONS ===== */
        @keyframes fadeInUp {{
            from {{
                opacity: 0;
                transform: translateY(20px);
            }}
            to {{
                opacity: 1;
                transform: translateY(0);
            }}
        }}

        .stMarkdown, .stDataFrame, [data-testid="metric-container"] {{
            animation: fadeInUp 0.6s ease-out;
        }}

        /* ===== ACCESSIBILITY ===== */
        .stButton > button:focus,
        .stTextInput input:focus,
        .stNumberInput input:focus {{
            outline: 2px solid var(--accent-color) !important;
            outline-offset: 2px !important;
        }}

        /* ===== LOADING STATES ===== */
        .stSpinner > div > div {{
            border-color: var(--accent-color) !important;
        }}

        </style>
        """,
        unsafe_allow_html=True,
    )


def init_session():
    if "user" not in st.session_state:
        st.session_state.user = None
    if "db" not in st.session_state:
        st.session_state.db = DatabaseManager()
    if "user_manager" not in st.session_state:
        st.session_state.user_manager = UserManager(st.session_state.db)
    if "entry_manager" not in st.session_state:
        st.session_state.entry_manager = EntryManager(st.session_state.db)


def login_page():
    st.markdown('<div class="login-marker"></div>', unsafe_allow_html=True)

    # Enhanced login header with better spacing and design
    st.markdown(
        '<div style="text-align:center; margin-bottom:2rem;">'
        '<div style="width:72px;height:72px;margin:0 auto 16px;border-radius:20px;'
        'background:linear-gradient(135deg,#00d4ff,#007bff);display:flex;align-items:center;justify-content:center;'
        'font-size:36px;box-shadow:0 8px 24px rgba(0,212,255,0.4);animation:fadeInUp 0.8s ease-out;">🧠</div>'
        '<h1 style="margin:0 0 8px;font-size:2.2rem;color:#ffffff;font-weight:700;">Personal Reality Dashboard</h1>'
        '<p style="margin:0 0 32px;font-size:1.1rem;color:#e0e6ff;font-weight:400;">Transform your daily habits into insights</p>'
        '</div>',
        unsafe_allow_html=True,
    )

    # Login form with better spacing and validation
    col1, col2, col3 = st.columns([1, 3, 1])
    with col2:
        username = st.text_input(
            "Username",
            placeholder="Enter your username",
            key="login_username",
            help="Choose a unique username for your account"
        )
        password = st.text_input(
            "Password",
            type="password",
            placeholder="Enter your password",
            key="login_pass",
            help="Use a strong password with at least 8 characters"
        )

        # Enhanced button layout
        st.markdown("<div style='margin:2rem 0 1rem 0;'></div>", unsafe_allow_html=True)

        if st.button("🚀 Login", use_container_width=True, type="primary"):
            if not username or not password:
                st.error("⚠️ Please enter both username and password.")
            else:
                user = st.session_state.user_manager.login(username, password)
                if user:
                    st.session_state.user = user
                    st.success("🎉 Welcome back! Redirecting to dashboard...")
                    st.rerun()
                else:
                    st.error("❌ Invalid username or password. Please try again.")

        st.markdown("<div style='text-align:center;margin:1rem 0;'><span style='color:#b8c5d6;'>or</span></div>", unsafe_allow_html=True)

        if st.button("📝 Create Account", use_container_width=True):
            st.session_state.show_register = True
            st.rerun()
    return


def login_page():
    st.markdown('<div class="login-marker"></div>', unsafe_allow_html=True)

    # Enhanced login header
    st.markdown(
        '<div style="text-align:center; margin-bottom:2rem;">'
        '<div style="width:72px;height:72px;margin:0 auto 16px;border-radius:20px;'
        'background:linear-gradient(135deg,#00d4ff,#007bff);display:flex;align-items:center;justify-content:center;'
        'font-size:36px;box-shadow:0 8px 24px rgba(0,212,255,0.4);animation:fadeInUp 0.8s ease-out;">🧠</div>'
        '<h1 style="margin:0 0 8px;font-size:2.2rem;color:#ffffff;font-weight:700;">Personal Reality Dashboard</h1>'
        '<p style="margin:0 0 32px;font-size:1.1rem;color:#e0e6ff;font-weight:400;">Transform your daily habits into insights</p>'
        '</div>',
        unsafe_allow_html=True,
    )

    if st.session_state.get("show_register", False):
        # Registration form
        st.markdown("<h3 style='text-align:center;color:#ffffff;margin-bottom:1.5rem;font-weight:600;'>Create Your Account</h3>", unsafe_allow_html=True)

        reg_col1, reg_col2, reg_col3 = st.columns([1, 3, 1])
        with reg_col2:
            reg_username = st.text_input(
                "Choose Username",
                placeholder="Pick a unique username",
                key="reg_username",
                help="This will be your login name"
            )
            reg_password = st.text_input(
                "Choose Password",
                type="password",
                placeholder="Create a strong password",
                key="reg_pass",
                help="Minimum 6 characters recommended"
            )

            col1, col2 = st.columns(2)
            with col1:
                if st.button("✅ Create Account", use_container_width=True, type="primary"):
                    if not reg_username or not reg_password:
                        st.error("⚠️ Please fill in both fields.")
                    elif len(reg_password) < 6:
                        st.error("⚠️ Password must be at least 6 characters.")
                    else:
                        success, msg = st.session_state.user_manager.register(reg_username, reg_password)
                        if success:
                            st.success("🎉 Account created successfully! You can now login.")
                            st.session_state.show_register = False
                            st.rerun()
                        else:
                            st.error(f"❌ {msg}")

            with col2:
                if st.button("⬅️ Back to Login", use_container_width=True):
                    st.session_state.show_register = False
                    st.rerun()
        return

    # Login form
    col1, col2, col3 = st.columns([1, 3, 1])
    with col2:
        username = st.text_input(
            "Username",
            placeholder="Enter your username",
            key="login_username",
            help="Choose a unique username for your account"
        )
        password = st.text_input(
            "Password",
            type="password",
            placeholder="Enter your password",
            key="login_pass",
            help="Use a strong password with at least 8 characters"
        )

        # Enhanced button layout
        st.markdown("<div style='margin:2rem 0 1rem 0;'></div>", unsafe_allow_html=True)

        if st.button("🚀 Login", use_container_width=True, type="primary"):
            if not username or not password:
                st.error("⚠️ Please enter both username and password.")
            else:
                user = st.session_state.user_manager.login(username, password)
                if user:
                    st.session_state.user = user
                    st.success("🎉 Welcome back! Redirecting to dashboard...")
                    st.rerun()
                else:
                    st.error("❌ Invalid username or password. Please try again.")

        st.markdown("<div style='text-align:center;margin:1rem 0;'><span style='color:#b8c5d6;'>or</span></div>", unsafe_allow_html=True)

        if st.button("📝 Create Account", use_container_width=True):
            st.session_state.show_register = True
            st.rerun()


def daily_entry_page():
    # Enhanced Header
    st.markdown("<h1 style='font-size:2.2rem;margin-bottom:8px;color:#ffffff;font-weight:700;'>📝 Daily Entry</h1>", unsafe_allow_html=True)
    st.markdown("<p style='margin:0 0 32px 0;color:#e0e6ff;font-size:1rem;font-weight:400;'>Record today's mood, sleep, screen time, and study hours. You can have one entry per day; saving again updates it.</p>", unsafe_allow_html=True)

    user = st.session_state.user
    em = st.session_state.entry_manager
    today = date.today().isoformat()
    existing = em.get_entry_by_date(user.id, today)

    # Form Container
    st.markdown(
        """
        <div style="background:linear-gradient(135deg, rgba(22, 33, 62, 0.8) 0%, rgba(15, 52, 96, 0.8) 100%);backdrop-filter:blur(10px);border:1px solid rgba(255,255,255,0.1);border-radius:16px;padding:2rem;box-shadow:0 8px 25px rgba(0,0,0,0.3);">
        """,
        unsafe_allow_html=True,
    )

    # Input Fields with Enhanced Styling
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("<label style='color:#ffffff;font-weight:600;margin-bottom:8px;display:block;'>😊 Mood (1-10)</label>", unsafe_allow_html=True)
        mood = st.slider(
            "",
            1,
            10,
            int(existing["mood"]) if existing else 5,
            label_visibility="collapsed"
        )

        st.markdown("<label style='color:#ffffff;font-weight:600;margin:24px 0 8px 0;display:block;'>🌙 Sleep Hours</label>", unsafe_allow_html=True)
        sleep_hours = st.number_input(
            "",
            0.0,
            24.0,
            existing["sleep_hours"] if existing else 7.0,
            step=0.5,
            label_visibility="collapsed"
        )

    with col2:
        st.markdown("<label style='color:#ffffff;font-weight:600;margin-bottom:8px;display:block;'>📱 Screen Time (hours)</label>", unsafe_allow_html=True)
        screen_time = st.number_input(
            "",
            0.0,
            24.0,
            existing["screen_time"] if existing else 4.0,
            step=0.5,
            label_visibility="collapsed"
        )

        st.markdown("<label style='color:#ffffff;font-weight:600;margin:24px 0 8px 0;display:block;'>📚 Study Hours</label>", unsafe_allow_html=True)
        study_hours = st.number_input(
            "",
            0.0,
            24.0,
            existing["study_hours"] if existing else 2.0,
            step=0.5,
            label_visibility="collapsed"
        )

    st.markdown("<label style='color:#ffffff;font-weight:600;margin:24px 0 8px 0;display:block;'>📖 Journal Entry (Optional)</label>", unsafe_allow_html=True)
    journal_text = st.text_area(
        "",
        value=existing["journal_text"] if existing else "",
        height=150,
        placeholder="Write about your day, thoughts, feelings, or anything you'd like to record...",
        help="This is your personal journal space. Write freely about your experiences.",
        label_visibility="collapsed"
    )

    st.markdown("<label style='color:#ffffff;font-weight:600;margin:24px 0 8px 0;display:block;'>📅 Date</label>", unsafe_allow_html=True)
    entry_date = st.date_input(
        "",
        value=date.today(),
        max_value=date.today(),
        label_visibility="collapsed"
    )

    st.markdown("</div>", unsafe_allow_html=True)

    # Save Button with Enhanced Styling
    st.markdown("<div style='margin:32px 0 24px;'></div>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("💾 Save Entry", use_container_width=True):
            ok, msg = em.add_entry(
                user.id,
                entry_date.isoformat(),
                float(mood),
                sleep_hours,
                screen_time,
                study_hours,
                journal_text,
            )
            if ok:
                st.success(msg)
                st.rerun()
            else:
                st.error(msg)


def _summary_card(icon: str, label: str, value: str, color: str):
    st.markdown(
        f"""
        <div style="background:linear-gradient(135deg, rgba(22, 33, 62, 0.8) 0%, rgba(15, 52, 96, 0.8) 100%);backdrop-filter:blur(10px);border:1px solid rgba(255,255,255,0.1);border-radius:16px;padding:1.25rem 1.5rem;box-shadow:0 8px 25px rgba(0,0,0,0.3);position:relative;overflow:hidden;">
        <div style="position:absolute;top:0;left:0;right:0;height:4px;background:linear-gradient(90deg,{color},#00d4ff);"></div>
        <div style="width:48px;height:48px;border-radius:50%;background:linear-gradient(135deg,{color},rgba(0,212,255,0.8));color:#ffffff;display:flex;align-items:center;justify-content:center;font-size:1.4rem;margin-bottom:12px;border:2px solid rgba(255,255,255,0.2);box-shadow:0 4px 12px {color}40;">{icon}</div>
        <div style="color:#b8c5d6;font-size:0.9rem;font-weight:500;text-transform:uppercase;letter-spacing:0.5px;">{label}</div>
        <div style="font-weight:700;font-size:1.8rem;color:#ffffff;margin-top:4px;">{value}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def dashboard_page():
    user = st.session_state.user
    em = st.session_state.entry_manager
    entries = em.get_entries(user.id)

    # Enhanced Header: Welcome back, date, avatar placeholder
    from datetime import datetime as dt
    today_str = dt.now().strftime("%A, %b %d, %Y")
    header_col1, header_col2 = st.columns([3, 1])
    with header_col1:
        st.markdown(f"<h1 style='margin:0 0 8px;font-size:2.2rem;color:#ffffff;font-weight:700;'>Welcome back, {user.username}!</h1>", unsafe_allow_html=True)
        st.markdown("<p style='margin:0;color:#e0e6ff;font-size:1rem;font-weight:400;'>Here's your wellness summary for today.</p>", unsafe_allow_html=True)
    with header_col2:
        st.markdown(f"<p style='text-align:right;margin:0 0 8px 0;color:#b8c5d6;font-size:0.95rem;font-weight:500;'>{today_str}</p>", unsafe_allow_html=True)
        st.markdown(
            "<div style='width:48px;height:48px;border-radius:50%;background:linear-gradient(135deg,#00d4ff,#007bff);margin-left:auto;border:2px solid rgba(255,255,255,0.2);box-shadow:0 4px 12px rgba(0,212,255,0.3);'></div>",
            unsafe_allow_html=True,
        )
    st.markdown("<div style='margin:32px 0 24px;'></div>", unsafe_allow_html=True)

    latest = entries[-1] if entries else None
    energy = Analyzer.entry_to_energy(latest) if latest else 0.0
    productivity = Analyzer.entry_to_productivity(latest) if latest else 0.0
    energy_list = [Analyzer.entry_to_energy(e) for e in entries] if entries else []

    if entries:
        st.markdown("<h2 style='font-size:1.5rem;margin-bottom:20px;color:#ffffff;font-weight:600;'>📊 Today's Summary</h2>", unsafe_allow_html=True)
    s1, s2, s3, s4, s5 = st.columns(5)
    with s1:
        _summary_card("😊", "Mood", str(int(latest["mood"])), "#00d4ff")
    with s2:
        _summary_card("🌙", "Sleep Hours", f"{latest['sleep_hours']:.1f}", "#667eea")
    with s3:
        _summary_card("📱", "Screen Time", f"{latest['screen_time']:.1f}h", "#764ba2")
    with s4:
        _summary_card("📚", "Study Hours", f"{latest['study_hours']:.1f}h", "#f093fb")
    with s5:
        _summary_card("⚡", "Energy Score", f"{energy:.1f}", "#4facfe")
    st.markdown("<div style='margin:32px 0 24px;'></div>", unsafe_allow_html=True)

    # Enhanced Journal Summary Section
    if entries and any(entry.get("journal_text", "").strip() for entry in entries):
        st.markdown("<h2 style='font-size:1.5rem;margin-bottom:20px;color:#ffffff;font-weight:600;'>📝 Recent Journal</h2>", unsafe_allow_html=True)
        latest_journal = None
        for entry in reversed(entries):
            if entry.get("journal_text", "").strip():
                latest_journal = entry
                break

        if latest_journal:
            journal_preview = latest_journal["journal_text"][:250] + "..." if len(latest_journal["journal_text"]) > 250 else latest_journal["journal_text"]
            sentiment = Analyzer.analyze_journal_sentiment(latest_journal["journal_text"])["sentiment"]
            sentiment_emoji = {"positive": "😊", "negative": "😔", "neutral": "😐"}.get(sentiment, "😐")
            sentiment_color = {"positive": "#4ade80", "negative": "#f87171", "neutral": "#94a3b8"}.get(sentiment, "#94a3b8")

            st.markdown(
                f"""
                <div style="background:linear-gradient(135deg, rgba(22, 33, 62, 0.8) 0%, rgba(15, 52, 96, 0.8) 100%);backdrop-filter:blur(10px);border:1px solid rgba(255,255,255,0.1);border-radius:16px;padding:1.5rem;box-shadow:0 8px 25px rgba(0,0,0,0.3);position:relative;overflow:hidden;">
                <div style="position:absolute;top:0;left:0;right:0;height:4px;background:linear-gradient(90deg,{sentiment_color},#00d4ff);"></div>
                <div style="display:flex;align-items:center;margin-bottom:12px;">
                <span style="font-size:1.5rem;margin-right:12px;">{sentiment_emoji}</span>
                <span style="color:#e0e6ff;font-size:0.95rem;font-weight:500;">Latest Entry • {latest_journal['date']}</span>
                <span style="margin-left:auto;padding:4px 12px;border-radius:12px;background:{sentiment_color}20;color:{sentiment_color};font-size:0.8rem;font-weight:600;text-transform:uppercase;">{sentiment}</span>
                </div>
                <p style="color:#ffffff;margin:0;font-size:1rem;line-height:1.6;font-weight:400;">{journal_preview}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
        st.markdown("<div style='margin:32px 0 24px;'></div>", unsafe_allow_html=True)

    # Row: Quick Entry | Today's Insight | Tomorrow's Prediction
    qe_col, insight_col, pred_col = st.columns(3)
    today = date.today().isoformat()
    existing = em.get_entry_by_date(user.id, today)

    with qe_col:
        st.markdown('<span id="qe-section"></span>', unsafe_allow_html=True)
        st.markdown(
            """
            <div style="background:linear-gradient(180deg,#b8c8f0 0%,#8b9ed8 100%);border-radius:12px 12px 0 0;padding:14px 18px;">
            <strong style="color:#2d3139;">Quick Entry</strong>
            </div>
            <div style="background:#f8f9fc;border:1px solid rgba(0,0,0,0.06);border-top:none;border-radius:0 0 12px 12px;padding:1rem;box-shadow:0 2px 8px rgba(0,0,0,0.04);">
            """,
            unsafe_allow_html=True,
        )
        mood_val = int(existing["mood"]) if existing else 5
        mood_options = {"😁": 9, "🙂": 6, "😐": 4, "😞": 2}
        mood_keys = list(mood_options.keys())
        mood_idx = min(range(len(mood_keys)), key=lambda i: abs(mood_options[mood_keys[i]] - mood_val))
        mood_choice = st.radio("Mood", options=mood_keys, index=mood_idx, horizontal=True, key="qe_mood", label_visibility="collapsed")
        mood_val = mood_options.get(mood_choice, mood_val)
        sleep_qe = st.number_input("Sleep (hours)", 0.0, 24.0, existing["sleep_hours"] if existing else 7.0, step=0.5, key="qe_sleep")
        screen_qe = st.number_input("Screen time (h)", 0.0, 24.0, existing["screen_time"] if existing else 4.0, step=0.5, key="qe_screen")
        study_qe = st.number_input("Study (hours)", 0.0, 24.0, existing["study_hours"] if existing else 2.0, step=0.5, key="qe_study")
        journal_qe = st.text_area("Quick note (optional)", value=existing["journal_text"] if existing else "", height=60, key="qe_journal", placeholder="How was your day?")
        if st.button("✓ Save Entry", key="qe_save"):
            ok, msg = em.add_entry(user.id, today, float(mood_val), sleep_qe, screen_qe, study_qe, journal_qe)
            if ok:
                st.success(msg)
                st.rerun()
            else:
                st.error(msg)
        st.markdown("</div>", unsafe_allow_html=True)

    with insight_col:
        st.markdown(
            """
            <div style="background:#b8d4b8;border-radius:12px 12px 0 0;padding:14px 18px;">
            <strong style="color:#2d3139;">Today's Insight</strong>
            </div>
            <div style="background:#e8f2e8;border:1px solid rgba(0,0,0,0.06);border-top:none;border-radius:0 0 12px 12px;padding:1rem;min-height:140px;box-shadow:0 2px 8px rgba(0,0,0,0.04);">
            """,
            unsafe_allow_html=True,
        )
        if entries:
            insight_text = (
                f"Your energy today is <strong>{energy:.1f}</strong>. "
                + ("Keep it up!" if energy >= 5 else "Consider more sleep or less screen time.")
            )
            st.markdown(f"<p style='color:#2d3139;font-size:0.9rem;margin:0;'>{insight_text}</p>", unsafe_allow_html=True)
        else:
            st.markdown("<p style='color:#2d3139;font-size:0.9rem;margin:0;'>Add your first entry to see insights.</p>", unsafe_allow_html=True)
        if st.button("View All Insights", key="insight_link"):
            st.session_state.nav_to = "Insights"
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

    with pred_col:
        pred = Analyzer.predict_tomorrow_energy(energy_list) if energy_list else 0.0
        pred_pct = max(0, min(1.0, pred / 10.0))
        st.markdown(
            """
            <div style="background:linear-gradient(180deg,#e8d8f0 0%,#d0b8e0 100%);border-radius:12px 12px 0 0;padding:14px 18px;">
            <strong style="color:#2d3139;">Tomorrow's Prediction</strong>
            </div>
            <div style="background:#f5f0f8;border:1px solid rgba(0,0,0,0.06);border-top:none;border-radius:0 0 12px 12px;padding:1rem;box-shadow:0 2px 8px rgba(0,0,0,0.04);">
            """,
            unsafe_allow_html=True,
        )
        if entries:
            st.markdown(f"<p style='color:#2d3139;font-size:0.9rem;margin:0 0 8px;'>Predicted Energy: <strong>{pred:.1f}</strong></p>", unsafe_allow_html=True)
            st.progress(pred_pct)
        else:
            st.markdown("<p style='color:#2d3139;font-size:0.9rem;margin:0;'>Add entries to get a prediction.</p>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    if not entries:
        return
    st.markdown("<div style='margin:28px 0 12px;'></div>", unsafe_allow_html=True)
    st.markdown("<h2 style='font-size:1.15rem;margin-bottom:12px;color:#1a1d24;'>Charts</h2>", unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        mood_vs_sleep_scatter(entries)
    with c2:
        productivity_over_time(entries, [Analyzer.entry_to_productivity(e) for e in entries])
    energy_trend(entries, energy_list)


def insights_page():
    # Page header with styling
    st.markdown("<h1 style='font-size:2.2rem;margin-bottom:8px;color:#ffffff;font-weight:700;'>📈 Insights</h1>", unsafe_allow_html=True)
    st.markdown("<p style='margin:0 0 24px 0;color:#e0e6ff;font-size:1rem;font-weight:400;'>Visualize your patterns, get smart insights, monitor burnout risk, and optimize performance.</p>", unsafe_allow_html=True)

    user = st.session_state.user
    em = st.session_state.entry_manager
    entries = em.get_entries(user.id)

    if not entries:
        st.info("No entries yet. Add some daily entries to see insights.")
        return

    # Create tabs for different insight types
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Charts", "🧠 Smart Insights", "⚠️ Burnout Monitor", "🚀 Performance"])

    with tab1:
        st.markdown("<h2 style='font-size:1.5rem;margin-bottom:16px;color:#ffffff;font-weight:600;'>Data Visualizations</h2>", unsafe_allow_html=True)
        energy_scores = [Analyzer.entry_to_energy(e) for e in entries]
        productivity_values = [Analyzer.entry_to_productivity(e) for e in entries]

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("<h3 style='color:#ffffff;font-weight:600;margin-bottom:8px;'>Mood vs Sleep</h3>", unsafe_allow_html=True)
            mood_vs_sleep_scatter(entries)

        with col2:
            st.markdown("<h3 style='color:#ffffff;font-weight:600;margin-bottom:8px;'>Productivity Over Time</h3>", unsafe_allow_html=True)
            productivity_over_time(entries, productivity_values)

        st.markdown("<h3 style='color:#ffffff;font-weight:600;margin-top:16px;'>Energy Trend</h3>", unsafe_allow_html=True)
        energy_trend(entries, energy_scores)

    with tab2:
        st.markdown("<h2 style='font-size:1.5rem;margin-bottom:16px;color:#ffffff;font-weight:600;'>🧠 Smart Insights</h2>", unsafe_allow_html=True)
        insights = Analyzer.smart_insights(entries)

        if insights:
            for insight in insights:
                st.info(insight)
        else:
            st.info("No insights available yet. Keep journaling!")

        # Sentiment analysis summary styled
        st.markdown("<h3 style='color:#ffffff;font-weight:600;margin-top:24px;'>Journal Sentiment Summary</h3>", unsafe_allow_html=True)
        sentiments = []
        total_stress = 0
        total_positive = 0

        for entry in entries:
            journal_text = entry.get("journal_text", "")
            if journal_text:
                analysis = Analyzer.analyze_journal_sentiment(journal_text)
                sentiments.append(analysis["sentiment"])
                total_stress += analysis["stress_count"]
                total_positive += analysis["positive_count"]

        if sentiments:
            col1, col2, col3 = st.columns(3)
            with col1:
                st.markdown("<div style='background:linear-gradient(135deg,#00d4ff,#7b61ff);border-radius:12px;padding:1rem;text-align:center;color:#ffffff;'>\n                    <div style='font-size:1.25rem;font-weight:700;'>" + str(sentiments.count("positive")) + "</div>\n                    <div style='font-size:0.85rem;margin-top:4px;'>Positive</div>\n                    </div>", unsafe_allow_html=True)
            with col2:
                st.markdown("<div style='background:linear-gradient(135deg,#f093fb,#764ba2);border-radius:12px;padding:1rem;text-align:center;color:#ffffff;'>\n                    <div style='font-size:1.25rem;font-weight:700;'>" + str(sentiments.count("negative")) + "</div>\n                    <div style='font-size:0.85rem;margin-top:4px;'>Negative</div>\n                    </div>", unsafe_allow_html=True)
            with col3:
                st.markdown("<div style='background:linear-gradient(135deg,#667eea,#764ba2);border-radius:12px;padding:1rem;text-align:center;color:#ffffff;'>\n                    <div style='font-size:1.25rem;font-weight:700;'>" + str(sentiments.count("neutral")) + "</div>\n                    <div style='font-size:0.85rem;margin-top:4px;'>Neutral</div>\n                    </div>", unsafe_allow_html=True)

            st.markdown(f"<p style='color:#94a3b8;font-size:0.85rem;margin-top:12px;'>Total stress mentions: {total_stress} | Total positive mentions: {total_positive}</p>", unsafe_allow_html=True)

    with tab3:
        st.markdown("<h2 style='font-size:1.5rem;margin-bottom:16px;color:#ffffff;font-weight:600;'>⚠️ Burnout Monitor</h2>", unsafe_allow_html=True)
        burnout_data = Analyzer.burnout_monitor(entries)

        # Risk level indicator
        risk_colors = {"low": "🟢", "medium": "🟡", "high": "🔴"}
        st.markdown(
            f"<h3 style='color:#ffffff;'>Risk Level: {risk_colors[burnout_data['risk_level']]} {burnout_data['risk_level'].upper()}</h3>",
            unsafe_allow_html=True,
        )

        if burnout_data["warnings"]:
            st.markdown("<h4 style='color:#f87171;'>⚠️ Warnings</h4>", unsafe_allow_html=True)
            for warning in burnout_data["warnings"]:
                st.warning(warning)

        if burnout_data["recommendations"]:
            st.markdown("<h4 style='color:#4ade80;'>💡 Recommendations</h4>", unsafe_allow_html=True)
            for rec in burnout_data["recommendations"]:
                st.success(rec)

        if not burnout_data["warnings"]:
            st.success("No burnout indicators detected. Keep up the good work!")

    with tab4:
        st.markdown("<h2 style='font-size:1.5rem;margin-bottom:16px;color:#ffffff;font-weight:600;'>🚀 Performance Optimization</h2>", unsafe_allow_html=True)
        suggestions = Analyzer.performance_optimization(entries)

        if suggestions:
            for suggestion in suggestions:
                st.info(suggestion)
        else:
            st.info("Keep tracking your activities to get personalized optimization tips!")


def main():
    st.set_page_config(
        page_title="Personal Reality Dashboard",
        page_icon="📊",
        layout="wide",
    )
    init_session()
    inject_custom_css(is_login=(st.session_state.user is None))

    if st.session_state.user is None:
        login_page()
        return

    user = st.session_state.user
    st.sidebar.markdown(
        "<p style='font-weight:600;font-size:1rem;color:#2d3139;margin:0 0 4px;'>Personal Reality Dashboard</p>"
        "<p style='font-size:0.8rem;color:#6b7280;margin:0 0 20px;'>" + user.username + "</p>",
        unsafe_allow_html=True,
    )
    st.sidebar.markdown("---")
    options = ["📊 Dashboard", "✏️ Add Entry", "📈 Insights"]
    nav_to = st.session_state.pop("nav_to", None)
    idx = 2 if nav_to == "Insights" else (1 if nav_to == "Daily Entry" else 0)
    page = st.sidebar.radio("Navigate", options, index=idx, label_visibility="collapsed")
    page_map = {"📊 Dashboard": "Dashboard", "✏️ Add Entry": "Daily Entry", "📈 Insights": "Insights"}
    page = page_map.get(page, "Dashboard")
    if st.sidebar.button("Logout"):
        st.session_state.user = None
        st.rerun()
    st.sidebar.markdown("<div style='margin:16px 0;'></div>", unsafe_allow_html=True)

    if page == "Dashboard":
        dashboard_page()
    elif page == "Daily Entry":
        daily_entry_page()
    else:
        insights_page()


if __name__ == "__main__":
    main()