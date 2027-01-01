import os
from datetime import datetime, timedelta, timezone
import streamlit as st
import requests
from dotenv import load_dotenv

load_dotenv()

# ==========================================
# ১. পেজ কনফিগারেশন সেটআপ (টাইটেল, আইকন ও লেআউট)
# ==========================================
st.set_page_config(
    page_title="FurMula 3.0",  # ব্রাউজার ট্যাবের টাইটেল
    page_icon="🐾",                         # ব্রাউজার ট্যাবের আইকন
    layout="wide",                          # সম্পূর্ণ স্ক্রিনজুড়ে ড্যাশবোর্ড দেখাবে
    initial_sidebar_state="expanded"       # সাইডবার খোলা থাকবে
)

# ==========================================
# আধুনিক UI/UX কাস্টম CSS
# ==========================================
st.markdown("""
<style>
    /* মূল ব্যাকগ্রাউন্ড ও ফন্ট */
    .stApp {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    /* কার্ড ও ফর্ম স্টাইল */
    [data-testid="stForm"] {
        border-radius: 16px;
        padding: 24px;
        border: 1px solid rgba(128, 128, 128, 0.2);
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.08);
    }
    /* বাটন স্টাইল */
    .stButton > button, [data-testid="stFormSubmitButton"] > button {
        border-radius: 10px;
        font-weight: 600;
        transition: all 0.2s ease;
        border: none;
        background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
        color: white;
    }
    .stButton > button:hover, [data-testid="stFormSubmitButton"] > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 4px 14px rgba(99, 102, 241, 0.4);
    }
    /* ডাটাফ্রেম ও ইনপুট রাউন্ডেড */
    [data-testid="stDataFrame"] {
        border-radius: 12px;
        overflow: hidden;
        border: 1px solid rgba(128, 128, 128, 0.2);
    }
    .stTextInput > div > div > input, .stSelectbox > div > div {
        border-radius: 10px;
    }
    /* সাইডবার স্টাইল */
    [data-testid="stSidebar"] {
        border-right: 1px solid rgba(128, 128, 128, 0.15);
    }
</style>
""", unsafe_allow_html=True)

def get_api_base_url():
    try:
        if "API_BASE_URL" in st.secrets:
            return str(st.secrets["API_BASE_URL"]).rstrip("/")
    except Exception:
        pass
    return os.getenv("API_BASE_URL", "http://127.0.0.1:8000").rstrip("/")


# FastAPI ব্যাকএন্ড সার্ভারের মূল URL (ডিপ্লয় করলে Streamlit Secrets বা Env থেকে নেবে)
API_BASE_URL = get_api_base_url()


# ==========================================
# ২. Session State তৈরি (লগইন তথ্য ও পাসওয়ার্ড ধরে রাখা)
# ==========================================
# ইউজার বর্তমানে লগইন অবস্থায় আছে কিনা তা ট্র্যাক রাখা
if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False

# ডিফল্ট অ্যাডমিন ইউজারনেম
if "admin_username" not in st.session_state:
    st.session_state["admin_username"] = "admin"

# ডিফল্ট অ্যাডমিন পাসওয়ার্ড
if "admin_password" not in st.session_state:
    st.session_state["admin_password"] = "1234"

# রেজিস্টার্ড অ্যাকাউন্টস (ডিফল্ট admin: 1234 সহ)
if "registered_accounts" not in st.session_state:
    st.session_state["registered_accounts"] = {
        st.session_state["admin_username"]: st.session_state["admin_password"]
    }

if "current_user" not in st.session_state:
    st.session_state["current_user"] = st.session_state["admin_username"]


# ==========================================
# ৩. অ্যাডমিন লগইন পেজ (UI ও সিকিউরিটি ফিল্টার)
# ==========================================
def login_page():
    if "dark_mode" not in st.session_state:
        st.session_state["dark_mode"] = False
    _, col_dm = st.columns([8, 1])
    with col_dm:
        dm = st.session_state["dark_mode"]
        if st.button("Mood", icon=":material/light_mode:" if dm else ":material/dark_mode:", key="dm_btn_login"):
            st.session_state["dark_mode"] = not dm
            st.rerun()
    if not st.session_state["dark_mode"]:
        st.markdown(
            """
            <style>
            .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
                background-color: #ffffff !important;
                color: #111827 !important;
            }
            .stApp h1, .stApp h2, .stApp h3, .stApp p, .stApp label, .stApp span {
                color: #111827 !important;
            }
            input, textarea,
            [data-baseweb="input"], [data-baseweb="input"] > div, [data-baseweb="input"] input,
            [data-baseweb="base-input"] {
                background-color: #f9fafb !important;
                color: #111827 !important;
                -webkit-text-fill-color: #111827 !important;
            }
            [data-baseweb="input"] button, [data-baseweb="input"] button svg {
                color: #ffffff !important;
                fill: #ffffff !important;
            }
            .st-key-dm_btn_login button {
                background-color: #ffffff !important;
                border: 1.5px solid #e2e8f0 !important;
                border-radius: 12px !important;
                color: #1e293b !important;
                padding: 8px 12px !important;
                box-shadow: 0 2px 6px rgba(0,0,0,0.06) !important;
            }
            </style>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            """
            <style>
            .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
                background-color: #0e1117 !important;
                color: #fafafa !important;
            }
            .stApp h1, .stApp h2, .stApp h3, .stApp p, .stApp label, .stApp span {
                color: #fafafa !important;
            }
            input, textarea,
            [data-baseweb="input"], [data-baseweb="input"] > div, [data-baseweb="input"] input,
            [data-baseweb="base-input"] {
                background-color: #262730 !important;
                color: #fafafa !important;
                -webkit-text-fill-color: #fafafa !important;
            }
            .st-key-dm_btn_login button {
                background-color: #1e293b !important;
                border: 2px solid #0e7490 !important;
                border-radius: 12px !important;
                color: #facc15 !important;
                padding: 8px 12px !important;
            }
            </style>
            """,
            unsafe_allow_html=True,
        )
    # টাইটেল এবং সাবটাইটেল ডিজাইন
    st.markdown("<br><br>", unsafe_allow_html=True)
    st.markdown("<h1 style='text-align: center;'>FurMula3.0 Management Portal</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: gray;'>প্যানেলে প্রবেশ করতে আপনার অ্যাডমিন ক্রেডেনশিয়াল ব্যবহার করুন</p>", unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)
    
    # ইনপুট ফর্মটি স্ক্রিনের মাঝে রাখার জন্য কলাম লেআউট ব্যবহার
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.session_state.pop("switch_to_login", False):
            st.session_state["auth_mode"] = "Login"
        if "auth_mode" not in st.session_state:
            st.session_state["auth_mode"] = "Login"

        auth_mode = st.radio(
            "অপশন সিলেক্ট করুন",
            ["Login", "Sign In"],
            horizontal=True,
            key="auth_mode",
            label_visibility="collapsed"
        )
        
        if auth_mode == "Login":
            with st.form("login_form"):
                st.subheader("Login")
                username = st.text_input("Username", placeholder="Enter username")
                password = st.text_input("Password", type="password", placeholder="Enter password")
                
                submit = st.form_submit_button("Sign In", use_container_width=True)
                
                # লগইন সাবমিট বাটন প্রেস করা হলে
                if submit:
                    u = username.strip()
                    try:
                        res = requests.post(
                            f"{API_BASE_URL}/api/auth/login",
                            json={"username": u, "password": password},
                            timeout=10,
                        ).json()
                    except Exception:
                        res = {"success": False}
                    accounts = st.session_state["registered_accounts"]
                    if res.get("success") or (u in accounts and accounts[u] == password):
                        st.session_state["logged_in"] = True
                        st.session_state["current_user"] = u
                        st.success("লগইন সফল হয়েছে!")
                        st.rerun()
                    else:
                        st.error("ভুল ইউজারনেম অথবা পাসওয়ার্ড!")

        else:
            with st.form("register_form"):
                st.subheader(":material/person_add: Sign In")
                reg_username = st.text_input("Username *", placeholder="নতুন ইউজারনেম দিন")
                reg_password = st.text_input("Password *", type="password", placeholder="পাসওয়ার্ড দিন")
                reg_confirm = st.text_input("Confirm Password *", type="password", placeholder="পুনরায় পাসওয়ার্ড দিন")
                
                reg_submit = st.form_submit_button("Register", use_container_width=True)
                
                if reg_submit:
                    u = reg_username.strip()
                    if not u or not reg_password:
                        st.error("ইউজারনেম এবং পাসওয়ার্ড অবশ্যই দিতে হবে!")
                    elif reg_password != reg_confirm:
                        st.error("পাসওয়ার্ড দুটি মিলছে না!")
                    elif u in st.session_state["registered_accounts"]:
                        st.warning("এই ইউজারনেমটি ইতিমধ্যেই আছে! অন্য একটি ইউজারনেম দিন অথবা লগইন করুন।")
                    else:
                        try:
                            reg_res = requests.post(
                                f"{API_BASE_URL}/api/auth/register",
                                json={"username": u, "password": reg_password},
                                timeout=10,
                            ).json()
                        except Exception as e:
                            reg_res = {"success": False, "error": str(e)}
                        if not reg_res.get("success"):
                            st.warning(reg_res.get("error", "এই ইউজারনেমটি ইতিমধ্যেই আছে!"))
                        else:
                            st.session_state["registered_accounts"][u] = reg_password
                            st.session_state["switch_to_login"] = True
                            st.rerun()


_http_session = requests.Session()


@st.cache_data(ttl=300, show_spinner=False)
def fetch_api_data(endpoint: str, owner: str = ""):
    """Fetch data from FastAPI backend with 300s cache for instant table switching."""
    owner_user = owner or st.session_state.get("current_user", "admin")
    return _http_session.get(
        f"{API_BASE_URL}/api/{endpoint}",
        headers={"X-Owner-User": owner_user},
        timeout=15,
    ).json()


def queue_receipt(title: str, details: dict, filename: str):
    """Store receipt in session_state so it renders outside st.form."""
    st.session_state["pending_receipt"] = (title, details, filename)


def render_pending_receipt():
    """Render queued receipt outside st.form if present."""
    if "pending_receipt" in st.session_state:
        title, details, filename = st.session_state["pending_receipt"]
        render_receipt(title, details, filename)


def render_receipt(title: str, details: dict, filename: str):
    """Render a downloadable & printable HTML receipt/slip."""
    rows_html = "".join(
        f"<tr><td style='padding:6px 12px;border-bottom:1px solid #e5e7eb;font-weight:600;'>{k}</td>"
        f"<td style='padding:6px 12px;border-bottom:1px solid #e5e7eb;'>{v}</td></tr>"
        for k, v in details.items()
    )
    html = f"""<!DOCTYPE html>
<html><head><meta charset='utf-8'><title>{title}</title></head>
<body style='font-family:Arial,sans-serif;max-width:520px;margin:30px auto;padding:20px;border:1px solid #d1d5db;border-radius:10px;'>
<h2 style='text-align:center;margin-bottom:4px;'>FurMula3.0</h2>
<h4 style='text-align:center;color:#4b5563;margin-top:0;'>{title}</h4>
<table style='width:100%;border-collapse:collapse;margin-top:16px;'>{rows_html}</table>
<p style='text-align:center;color:#6b7280;font-size:12px;margin-top:20px;'>Generated on {datetime.now(timezone(timedelta(hours=6))).strftime('%Y-%m-%d %H:%M:%S')} (BDT)</p>
<script>window.onload = function() {{ window.print(); }}</script>
</body></html>"""
    st.download_button(
        label=f"Download / Print {title}",
        data=html,
        file_name=filename,
        mime="text/html",
        icon=":material/print:",
    )


def get_lookup(endpoint: str, pk: str, label_key: str) -> dict:
    """Return {id: label} mapping from cached API data."""
    try:
        rows = fetch_api_data(endpoint).get("data", [])
        return {r[pk]: r.get(label_key, "") for r in rows if pk in r}
    except Exception:
        return {}


def record_exists(endpoint: str, field: str, value: str) -> bool:
    """Check if a record with the given field value (case-insensitive) already exists."""
    val = value.strip().lower()
    if not val:
        return False
    try:
        rows = fetch_api_data(endpoint).get("data", [])
        return any(str(r.get(field, "")).strip().lower() == val for r in rows)
    except Exception:
        return False


# ==========================================
# ৪. মূল অ্যাডমিন ড্যাশবোর্ড ফাংশন
# ==========================================
def main_dashboard():
    if "dark_mode" not in st.session_state:
        st.session_state["dark_mode"] = False
    _, col_dm = st.columns([8, 1])
    with col_dm:
        dm = st.session_state["dark_mode"]
        if st.button("Mood", icon=":material/light_mode:" if dm else ":material/dark_mode:", key="dm_btn_dash"):
            st.session_state["dark_mode"] = not dm
            st.rerun()
    # ------------------------------------------
    # 🔍 টপ সার্চ বার (ড্যাশবোর্ডের উপরে)
    # ------------------------------------------
    _, col_top_search = st.columns([5, 2])
    with col_top_search:
        top_search = st.text_input("Search", placeholder="🔍 Search", label_visibility="collapsed")
    if top_search.strip():
        q = top_search.strip().lower()
        total_matches = 0
        for t_name in ["Users", "Pets", "Breeds", "Adoptions", "Vets & Doctors", "Appointments", "Medical Records", "Product Categories", "Pet Products", "Orders", "Order Items", "Donations"]:
            ep = {
                "Users": "users", "Pets": "pets", "Breeds": "breeds", "Adoptions": "adoptions",
                "Vets & Doctors": "vets", "Appointments": "appointments", "Medical Records": "medical-records",
                "Product Categories": "categories", "Pet Products": "products", "Orders": "orders",
                "Order Items": "order-items", "Donations": "donations"
            }[t_name]
            try:
                res = fetch_api_data(ep)
                if res.get("success"):
                    st.cache_data.clear()
                    rows = res.get("data", [])
                    matches = [r for r in rows if any(q in str(v).lower() for v in r.values() if v is not None)]
                    if matches:
                        total_matches += len(matches)
                        st.markdown(f":material/folder: **{t_name}** ({len(matches)})")
                        clean_matches = [{k: v for k, v in r.items() if k != "owner_username"} for r in matches]
                        st.dataframe(clean_matches, use_container_width=True)
            except Exception:
                pass
        if total_matches == 0:
            st.warning(f"'{top_search}' এর সাথে মিলে এমন কোনো ডাটা পাওয়া যায়নি।")
        st.stop()

    # ড্যাশবোর্ড হেডার ও মডার্ন মেট্রিক কার্ড
    st.title(":material/pets: FurMula3.0 Dashboard")

    m1, m2, m3, m4 = st.columns(4)
    try:
        pets_count = len(fetch_api_data("pets").get("data", []))
        users_count = len(fetch_api_data("users").get("data", []))
        prod_count = len(fetch_api_data("products").get("data", []))
        adopt_count = len(fetch_api_data("adoptions").get("data", []))
        m1.metric("Total Pets", pets_count)
        m2.metric("Total Users", users_count)
        m3.metric("Products", prod_count)
        m4.metric("Adoptions", adopt_count)
    except Exception:
        pass
    st.markdown("<br>", unsafe_allow_html=True)

    # ------------------------------------------
    # 🚨 LOW STOCK ALERT SYSTEM (স্টক অ্যালার্ট)
    # ------------------------------------------
    try:
        # ব্যাকএন্ডের /api/products থেকে প্রোডাক্টের ডাটা আনা (ক্যাশড)
        prod_res = fetch_api_data("products")
        if prod_res.get("success"):
            products = prod_res.get("data", [])
            # যে সকল প্রোডাক্টের স্টক ৫ বা তার কম, সেগুলোকে ফিল্টার করা
            low_stock_items = [p for p in products if p.get("stock_quantity", 0) <= 5]
            
            # কম স্টক থাকা প্রোডাক্ট মিললে স্ক্রিনে লাল নোটিফিকেশন বক্স দেখানো
            if low_stock_items:
                alert_text = ":material/warning: **LOW STOCK ALERT!** নিচের পণ্যগুলোর স্টক শেষের পথে:\n"
                for item in low_stock_items:
                    alert_text += f"- **{item.get('product_name')}** (ID: {item.get('product_id')}): মাত্র **{item.get('stock_quantity')}** টি বাকি আছে!\n"
                st.error(alert_text)
    except Exception:
        pass  # ব্যাকএন্ড সার্ভার সাময়িক অফ থাকলে অ্যাপ ক্র্যাশ করবে না

    # ------------------------------------------
    # সাইডবার নেভিগেশন ও প্রোফাইল
    # ------------------------------------------
    st.sidebar.markdown(
        """
        <style>
        [data-testid="stSidebar"] [role="radiogroup"] label {
            padding: 6px 10px;
            border-radius: 8px;
            transition: box-shadow 0.2s ease, background-color 0.2s ease;
            margin-bottom: 4px;
        }
        [data-testid="stSidebar"] [role="radiogroup"] label:hover,
        [data-testid="stSidebar"] [role="radiogroup"] label:active,
        [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.18);
            background-color: rgba(128, 128, 128, 0.1);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    current_user = st.session_state.get("current_user", st.session_state["admin_username"])
    st.sidebar.markdown(f"### User: `{current_user}`")
    
    # সাইডবারে লগআউট বাটন
    if st.sidebar.button("Logout", use_container_width=True, icon=":material/logout:"):
        st.session_state["logged_in"] = False
        st.rerun()  # লগইন পেজে ফিরিয়ে দেবে

    if not st.session_state["dark_mode"]:
        st.markdown(
            """
            <style>
            .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
                background-color: #ffffff !important;
                color: #111827 !important;
            }
            [data-testid="stSidebar"] {
                background-color: #f3f4f6 !important;
                color: #111827 !important;
            }
            .stApp h1, .stApp h2, .stApp h3, .stApp p, .stApp label, .stApp span,
            [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3,
            [data-testid="stSidebar"] p, [data-testid="stSidebar"] label, [data-testid="stSidebar"] span {
                color: #111827 !important;
            }
            [data-testid="stDataFrame"] {
                filter: brightness(0.78) contrast(1.1);
            }
            [data-testid="stAlert"], [data-testid="stAlert"] > div {
                background-color: #f3f4f6 !important;
                color: #111827 !important;
                border: 1px solid #d1d5db !important;
            }
            input, textarea,
            [data-baseweb="input"], [data-baseweb="input"] > div, [data-baseweb="input"] input,
            [data-baseweb="textarea"], [data-baseweb="textarea"] > div, [data-baseweb="textarea"] textarea,
            [data-baseweb="base-input"], [data-baseweb="select"] > div,
            [data-testid="stTextArea"] textarea {
                background-color: #f9fafb !important;
                color: #111827 !important;
                -webkit-text-fill-color: #111827 !important;
            }
            [data-testid="stDateInput"] input {
                color: #ffffff !important;
                -webkit-text-fill-color: #ffffff !important;
            }
            [data-baseweb="input"] button, [data-baseweb="input"] button svg {
                color: #ffffff !important;
                fill: #ffffff !important;
            }
            .st-key-dm_btn_dash button {
                background-color: #ffffff !important;
                border: 1.5px solid #e2e8f0 !important;
                border-radius: 12px !important;
                color: #1e293b !important;
                padding: 8px 12px !important;
                box-shadow: 0 2px 6px rgba(0,0,0,0.06) !important;
            }
            </style>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            """
            <style>
            .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
                background-color: #0e1117 !important;
                color: #fafafa !important;
            }
            [data-testid="stSidebar"] {
                background-color: #262730 !important;
                color: #fafafa !important;
            }
            .stApp h1, .stApp h2, .stApp h3, .stApp p, .stApp label, .stApp span,
            [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3,
            [data-testid="stSidebar"] p, [data-testid="stSidebar"] label, [data-testid="stSidebar"] span {
                color: #fafafa !important;
            }
            [data-testid="stDataFrame"] {
                filter: invert(0.93) hue-rotate(180deg);
            }
            [data-testid="stAlert"], [data-testid="stAlert"] > div {
                background-color: #1f2937 !important;
                color: #fafafa !important;
            }
            .stButton > button, [data-testid="stFormSubmitButton"] > button,
            [data-testid="stDownloadButton"] > button {
                background-color: #1f2937 !important;
                color: #fafafa !important;
                border: 1px solid #4b5563 !important;
            }
            [data-baseweb="popover"], [data-baseweb="menu"], [role="listbox"], [role="option"] {
                background-color: #262730 !important;
                color: #fafafa !important;
            }
            input, textarea,
            [data-baseweb="input"], [data-baseweb="input"] > div, [data-baseweb="input"] input,
            [data-baseweb="textarea"], [data-baseweb="textarea"] > div, [data-baseweb="textarea"] textarea,
            [data-baseweb="base-input"], [data-baseweb="select"] > div,
            [data-testid="stDateInput"] > div, [data-testid="stDateInput"] input,
            [data-testid="stTextArea"] textarea {
                background-color: #262730 !important;
                color: #fafafa !important;
                -webkit-text-fill-color: #fafafa !important;
            }
            [data-testid="stDateInput"] input {
                color: #111827 !important;
                -webkit-text-fill-color: #111827 !important;
            }
            .st-key-dm_btn_dash button {
                background-color: #1e293b !important;
                border: 2px solid #0e7490 !important;
                border-radius: 12px !important;
                color: #facc15 !important;
                padding: 8px 12px !important;
            }
            </style>
            """,
            unsafe_allow_html=True,
        )

    st.sidebar.markdown("---")

    # ডাটাবেজের সকল টেবিলের ম্যাপ (এন্ডপয়েন্ট ও প্রাইমারি কি)
    TABLES = {
        "Users": {"endpoint": "users", "pk": "user_id"},
        "Breeds": {"endpoint": "breeds", "pk": "breed_id"},
        "Pets": {"endpoint": "pets", "pk": "pet_id"},
        "Adoptions": {"endpoint": "adoptions", "pk": "adoption_id"},
        "Vets & Doctors": {"endpoint": "vets", "pk": "vet_id"},
        "Appointments": {"endpoint": "appointments", "pk": "appointment_id"},
        "Medical Records": {"endpoint": "medical-records", "pk": "record_id"},
        "Product Categories": {"endpoint": "categories", "pk": "category_id"},
        "Pet Products": {"endpoint": "products", "pk": "product_id"},
        "Orders": {"endpoint": "orders", "pk": "order_id"},
        "Order Items": {"endpoint": "order-items", "pk": "order_item_id"},
        "Donations": {"endpoint": "donations", "pk": "donation_id"}
    }

    # সাইডবার মেনু (সব অপশন একবারে দেখা যাবে)
    selected_option = st.sidebar.radio(
        "Menu", 
        ["View Database Tables", "Add New Data", "Restock Product", "Delete Data", "Change Password"]
    )

    # ==========================================
    # অপশন ১: ডাটা টেবিল ভিউ (View Database Tables)
    # ==========================================
    if selected_option == "View Database Tables":
        col1, _ = st.columns([2, 6])
        with col1:
            table_name = st.selectbox("কোন টেবিলটি দেখতে চান?", list(TABLES.keys()))
        endpoint = TABLES[table_name]["endpoint"]
        
        # ব্যাকএন্ড থেকে GET রিকোয়েস্টের মাধ্যমে ডাটা লোড করা (ক্যাশড)
        try:
            res = fetch_api_data(endpoint)
            if res.get("success"):
                st.cache_data.clear()
                data = res.get("data", [])
                if data:
                    clean_data = [{k: v for k, v in r.items() if k != "owner_username"} for r in data]
                    st.dataframe(clean_data, use_container_width=True)  # ডাটা গ্রিড আকারে দেখাবে
                    st.caption(f"মোট রেকর্ড: {len(data)}")
                else:
                    st.info(f"'{table_name}' টেবিলে কোনো ডাটা পাওয়া যায়নি।")
            else:
                err_msg = str(res.get("error", ""))
                if "owner_username" in err_msg:
                    st.info(f"'{table_name}' টেবিলটি খালি (Empty)। অনুগ্রহ করে নতুন ডাটা যোগ করুন।")
                else:
                    st.error(f"ডাটা লোড করতে সমস্যা হয়েছে: {err_msg or 'Unknown Error'}")
        except Exception as e:
            st.error(f"ব্যাকএন্ড সার্ভারে কানেক্ট করা যাচ্ছে না! (Error: {e})")

    # ==========================================
    # অপশন ২: নতুন তথ্য যোগ করা (Add New Data)
    # ==========================================
    elif selected_option == "Add New Data":
        st.subheader("Add New Record")
        col_add, _ = st.columns([2, 6])
        with col_add:
            add_type = st.selectbox(
                "কোন টেবিলে নতুন তথ্য যোগ করতে চান?", 
                [k for k in TABLES.keys() if k != "Order Items"]
            )
        st.markdown("---")

        # ১. ইউজার যোগ করার ফর্ম
        if add_type == "Users":
            st.subheader(":material/add_circle: Add New User")
            with st.form("add_user_form"):
                name = st.text_input("Full Name")
                email = st.text_input("Email Address")
                phone = st.text_input("Phone Number")
                user_type = st.selectbox("User Type", ["Adopter", "Donor", "General"])
                address = st.text_area("Address")
                
                submitted = st.form_submit_button("Save User")
                if submitted:
                    if record_exists("users", "email", email):
                        st.warning("এই Email দিয়ে ইতিমধ্যেই একটি User আছে! (Already exists)")
                        st.stop()
                    payload = {"name": name, "email": email, "phone": phone, "user_type": user_type, "address": address}
                    try:
                        res = requests.post(f"{API_BASE_URL}/api/users", json=payload, headers={"X-Owner-User": st.session_state.get("current_user", "admin")}).json()
                        if res.get("success"):
                            st.cache_data.clear()
                            st.success("User সফলভাবে ডাটাবেজে তৈরি হয়েছে!")
                        else:
                            st.error(f"এরর: {res.get('error')}")
                    except Exception as e:
                        st.error(f"Error: {e}")

        # ২. ব্রিড যোগ করার ফর্ম
        elif add_type == "Breeds":
            st.subheader(":material/add_circle: Add New Breed")
            with st.form("add_breed_form"):
                breed_name = st.text_input("Breed Name (e.g. Persian Cat, German Shepherd)")
                species = st.selectbox("Species", ["Cat", "Dog", "Bird", "Rabbit", "Other"])
                
                submitted = st.form_submit_button("Save Breed")
                if submitted:
                    if record_exists("breeds", "breed_name", breed_name):
                        st.warning(f"'{breed_name}' ইতিমধ্যেই ডাটাবেজে আছে! (Already exists)")
                        st.stop()
                    payload = {"breed_name": breed_name, "species": species}
                    try:
                        res = requests.post(f"{API_BASE_URL}/api/breeds", json=payload, headers={"X-Owner-User": st.session_state.get("current_user", "admin")}).json()
                        if res.get("success"):
                            st.cache_data.clear()
                            st.success("Breed সফলভাবে সেভ হয়েছে!")
                        else:
                            st.error(f"এরর: {res.get('error')}")
                    except Exception as e:
                        st.error(f"Error: {e}")

        # ৩. পেট (পোষা প্রাণী) যোগ করার ফর্ম
        elif add_type == "Pets":
            st.subheader(":material/add_circle: Add New Pet")
            with st.form("add_pet_form"):
                col_a, col_b = st.columns(2)
                with col_a:
                    name = st.text_input("Pet Name")
                    age = st.number_input("Age (Years)", min_value=0, max_value=30, value=1)
                    gender = st.selectbox("Gender", ["Male", "Female"])
                with col_b:
                    status = st.selectbox("Status", ["Available", "Adopted", "Under Treatment"])
                    breed_id = st.number_input("Breed ID", min_value=1, value=1)
                
                submitted = st.form_submit_button("Save Pet")
                if submitted:
                    if record_exists("pets", "name", name):
                        st.warning(f"'{name}' নামের Pet ইতিমধ্যেই ডাটাবেজে আছে! (Already exists)")
                        st.stop()
                    payload = {"name": name, "age": age, "gender": gender, "status": status, "breed_id": breed_id}
                    try:
                        res = requests.post(f"{API_BASE_URL}/api/pets", json=payload, headers={"X-Owner-User": st.session_state.get("current_user", "admin")}).json()
                        if res.get("success"):
                            st.cache_data.clear()
                            st.success("Pet সফলভাবে ডাটাবেজে সেভ হয়েছে!")
                        else:
                            st.error(f"এরর: {res.get('error')}")
                    except Exception as e:
                        st.error(f"Error: {e}")

        # ৪. অ্যাডাপশন রেকর্ড করার ফর্ম
        elif add_type == "Adoptions":
            st.subheader(":material/add_circle: Record New Adoption")
            with st.form("add_adoption_form"):
                col_a, col_b = st.columns(2)
                with col_a:
                    pet_id = st.number_input("Adopted Pet ID", min_value=1, value=1)
                    user_id = st.number_input("Adopter User ID", min_value=1, value=1)
                with col_b:
                    adoption_date = st.date_input("Adoption Date")
                    application_status = st.selectbox("Status", ["Pending", "Approved", "Rejected"])
                
                submitted = st.form_submit_button("Save Adoption Record")
                if submitted:
                    payload = {"pet_id": pet_id, "user_id": user_id, "adoption_date": str(adoption_date), "application_status": application_status}
                    try:
                        res = requests.post(f"{API_BASE_URL}/api/adoptions", json=payload, headers={"X-Owner-User": st.session_state.get("current_user", "admin")}).json()
                        if res.get("success"):
                            st.cache_data.clear()
                            st.success("Adoption রেকর্ড সফলভাবে জমা হয়েছে!")
                            queue_receipt("Adoption Slip", {"Pet ID": pet_id, "User ID": user_id, "Adoption Date": adoption_date, "Status": application_status}, f"adoption_{pet_id}_{user_id}.html")
                        else:
                            st.error(f"এরর: {res.get('error')}")
                    except Exception as e:
                        st.error(f"Error: {e}")

        # ৫. ভেট/ডাক্তার যোগ করার ফর্ম
        elif add_type == "Vets & Doctors":
            st.subheader(":material/add_circle: Add New Vet/Doctor")
            with st.form("add_vet_form"):
                doctor_name = st.text_input("Doctor Name")
                specialization = st.text_input("Specialization (e.g., Surgery, General Health)")
                phone = st.text_input("Phone Number")
                clinic_address = st.text_area("Clinic Address")
                
                submitted = st.form_submit_button("Save Vet Info")
                if submitted:
                    if record_exists("vets", "doctor_name", doctor_name):
                        st.warning(f"'{doctor_name}' ইতিমধ্যেই ডাটাবেজে আছে! (Already exists)")
                        st.stop()
                    payload = {"doctor_name": doctor_name, "specialization": specialization, "phone": phone, "clinic_address": clinic_address}
                    try:
                        res = requests.post(f"{API_BASE_URL}/api/vets", json=payload, headers={"X-Owner-User": st.session_state.get("current_user", "admin")}).json()
                        if res.get("success"):
                            st.cache_data.clear()
                            st.success("Vet তথ্য সফলভাবে যুক্ত হয়েছে!")
                        else:
                            st.error(f"এরর: {res.get('error')}")
                    except Exception as e:
                        st.error(f"Error: {e}")

        # ৬. অ্যাপয়েন্টমেন্ট বুকিং ফর্ম
        elif add_type == "Appointments":
            st.subheader(":material/add_circle: Create Vet Appointment")
            with st.form("add_appointment_form"):
                col_a, col_b = st.columns(2)
                with col_a:
                    pet_id = st.number_input("Pet ID", min_value=1, value=1)
                    vet_id = st.number_input("Vet/Doctor ID", min_value=1, value=1)
                with col_b:
                    appointment_date = st.date_input("Appointment Date")
                
                reason = st.text_area("Reason / Notes")
                submitted = st.form_submit_button("Book Appointment")
                if submitted:
                    payload = {"pet_id": pet_id, "vet_id": vet_id, "appointment_date": str(appointment_date), "reason": reason}
                    try:
                        res = requests.post(f"{API_BASE_URL}/api/appointments", json=payload, headers={"X-Owner-User": st.session_state.get("current_user", "admin")}).json()
                        if res.get("success"):
                            st.cache_data.clear()
                            st.success("Appointment সফলভাবে বুক করা হয়েছে!")
                            queue_receipt("Appointment Slip", {"Pet ID": pet_id, "Vet ID": vet_id, "Appointment Date": appointment_date, "Reason": reason}, f"appointment_{pet_id}_{vet_id}.html")
                        else:
                            st.error(f"এরর: {res.get('error')}")
                    except Exception as e:
                        st.error(f"Error: {e}")

        # ৭. মেডিকেল রেকর্ড যোগ করার ফর্ম
        elif add_type == "Medical Records":
            st.subheader(":material/add_circle: Add Medical Record")
            with st.form("add_medical_record_form"):
                col_a, col_b = st.columns(2)
                with col_a:
                    pet_id = st.number_input("Pet ID", min_value=1, value=1)
                    vaccine_given = st.text_input("Vaccine Given")
                with col_b:
                    treatment_date = st.date_input("Treatment Date")
                
                diagnosis = st.text_area("Diagnosis (রোগ নির্ণয়)")
                
                submitted = st.form_submit_button("Save Medical Record")
                if submitted:
                    payload = {"pet_id": pet_id, "treatment_date": str(treatment_date), "diagnosis": diagnosis, "vaccine_given": vaccine_given}
                    try:
                        res = requests.post(f"{API_BASE_URL}/api/medical-records", json=payload, headers={"X-Owner-User": st.session_state.get("current_user", "admin")}).json()
                        if res.get("success"):
                            st.cache_data.clear()
                            st.success("Medical Record সফলভাবে সেভ হয়েছে!")
                            queue_receipt("Treatment Slip", {"Pet ID": pet_id, "Treatment Date": treatment_date, "Diagnosis": diagnosis, "Vaccine Given": vaccine_given}, f"treatment_{pet_id}.html")
                        else:
                            st.error(f"এরর: {res.get('error')}")
                    except Exception as e:
                        st.error(f"Error: {e}")

        # ৮. প্রোডাক্ট ক্যাটাগরি ফর্ম
        elif add_type == "Product Categories":
            st.subheader(":material/add_circle: Add Product Category")
            with st.form("add_category_form"):
                category_name = st.text_input("Category Name (e.g. Food, Toys, Accessories)")
                
                submitted = st.form_submit_button("Save Category")
                if submitted:
                    if record_exists("categories", "category_name", category_name):
                        st.warning(f"'{category_name}' ক্যাটাগরিটি ইতিমধ্যেই আছে! (Already exists)")
                        st.stop()
                    payload = {"category_name": category_name}
                    try:
                        res = requests.post(f"{API_BASE_URL}/api/categories", json=payload, headers={"X-Owner-User": st.session_state.get("current_user", "admin")}).json()
                        if res.get("success"):
                            st.cache_data.clear()
                            st.success("Category সফলভাবে যোগ হয়েছে!")
                        else:
                            st.error(f"এরর: {res.get('error')}")
                    except Exception as e:
                        st.error(f"Error: {e}")

        # ৯. পেট প্রোডাক্টস (পণ্য) ফর্ম
        elif add_type == "Pet Products":
            st.subheader(":material/add_circle: Add Pet Product")
            cat_map = get_lookup("categories", "category_id", "category_name")
            products_list = fetch_api_data("products").get("data", [])
            col_a, col_b = st.columns(2)
            with col_b:
                category_id = st.number_input("Category ID", min_value=1, value=1)
                if category_id in cat_map:
                    st.caption(f"Category: {cat_map[category_id]}")
                stock_qty = st.number_input("Stock Quantity", min_value=0, value=10)
            cat_products = [p for p in products_list if p.get("category_id") == category_id]
            cat_product_names = [p.get("product_name", "") for p in cat_products if p.get("product_name")]
            with col_a:
                selected_prod_opt = st.selectbox(
                    "Product Name",
                    options=cat_product_names + ["+ Add New Product"],
                )
                if selected_prod_opt == "+ Add New Product":
                    product_name = st.text_input("New Product Name", placeholder="নতুন প্রোডাক্টের নাম লিখুন")
                    default_price = 500.0
                else:
                    product_name = selected_prod_opt
                    matched_prod = next((p for p in cat_products if p.get("product_name") == selected_prod_opt), None)
                    default_price = float(matched_prod.get("price", 500.0)) if matched_prod else 500.0
                price = st.number_input("Price (BDT)", min_value=0.0, value=default_price)
            
            if st.button("Save Product", type="primary"):
                existing_prod = next(
                    (p for p in products_list if p.get("product_name", "").strip().lower() == product_name.strip().lower()),
                    None,
                )
                payload = {"product_name": product_name.strip(), "price": price, "category_id": category_id, "stock_quantity": stock_qty}
                try:
                    if existing_prod:
                        new_stock = int(existing_prod.get("stock_quantity", 0)) + int(stock_qty)
                        res = requests.put(
                            f"{API_BASE_URL}/api/products/{existing_prod['product_id']}",
                            json={"price": price, "stock_quantity": new_stock},
                        ).json()
                        if res.get("success"):
                            st.cache_data.clear()
                            st.success(f"Product restocked! +{stock_qty} যোগ হয়ে মোট স্টক: {new_stock}")
                        else:
                            st.error(f"এরর: {res.get('error')}")
                    else:
                        res = requests.post(f"{API_BASE_URL}/api/products", json=payload, headers={"X-Owner-User": st.session_state.get("current_user", "admin")}).json()
                        if res.get("success"):
                            st.cache_data.clear()
                            st.success("Product সফলভাবে ডাটাবেজে যুক্ত হয়েছে!")
                        else:
                            st.error(f"এরর: {res.get('error')}")
                except Exception as e:
                    st.error(f"Error: {e}")

        # ১০. অর্ডার ও অর্ডার আইটেম যুক্ত করার কম্বাইন্ড ফর্ম
        elif add_type == "Orders":
            st.subheader(":material/add_circle: Add Product Order")
            products_data = fetch_api_data("products").get("data", [])
            product_prices = {p["product_id"]: float(p.get("price", 0.0)) for p in products_data}
            product_names = {p["product_id"]: p.get("product_name", "") for p in products_data}

            col_a, col_b = st.columns(2)
            with col_a:
                user_id = st.number_input("User ID", min_value=1, value=1, step=1)
                user_map = get_lookup("users", "user_id", "full_name")
                if user_id in user_map:
                    st.caption(f"User: {user_map[user_id]}")
                col_b1, col_b2 = st.columns(2)
                with col_b1:
                    product_id = st.number_input("Product ID", min_value=1, value=1, step=1)
                with col_b2:
                    quantity = st.number_input("Quantity", min_value=1, value=1, step=1)
            with col_b:
                order_date = st.date_input("Order Date")
                unit_price = product_prices.get(product_id, 0.0)
                auto_total = unit_price * quantity
                if product_id in product_names:
                    st.caption(f"Item: {product_names[product_id]} | Unit Price: {unit_price:.2f} BDT")
                total_amount = st.number_input("Total Amount (BDT)", min_value=0.0, value=float(auto_total), step=10.0)
            
            if st.button("Create Order", type="primary"):
                order_dt = f"{order_date} {datetime.now(timezone(timedelta(hours=6))).strftime('%H:%M:%S')}"
                payload = {
                    "user_id": user_id, 
                    "total_amount": total_amount, 
                    "order_date": order_dt,
                    "product_id": product_id,
                    "quantity": quantity
                }
                try:
                    res = requests.post(f"{API_BASE_URL}/api/orders", json=payload, headers={"X-Owner-User": st.session_state.get("current_user", "admin")}).json()
                    if res.get("success"):
                        st.cache_data.clear()
                        st.success("Order এবং Product Details সফলভাবে সেভ হয়েছে!")
                        render_receipt("Purchase Receipt", {"User ID": user_id, "Product": product_names.get(product_id, f"ID {product_id}"), "Quantity": quantity, "Total Amount (BDT)": f"{total_amount:.2f}", "Order Date": order_dt}, f"order_{user_id}_{product_id}.html")
                    else:
                        st.error(f"এরর: {res.get('error')}")
                except Exception as e:
                    st.error(f"Error: {e}")

        # ১১. ডোনেশন যোগ করার ফর্ম
        elif add_type == "Donations":
            st.subheader(":material/add_circle: Record Donation")
            with st.form("add_donation_form"):
                col_a, col_b = st.columns(2)
                with col_a:
                    user_id = st.number_input("Donor User ID", min_value=1, value=1)
                    amount = st.number_input("Donation Amount (BDT)", min_value=1.0, value=500.0)
                with col_b:
                    donation_date = st.date_input("Donation Date")
                    payment_method = st.selectbox("Payment Method", ["bKash", "Nagad", "Rocket", "Bank Transfer", "Cash"])
                
                submitted = st.form_submit_button("Save Donation")
                if submitted:
                    payload = {"user_id": user_id, "amount": amount, "donation_date": str(donation_date), "payment_method": payment_method}
                    try:
                        res = requests.post(f"{API_BASE_URL}/api/donations", json=payload, headers={"X-Owner-User": st.session_state.get("current_user", "admin")}).json()
                        if res.get("success"):
                            st.cache_data.clear()
                            st.success("Donation রেকর্ড সফলভাবে যোগ হয়েছে!")
                            queue_receipt("Donation Receipt", {"Donor User ID": user_id, "Amount (BDT)": f"{amount:.2f}", "Payment Method": payment_method, "Donation Date": donation_date}, f"donation_{user_id}.html")
                        else:
                            st.error(f"এরর: {res.get('error')}")
                    except Exception as e:
                        st.error(f"Error: {e}")

    # ==========================================
    # অপশন ২ক: প্রোডাক্টের স্টক ও দাম আপডেট (Update Stock & Price)
    # ==========================================
        render_pending_receipt()

    elif selected_option == "Restock Product":
        st.header(":material/edit: Restock Product")
        try:
            prod_res = fetch_api_data("products")
            products = prod_res.get("data", []) if prod_res.get("success") else []
        except Exception as e:
            products = []
            st.error(f"ব্যাকএন্ড থেকে প্রোডাক্ট লোড করা যাচ্ছে না: {e}")

        if products:
            cat_map = get_lookup("categories", "category_id", "category_name")
            col_cat, col_upd, _ = st.columns([1.5, 3, 3.5])
            with col_cat:
                upd_cat_id = st.number_input("Category ID", min_value=1, value=1, step=1, key="upd_cat_id")
                if upd_cat_id in cat_map:
                    st.caption(f"Category: {cat_map[upd_cat_id]}")
            filtered_products = [p for p in products if p.get("category_id") == upd_cat_id]
            if not filtered_products:
                st.info(f"Category ID {upd_cat_id} এ কোনো প্রোডাক্ট পাওয়া যায়নি।")
                st.stop()
            product_options = {
                f"{p['product_name']} (Price: {p['price']}, Stock: {p['stock_quantity']})": p
                for p in filtered_products
            }
            with col_upd:
                selected_label = st.selectbox("আপডেট করার জন্য প্রোডাক্ট সিলেক্ট করুন", list(product_options.keys()))
            selected_prod = product_options[selected_label]

            with st.form("update_product_form"):
                col_a, col_b = st.columns(2)
                with col_a:
                    new_price = st.number_input("New Price (BDT)", min_value=0.0, value=float(selected_prod.get("price", 0.0)))
                with col_b:
                    new_stock = st.number_input("New Stock Quantity", min_value=0, value=int(selected_prod.get("stock_quantity", 0)), step=1)

                btn_update_prod = st.form_submit_button("Update Product", icon=":material/save:")
                if btn_update_prod:
                    payload = {"price": new_price, "stock_quantity": new_stock}
                    try:
                        res = requests.put(f"{API_BASE_URL}/api/products/{selected_prod['product_id']}", json=payload, headers={"X-Owner-User": st.session_state.get("current_user", "admin")}).json()
                        if res.get("success"):
                            st.cache_data.clear()
                            st.success("Product-এর দাম ও স্টক সফলভাবে আপডেট হয়েছে!")
                            st.rerun()
                        else:
                            st.error(f"এরর: {res.get('error')}")
                    except Exception as e:
                        st.error(f"Error: {e}")
        else:
            st.info("আপডেট করার মতো কোনো প্রোডাক্ট পাওয়া যায়নি।")

    # ==========================================
    # অপশন ৩: তথ্য মুছে ফেলা (Delete Data)
    # ==========================================
    elif selected_option == "Delete Data":
        st.subheader("Delete Record")
        col_del, _ = st.columns([2, 6])
        with col_del:
            del_type = st.selectbox("কোন টেবিল থেকে তথ্য মুছতে চান?", list(TABLES.keys()))
        endpoint = TABLES[del_type]["endpoint"]
        
        # যে রেকর্ডটি ডিলিট করতে হবে তার প্রাইমারি কি (ID)
        del_id = st.number_input("রেকর্ড ID বা Primary Key দিন:", min_value=1, value=1, step=1)
        
        if st.button("Delete Record", type="primary", icon=":material/delete:"):
            try:
                # DELETE API কল করা
                res = requests.delete(f"{API_BASE_URL}/api/{endpoint}/{del_id}", headers={"X-Owner-User": st.session_state.get("current_user", "admin")}).json()
                if res.get("success"):
                    st.cache_data.clear()
                    st.success(f"{del_type} ID {del_id} সফলভাবে মুছে ফেলা হয়েছে!")
                else:
                    st.error(f"এরর: {res.get('error')}")
            except Exception as e:
                st.error(f"Error: {e}")

    # ==========================================
    # অপশন ৪: পাসওয়ার্ড পরিবর্তন (Change Password)
    # ==========================================
    elif selected_option == "Change Password":
        st.header(":material/lock_reset: Change Admin Credentials")
        with st.form("change_credentials_form"):
            current_pass = st.text_input("Current Password", type="password")
            new_username = st.text_input("New Username", value=st.session_state["admin_username"])
            new_password = st.text_input("New Password", type="password")
            confirm_password = st.text_input("Confirm New Password", type="password")
            
            btn_update = st.form_submit_button("Update Credentials")
            
            if btn_update:
                if current_pass != st.session_state["admin_password"]:
                    st.error("বর্তমান পাসওয়ার্ড সঠিক নয়!")
                elif not new_password:
                    st.error("নতুন পাসওয়ার্ড খালি রাখা যাবে না!")
                elif new_password != confirm_password:
                    st.error("নতুন পাসওয়ার্ড মিলছে না!")
                else:
                    # সেশন স্টেটে নতুন ইউজারনেম ও পাসওয়ার্ড সেভ করা
                    st.session_state["admin_username"] = new_username
                    st.session_state["admin_password"] = new_password
                    st.success("ক্রেডেনশিয়াল সফলভাবে আপডেট হয়েছে!")


# ==========================================
# ৫. অ্যাক্সেস ফ্লো কন্ট্রোল (লগইন স্ট্যাটাস চেক)
# ==========================================
if not st.session_state["logged_in"]:
    login_page()       # ইউজার লগইন না থাকলে লগইন পেজ দেখাবে
else:
    main_dashboard()   # ইউজার লগইন থাকলে ড্যাশবোর্ড দেখাবে