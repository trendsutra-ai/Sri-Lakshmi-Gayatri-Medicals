import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import base64
import io
import os
from datetime import date, datetime
from PIL import Image

# -----------------------------------------------------------------------------
# 1. PAGE CONFIG (Full-Width Workspace, No Sidebar)
# -----------------------------------------------------------------------------
_favicon = "🏥"
for _logo_file in ["logo.png", "logo.jpg", "logo.jpeg", "logo.webp"]:
    if os.path.exists(_logo_file):
        try:
            _favicon = Image.open(_logo_file)
            break
        except Exception:
            pass

st.set_page_config(
    page_title="Sri Lakshmi Gayatri Medicals — Accounts & Expenditure",
    page_icon=_favicon,
    layout="wide",
    initial_sidebar_state="collapsed",
)

# -----------------------------------------------------------------------------
# 2. CSS (Single-Line Nav Centered, Horizontal Scroll Tables on Mobile)
# -----------------------------------------------------------------------------
st.markdown("""
<style>
    [data-testid="stToolbarActions"],
    [data-testid="stDecoration"],
    .stDeployButton,
    button[kind="header"],
    [data-testid="stSidebar"],
    [data-testid="collapsedControl"] {
        display: none !important;
    }
    #MainMenu {
        visibility: visible !important;
    }

    header[data-testid="stHeader"] {
        background: transparent !important;
        height: 1.6rem !important;
        min-height: 1.6rem !important;
    }
    .block-container {
        padding-top: 1.35rem !important;
        padding-bottom: 1.8rem !important;
        max-width: 1140px !important;
        margin-left: auto !important;
        margin-right: auto !important;
    }

    /* Banner Styling */
    .top-banner {
        background: linear-gradient(135deg, #0f766e 0%, #115e59 55%, #134e4a 100%);
        padding: 0.9rem 1.3rem;
        border-radius: 12px;
        color: #ffffff;
        margin-bottom: 0.7rem;
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: center;
        gap: 14px;
        box-shadow: 0 4px 14px rgba(15, 118, 110, 0.25);
        text-align: center;
    }
    .banner-text-box {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
    }
    .banner-title {
        margin: 0;
        color: #ffffff;
        font-size: clamp(1.55rem, 2.8vw, 2.35rem);
        font-weight: 800;
        line-height: 1.2;
    }
    .banner-subtitle {
        margin: 3px 0 0 0;
        color: #ccfbf1;
        font-size: clamp(0.95rem, 1.3vw, 1.12rem);
        font-weight: 600;
        line-height: 1.25;
    }

    /* Original readable font size & single-line labels */
    html, body, [class*="st-"], .stMarkdown, .stMarkdown p, .stMarkdown li,
    label, .stTextInput label, .stSelectbox label, .stDateInput label, .stRadio label,
    .stCheckbox label, .stAlert, .stCaption, [data-testid="stCaptionContainer"] {
        font-size: 0.95rem !important;
        line-height: 1.32 !important;
    }
    label, .stTextInput label, .stSelectbox label, .stDateInput label,
    [data-testid="stMetricLabel"], .stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown h4 {
        white-space: nowrap !important;
    }
    input, textarea, select, [data-testid="stDataFrame"], [data-testid="stTable"], code, pre {
        font-size: 0.95rem !important;
    }
    [data-testid="stMetricValue"] {
        font-size: 1.25rem !important;
        font-weight: 800 !important;
        white-space: nowrap !important;
    }

    /* Centered Horizontal Navigation Bar Directly Below Banner */
    [data-testid="stRadio"] {
        display: flex !important;
        flex-direction: row !important;
        align-items: center !important;
        justify-content: center !important;
        width: 100% !important;
        margin: 0 auto 0.35rem auto !important;
    }
    [data-testid="stRadio"] > div {
        display: flex !important;
        justify-content: center !important;
        width: 100% !important;
    }
    [data-testid="stRadio"] > label {
        display: none !important;
    }
    div[role="radiogroup"] {
        display: flex !important;
        flex-direction: row !important;
        flex-wrap: nowrap !important;
        justify-content: center !important;
        align-items: center !important;
        margin: 0 auto !important;
        width: fit-content !important;
        max-width: 100% !important;
        overflow-x: auto !important;
        gap: 4px !important;
        background-color: rgba(15, 118, 110, 0.08) !important;
        padding: 6px 10px !important;
        border-radius: 12px !important;
        border: 1px solid rgba(15, 118, 110, 0.25) !important;
    }
    div[role="radiogroup"] label {
        padding: 4px 7px !important;
        border-radius: 8px !important;
        font-weight: 700 !important;
        font-size: 0.84rem !important;
        white-space: nowrap !important;
        flex-shrink: 0 !important;
    }

    /* Mobile-friendly Navigation & Horizontal Tables (<= 768px) */
    @media (max-width: 768px) {
        .block-container {
            padding-left: 0.65rem !important;
            padding-right: 0.65rem !important;
            padding-top: 1.1rem !important;
        }
        div[role="radiogroup"] {
            flex-wrap: wrap !important;
            justify-content: center !important;
            width: 100% !important;
            overflow-x: visible !important;
            gap: 6px !important;
            padding: 8px !important;
        }
        div[role="radiogroup"] label {
            padding: 8px 10px !important;
            font-size: 0.86rem !important;
            min-height: 38px !important;
            display: inline-flex !important;
            align-items: center !important;
            background: rgba(255, 255, 255, 0.05) !important;
            border: 1px solid rgba(94, 234, 212, 0.2) !important;
        }
        /* Keep custom table rows horizontal & scrollable on mobile */
        [data-testid="stVerticalBlock"]:has(.slgm-tbl-marker) {
            overflow-x: auto !important;
            -webkit-overflow-scrolling: touch !important;
            padding-bottom: 6px !important;
        }
        [data-testid="stVerticalBlock"]:has(.slgm-tbl-marker) [data-testid="stHorizontalBlock"] {
            flex-wrap: nowrap !important;
            flex-direction: row !important;
            min-width: 780px !important;
            width: max-content !important;
        }
        [data-testid="stVerticalBlock"]:has(.slgm-tbl-marker) [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
            flex: 0 0 auto !important;
            min-width: 92px !important;
            width: auto !important;
        }
    }

    input::placeholder {
        opacity: 0.5 !important;
        font-style: italic;
    }

    .stButton>button, .stDownloadButton>button {
        border-radius: 7px;
        font-weight: 700;
        padding: 0.45rem 0.8rem;
        font-size: 0.92rem !important;
        white-space: nowrap !important;
    }

    /* Compact Edit & Delete icon buttons */
    button[kind="secondary"] {
        padding: 0.06rem 0.3rem !important;
        font-size: 0.78rem !important;
        min-height: 1.5rem !important;
        height: 1.5rem !important;
        line-height: 1.0 !important;
        border-radius: 5px !important;
    }

    [data-testid="stHorizontalBlock"] {
        gap: 0.45rem !important;
        align-items: center;
    }

    /* Clean Single-Line Table Styling */
    .tbl-card {
        border: 1px solid rgba(255, 255, 255, 0.14);
        border-radius: 8px;
        padding: 6px 10px;
        background: rgba(255, 255, 255, 0.02);
        margin-bottom: 8px;
    }
    .tbl-cell {
        white-space: nowrap !important;
        overflow: hidden;
        text-overflow: ellipsis;
        font-size: 0.86rem !important;
        padding: 3px 0;
    }
    .tbl-hdr {
        white-space: nowrap !important;
        overflow: hidden;
        text-overflow: ellipsis;
        font-size: 0.84rem !important;
        font-weight: 700 !important;
        color: #5eead4;
        padding-bottom: 2px;
    }
</style>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# 3. LOGO & HEADER BANNER
# -----------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def get_logo_base64():
    for fname in ["logo.png", "logo.jpg", "logo.jpeg", "logo.webp"]:
        if os.path.exists(fname):
            with open(fname, "rb") as f:
                ext = fname.split(".")[-1]
                if ext == "jpg":
                    ext = "jpeg"
                return f"data:image/{ext};base64,{base64.b64encode(f.read()).decode()}"
    return ""

logo_src = get_logo_base64()
logo_html = (
    f'<img src="{logo_src}" alt="Logo" '
    f'style="width:72px;height:72px;border-radius:50%;object-fit:cover;background:transparent;flex-shrink:0;" />'
    if logo_src
    else '<div style="width:72px;height:72px;border-radius:50%;background:rgba(255,255,255,0.18);color:#ffffff;display:flex;align-items:center;justify-content:center;font-size:28px;font-weight:bold;flex-shrink:0;">🏥</div>'
)

st.markdown(f"""
<div class="top-banner">
    {logo_html}
    <div class="banner-text-box">
        <div class="banner-title">Sri Lakshmi Gayatri Medicals</div>
        <div class="banner-subtitle">Daily, Monthly Accounts &amp; Expenditure</div>
    </div>
</div>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# 4. SECRETS, AUTH & FAST BACKEND
# -----------------------------------------------------------------------------
APPS_SCRIPT_URL = st.secrets.get("APPS_SCRIPT_URL", "")
STAFF_NAMES = st.secrets.get("STAFF_NAMES", ["Eswara Rao", "Hemachandra", "Dinesh"])

_DEFAULT_STAFF_PIN_MAP = {
    "eswara rao": "2222",
    "hemachandra": "3333",
    "dinesh": "4444",
}
_secret_pin_map = st.secrets.get("STAFF_PINS", {})
STAFF_PIN_MAP = {k.strip().lower(): str(v).strip() for k, v in _DEFAULT_STAFF_PIN_MAP.items()}
if isinstance(_secret_pin_map, dict):
    for _k, _v in _secret_pin_map.items():
        if str(_k).strip() and str(_v).strip():
            STAFF_PIN_MAP[str(_k).strip().lower()] = str(_v).strip()

_raw_staff_pin = st.secrets.get("STAFF_PIN", ["2222", "3333", "4444", "5555"])
if isinstance(_raw_staff_pin, (list, tuple)):
    STAFF_PINS = [str(p).strip() for p in _raw_staff_pin if str(p).strip()]
else:
    STAFF_PINS = [p.strip() for p in str(_raw_staff_pin or "").split(",") if p.strip()]

OWNER_PIN = str(st.secrets.get("OWNER_PIN", "1111")).strip()
OWNER_NAME = str(st.secrets.get("OWNER_NAME", "Dr K.V.Ram Kumar")).strip()

@st.cache_data(ttl=120, show_spinner=False)
def _cached_get_all_data(url: str, cache_epoch: int):
    if not url:
        return {"status": "error", "message": "APPS_SCRIPT_URL not set in Streamlit Secrets."}
    try:
        resp = requests.post(url, json={"action": "get_all_data"}, timeout=10)
        return resp.json()
    except Exception as e:
        return {"status": "error", "message": f"Connection error: {str(e)}"}

def get_cache_epoch() -> int:
    return int(st.session_state.get("_cache_epoch", 0))

def bump_cache_epoch():
    st.session_state["_cache_epoch"] = get_cache_epoch() + 1
    _cached_get_all_data.clear()

def _get_effective_owner_pin() -> str:
    override_pin = str(st.session_state.get("runtime_owner_pin", "") or "").strip()
    return override_pin if override_pin else OWNER_PIN

def _is_valid_staff_pin(staff_name: str, entered_pin: str) -> bool:
    pin_clean = str(entered_pin or "").strip()
    if not pin_clean:
        return False
    name_key = str(staff_name or "").strip().lower()
    runtime_map = st.session_state.get("runtime_staff_pin_map", {})
    if isinstance(runtime_map, dict) and name_key in runtime_map:
        return pin_clean == str(runtime_map[name_key]).strip()
    if name_key in STAFF_PIN_MAP:
        return pin_clean == STAFF_PIN_MAP[name_key]
    return pin_clean in STAFF_PINS

def _is_strict_staff_session() -> bool:
    locked_staff = str(st.session_state.get("staff_locked_user", "") or "").strip()
    return bool(st.session_state.get("staff_session_locked", False) or locked_staff)

def render_login_gate():
    if st.session_state.get("auth_role") in ("staff", "owner"):
        return True

    _, mid_col, _ = st.columns([1.4, 1.2, 1.4])
    with mid_col:
        with st.container(border=True):
            st.markdown("### Staff & Owner Login")
            st.caption("Authorized Staff and Owner access only.")

            role_choice = st.selectbox("Login As", ["Staff", "Owner"], key="login_role_select")
            is_owner_role = role_choice == "Owner"
            name_label = "Owner Name" if is_owner_role else "Staff Name"
            placeholder_name = "-- Select Name --"
            if is_owner_role:
                name_options = [OWNER_NAME]
            else:
                name_options = [placeholder_name] + [n for n in STAFF_NAMES if n != placeholder_name]

            with st.form("login_gate_form", clear_on_submit=False):
                selected_person = st.selectbox(name_label, name_options, index=0, key="login_person_select")
                entered_pin = st.text_input("Enter PIN", type="password", placeholder="••••", key="login_pin_input")
                submitted = st.form_submit_button("Login", type="primary", use_container_width=True)

            if submitted:
                if not is_owner_role and selected_person == placeholder_name:
                    st.warning("Please select your name first.")
                    st.stop()
                pin_clean = str(entered_pin or "").strip()
                active_owner_pin = _get_effective_owner_pin()
                if is_owner_role:
                    if pin_clean == active_owner_pin and active_owner_pin:
                        st.session_state["auth_role"] = "owner"
                        st.session_state["auth_user"] = selected_person
                        st.session_state["staff_locked_user"] = None
                        st.session_state["staff_session_locked"] = False
                        st.session_state["owner_unlocked"] = True
                        st.rerun()
                    else:
                        st.error("Invalid Owner PIN.")
                else:
                    if _is_valid_staff_pin(selected_person, pin_clean):
                        st.session_state["auth_role"] = "staff"
                        st.session_state["auth_user"] = selected_person
                        st.session_state["staff_locked_user"] = selected_person
                        st.session_state["staff_session_locked"] = True
                        st.session_state["owner_unlocked"] = False
                        st.rerun()
                    else:
                        st.error("Invalid Staff PIN.")

            with st.expander("Forgot or Reset PIN", expanded=False):
                st.caption("Reset using Owner PIN. Update Secrets for permanent save.")
                reset_target_options = [f"Owner ({OWNER_NAME})"] + [n for n in STAFF_NAMES if n != placeholder_name]
                r_target = st.selectbox("Select Account", reset_target_options, key="reset_pin_target")
                r_col1, r_col2 = st.columns(2)
                with r_col1:
                    r_owner_pin = st.text_input("Owner PIN", type="password", placeholder="••••", key="reset_confirm_owner_pin")
                with r_col2:
                    r_new_pin = st.text_input("New PIN (4+ digits)", type="password", placeholder="••••", key="reset_new_pin_val")

                if st.button("Reset PIN", key="btn_do_reset_pin", use_container_width=True):
                    confirm_o = str(r_owner_pin or "").strip()
                    new_p = str(r_new_pin or "").strip()
                    if not confirm_o or confirm_o != _get_effective_owner_pin():
                        st.error("Please enter a valid Owner PIN.")
                    elif not new_p or len(new_p) < 4:
                        st.warning("Enter at least 4 digits for the new PIN.")
                    else:
                        if r_target.startswith("Owner"):
                            st.session_state["runtime_owner_pin"] = new_p
                            st.success(f'Owner PIN updated for session. Save OWNER_PIN = "{new_p}" in Secrets.')
                        else:
                            s_key = r_target.strip().lower()
                            rmap = dict(st.session_state.get("runtime_staff_pin_map", {}))
                            rmap[s_key] = new_p
                            st.session_state["runtime_staff_pin_map"] = rmap
                            st.success(f'PIN updated for {r_target}. Add "{r_target}" = "{new_p}" under [STAFF_PINS] in Secrets.')

    st.stop()

def get_staff_dropdown_config():
    locked_staff = str(st.session_state.get("staff_locked_user", "") or "").strip()
    logged_user = (locked_staff or str(st.session_state.get("auth_user", "") or "").strip())
    if _is_strict_staff_session() and logged_user:
        return [logged_user], 0, True
    is_owner = (st.session_state.get("auth_role") == "owner")
    opts = list(STAFF_NAMES)
    if is_owner and OWNER_NAME and OWNER_NAME not in opts:
        opts = [OWNER_NAME] + opts
    default_idx = opts.index(logged_user) if logged_user in opts else 0
    return opts, default_idx, False

def render_staff_selector(label: str, key: str):
    opts, idx, is_locked = get_staff_dropdown_config()
    if is_locked:
        st.text_input(label, value=opts[0], disabled=True, key=f"{key}_locked")
        return opts[0]
    return st.selectbox(label, opts, index=idx, key=key)

_HTTP_SESSION = requests.Session()

def call_backend(payload: dict):
    if not APPS_SCRIPT_URL:
        return {"status": "error", "message": "APPS_SCRIPT_URL not set in Streamlit Secrets."}
    enriched = dict(payload or {})
    action = enriched.get("action", "")

    if action == "get_all_data":
        return _cached_get_all_data(APPS_SCRIPT_URL, get_cache_epoch())

    locked_staff = str(st.session_state.get("staff_locked_user", "") or "").strip()
    auth_user = (locked_staff or str(st.session_state.get("auth_user", "") or "").strip())
    auth_role = str(st.session_state.get("auth_role", "") or "").strip()
    if _is_strict_staff_session() and locked_staff:
        enriched["staff_name"] = locked_staff
        if isinstance(enriched.get("data"), dict):
            enriched["data"]["staff_name"] = locked_staff
    if auth_user:
        enriched["logged_in_as"] = auth_user
        if not enriched.get("actor_name"):
            enriched["actor_name"] = auth_user
    if auth_role:
        enriched["logged_in_role"] = auth_role
        if not enriched.get("actor_role"):
            enriched["actor_role"] = auth_role
    if action == "delete_entry" and auth_user and not enriched.get("deleted_by"):
        enriched["deleted_by"] = auth_user

    try:
        resp = _HTTP_SESSION.post(APPS_SCRIPT_URL, json=enriched, timeout=10)
        res_json = resp.json()
        if res_json.get("status") == "success":
            bump_cache_epoch()
        return res_json
    except Exception as e:
        return {"status": "error", "message": f"Connection error: {str(e)}"}

def _widget_key(base_key: str) -> str:
    ver = int(st.session_state.get(f"_ver_{base_key}", 0))
    return f"{base_key}_v{ver}"

def reset_form_keys(keys_to_clear):
    for k in keys_to_clear:
        cur_ver = int(st.session_state.get(f"_ver_{k}", 0))
        cur_wkey = f"{k}_v{cur_ver}"
        for d_key in [cur_wkey, k]:
            if d_key in st.session_state:
                del st.session_state[d_key]
        st.session_state[f"_ver_{k}"] = cur_ver + 1

def amount_input(label: str, key: str, default_val: float = None, on_enter_callback=None) -> float:
    wkey = _widget_key(key)
    init_str = f"{default_val:.2f}" if (default_val is not None and default_val > 0) else ""
    raw_val = st.text_input(
        label,
        value=init_str,
        placeholder="0.00",
        key=wkey,
        on_change=on_enter_callback,
    )
    cleaned = str(raw_val).replace(",", "").strip()
    if not cleaned:
        return 0.0
    try:
        return max(0.0, float(cleaned))
    except ValueError:
        st.caption("Enter numbers only.")
        return 0.0

def format_ddmmyyyy(d_val) -> str:
    if not d_val:
        return ""
    s = str(d_val).strip()
    if len(s) >= 10 and s[4] == "-" and s[7] == "-":
        parts = s[:10].split("-")
        return f"{parts[2]}/{parts[1]}/{parts[0]}"
    return s

def to_iso_date(d_obj) -> str:
    if isinstance(d_obj, date):
        return d_obj.strftime("%Y-%m-%d")
    return str(d_obj)

def _extract_sheet_records(resp_dict: dict, candidate_keys: list):
    if not isinstance(resp_dict, dict):
        return []
    for k in candidate_keys:
        val = resp_dict.get(k)
        if isinstance(val, list):
            return val
    # Check case-insensitive or nested data container
    lower_map = {str(k).lower(): v for k, v in resp_dict.items()}
    for k in candidate_keys:
        val = lower_map.get(str(k).lower())
        if isinstance(val, list):
            return val
    nested = resp_dict.get("data")
    if isinstance(nested, dict):
        for k in candidate_keys:
            val = nested.get(k)
            if isinstance(val, list):
                return val
    return []

def safe_df(data_list, expected_cols):
    if not data_list:
        return pd.DataFrame(columns=expected_cols)
    df = pd.DataFrame(data_list)
    if df.empty:
        return pd.DataFrame(columns=expected_cols)
    df.columns = [str(c).strip() for c in df.columns]
    for col in expected_cols:
        if col not in df.columns:
            df[col] = 0.0 if any(k in col for k in ["amount", "cash", "phonepe", "paid", "balance", "closing", "total"]) else ""
    # Drop completely blank rows if any
    non_empty_mask = df.apply(lambda r: any(str(r[c]).strip() not in ("", "None", "nan") for c in df.columns), axis=1)
    df = df[non_empty_mask].reset_index(drop=True)
    return df

def to_num(df, cols):
    for c in cols:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c].astype(str).str.replace(",", "").str.strip(), errors="coerce").fillna(0.0)
    return df

def _extract_year_and_seq(raw_id: str, fallback_date_str: str = ""):
    s = str(raw_id or "").strip().upper()
    digits = "".join(ch for ch in s if ch.isdigit())
    yr_str = fallback_date_str[:4] if (len(fallback_date_str) >= 4 and fallback_date_str[:4].isdigit()) else ""
    if len(digits) >= 6 and digits[:4].isdigit() and 2000 <= int(digits[:4]) <= 2099 and len(digits) <= 10:
        return (int(digits[:4]), int(digits[4:]), True)
    if digits.isdigit():
        return (int(yr_str) if yr_str else date.today().year, int(digits), False)
    return (int(yr_str) if yr_str else date.today().year, 10**9, False)

def format_short_id(raw_id: str, prefix: str = "", date_str: str = "", idx_one_based: int = 1) -> str:
    s = str(raw_id or "").strip().upper()
    p = str(prefix).strip().upper()
    if not p and "-" in s:
        p = s.split("-", 1)[0].strip()
    digits = "".join(ch for ch in s if ch.isdigit())
    if len(digits) >= 6 and digits[:4].isdigit() and 2000 <= int(digits[:4]) <= 2099 and len(digits) <= 10:
        return f"{p}-{digits}" if p else s
    yr_str = date_str[:4] if (len(str(date_str)) >= 4 and str(date_str)[:4].isdigit()) else str(date.today().year)
    return f"{p}-{yr_str}{idx_one_based:02d}" if p else s

def generate_sequential_entry_id(prefix: str, df: pd.DataFrame, id_col: str = "entry_id", target_date_obj=None) -> str:
    yr = target_date_obj.year if isinstance(target_date_obj, date) else date.today().year
    p = str(prefix).strip().upper()
    max_seq = 0
    if df is not None and not df.empty and id_col in df.columns:
        for raw_id in df[id_col].dropna().astype(str):
            s = raw_id.strip().upper()
            yr_n, seq_n, is_yr_seq = _extract_year_and_seq(s)
            if s.startswith(f"{p}-") and is_yr_seq and yr_n == yr:
                max_seq = max(max_seq, seq_n)
    return f"{p}-{yr}{max_seq + 1:02d}"

def sort_sequential_df(df: pd.DataFrame, id_col: str = "entry_id", ascending: bool = True, prefix: str = "") -> pd.DataFrame:
    if df is None or df.empty:
        return df
    out = df.copy()
    def _sort_key(row):
        eid = str(row.get(id_col, "")).strip().upper()
        d_str = str(row.get("date", "")).strip()
        yr_n, seq_n, is_yr_seq = _extract_year_and_seq(eid, d_str)
        return (d_str, 0 if is_yr_seq else 1, yr_n, seq_n, eid)
    out["_seq_sort"] = out.apply(_sort_key, axis=1)
    return out.sort_values(by="_seq_sort", ascending=ascending).drop(columns=["_seq_sort"]).reset_index(drop=True)

def _update_row_in_sheet(sheet_name: str, raw_row: dict, updates: dict, id_col: str, add_action: str, target_id_for_sheet: str = ""):
    merged = dict(raw_row)
    merged.update(updates)
    old_real_id = str(raw_row.get(id_col, "")).strip()
    new_sheet_id = str(target_id_for_sheet or old_real_id).strip()
    if new_sheet_id:
        merged[id_col] = new_sheet_id
        merged["entry_id"] = new_sheet_id
        if id_col == "txn_id":
            merged["txn_id"] = new_sheet_id

    res_up = call_backend({
        "action": "update_entry",
        "sheet_name": sheet_name,
        "entry_id": old_real_id,
        "new_entry_id": new_sheet_id,
        "id_col": id_col,
        "change_details": merged.get("change_details", ""),
        "actor_name": merged.get("actor_name", ""),
        "actor_role": merged.get("actor_role", ""),
        "data": merged,
        **merged,
    })
    if res_up.get("status") == "success":
        return res_up

    res_del = call_backend({"action": "delete_entry", "sheet_name": sheet_name, "entry_id": old_real_id})
    if res_del.get("status") != "success":
        return res_del
    add_payload = {"action": add_action, **merged}
    if id_col == "txn_id":
        add_payload["txn_id"] = new_sheet_id
        add_payload["entry_id"] = new_sheet_id
    return call_backend(add_payload)

def render_editable_entries_table(
    tab_key: str,
    sheet_name: str,
    raw_df: pd.DataFrame,
    id_col: str,
    prefix: str,
    add_action: str,
    editable_fields: list,
    recalc_fn=None,
    display_cols_override=None,
):
    if raw_df is None or raw_df.empty:
        return

    disp_df = sort_sequential_df(raw_df, id_col, ascending=True, prefix="").copy()
    raw_sorted = disp_df.copy()

    if prefix and id_col in disp_df.columns:
        for _i in range(len(disp_df)):
            _d_s = str(disp_df.at[_i, "date"] if "date" in disp_df.columns else "")
            disp_df.at[_i, id_col] = format_short_id(disp_df.at[_i, id_col], prefix=prefix, date_str=_d_s, idx_one_based=_i + 1)

    if "balance_amount" in disp_df.columns:
        disp_df["balance_amount"] = disp_df["balance_amount"].apply(lambda x: max(0.0, float(x)))

    edit_state_key = f"editing_row_{tab_key}"
    editing_real_id = st.session_state.get(edit_state_key, None)

    default_hide = {"notes", "_seq_sort", "created_at", "updated_at", "actor_role", "txn_type"}
    if display_cols_override:
        base_cols = [c for c in display_cols_override if c in disp_df.columns]
    else:
        base_cols = [c for c in disp_df.columns if c not in default_hide]

    col_weights = []
    for c in base_cols:
        if c in (id_col, "date", "ip_num", "room_num", "bill_no", "admit_date", "discharge_date"):
            col_weights.append(1.2)
        elif c in ("staff_name", "patient_name", "distributor_name", "doctor_name", "category", "actor_name"):
            col_weights.append(1.3)
        else:
            col_weights.append(1.0)
    col_weights.append(0.85)

    with st.container():
        st.markdown("<div class='slgm-tbl-marker tbl-card'>", unsafe_allow_html=True)
        hdr_cols = st.columns(col_weights)
        for idx_c, c in enumerate(base_cols):
            hdr_cols[idx_c].markdown(f"<div class='tbl-hdr' title='{c}'>{c}</div>", unsafe_allow_html=True)
        hdr_cols[-1].markdown("<div class='tbl-hdr'>Actions</div>", unsafe_allow_html=True)
        st.markdown("<hr style='margin:2px 0 5px 0;opacity:0.25;'>", unsafe_allow_html=True)

        for r_idx in range(len(disp_df)):
            row_disp = disp_df.iloc[r_idx]
            row_raw = raw_sorted.iloc[r_idx].to_dict()
            real_id = str(row_raw.get(id_col, "")).strip()
            is_editing = (editing_real_id == real_id and real_id != "")

            row_cols = st.columns(col_weights)
            for idx_c, c in enumerate(base_cols):
                val = row_disp[c]
                if c in ("date", "admit_date", "discharge_date"):
                    val_str = format_ddmmyyyy(val)
                elif isinstance(val, (int, float)) and c not in (id_col, "ip_num", "room_num", "bill_no"):
                    val_str = f"₹{float(val):,.0f}" if float(val).is_integer() else f"₹{float(val):,.2f}"
                else:
                    val_str = str(val)
                row_cols[idx_c].markdown(f"<div class='tbl-cell' title='{val_str}'>{val_str}</div>", unsafe_allow_html=True)

            with row_cols[-1]:
                b1, b2 = st.columns(2)
                with b1:
                    if st.button("✏️", key=f"ed_btn_{tab_key}_{r_idx}_{real_id}", help="Edit"):
                        st.session_state[edit_state_key] = None if is_editing else real_id
                        st.rerun()
                with b2:
                    del_clicked = st.button("🗑️", key=f"dl_btn_{tab_key}_{r_idx}_{real_id}", help="Delete")

            if del_clicked:
                if not real_id:
                    st.warning("Entry ID missing.")
                else:
                    res_d = call_backend({"action": "delete_entry", "sheet_name": sheet_name, "entry_id": real_id})
                    if res_d.get("status") != "success" and str(row_disp[id_col]).strip() and str(row_disp[id_col]).strip() != real_id:
                        res_d = call_backend({"action": "delete_entry", "sheet_name": sheet_name, "entry_id": str(row_disp[id_col]).strip()})
                    if res_d.get("status") == "success":
                        if st.session_state.get(edit_state_key) == real_id:
                            st.session_state[edit_state_key] = None
                        st.toast("Entry deleted.")
                        st.rerun()
                    else:
                        st.error(res_d.get("message"))

            if is_editing:
                with st.container(border=True):
                    st.markdown(f"**Edit Entry: `{row_disp[id_col]}`**")
                    ed_cols = st.columns(min(4, max(2, len(editable_fields))))
                    updated_vals = {}
                    for f_i, f_spec in enumerate(editable_fields):
                        fname = f_spec["name"]
                        flabel = f_spec["label"]
                        ftype = f_spec.get("type", "text")
                        cur_val = row_raw.get(fname, "")
                        with ed_cols[f_i % len(ed_cols)]:
                            if ftype == "float":
                                cur_num = max(0.0, float(cur_val or 0.0))
                                init_ed_str = f"{cur_num:.2f}" if cur_num > 0 else ""
                                raw_ed_num = st.text_input(
                                    flabel,
                                    value=init_ed_str,
                                    placeholder="0.00",
                                    key=f"ed_inp_{tab_key}_{real_id}_{fname}",
                                )
                                cleaned_ed = str(raw_ed_num).replace(",", "").strip()
                                if not cleaned_ed:
                                    updated_vals[fname] = 0.0
                                else:
                                    try:
                                        updated_vals[fname] = max(0.0, float(cleaned_ed))
                                    except ValueError:
                                        updated_vals[fname] = cur_num
                            elif ftype == "select":
                                locked_staff = str(st.session_state.get("staff_locked_user", "") or "").strip()
                                if fname == "staff_name" and _is_strict_staff_session() and locked_staff:
                                    st.text_input(flabel, value=locked_staff, disabled=True, key=f"ed_inp_{tab_key}_{real_id}_{fname}_locked")
                                    updated_vals[fname] = locked_staff
                                else:
                                    opts = f_spec.get("options", [])
                                    if str(cur_val) and str(cur_val) not in opts:
                                        opts = [str(cur_val)] + list(opts)
                                    idx_opt = opts.index(str(cur_val)) if str(cur_val) in opts else 0
                                    updated_vals[fname] = st.selectbox(flabel, opts, index=idx_opt, key=f"ed_inp_{tab_key}_{real_id}_{fname}")
                            elif ftype == "date":
                                try:
                                    d_init = datetime.strptime(str(cur_val)[:10], "%Y-%m-%d").date()
                                except Exception:
                                    d_init = date.today()
                                d_picked = st.date_input(flabel, value=d_init, format="DD/MM/YYYY", key=f"ed_inp_{tab_key}_{real_id}_{fname}")
                                updated_vals[fname] = to_iso_date(d_picked)
                            else:
                                updated_vals[fname] = st.text_input(flabel, value=str(cur_val or ""), key=f"ed_inp_{tab_key}_{real_id}_{fname}")

                    c_sv2, c_cn2 = st.columns([2, 1])
                    with c_sv2:
                        save_box_clicked = st.button("Save Changes", type="primary", use_container_width=True, key=f"ed_box_sv_{tab_key}_{real_id}")
                    with c_cn2:
                        if st.button("Cancel", use_container_width=True, key=f"ed_box_cn_{tab_key}_{real_id}"):
                            st.session_state[edit_state_key] = None
                            st.rerun()

                    if save_box_clicked:
                        final_updates = dict(updated_vals)
                        if recalc_fn is not None:
                            final_updates = recalc_fn(row_raw, final_updates)
                        _diff_parts = []
                        for _k_d, _new_v_d in final_updates.items():
                            _old_v_d = row_raw.get(_k_d, "")
                            _os, _ns = str(_old_v_d).strip(), str(_new_v_d).strip()
                            try:
                                _of = float(str(_old_v_d).replace(",", "").strip())
                                _nf = float(str(_new_v_d).replace(",", "").strip())
                                if abs(_of - _nf) > 1e-6:
                                    _diff_parts.append(f"{_k_d}: {_of:g} -> {_nf:g}")
                                continue
                            except Exception:
                                pass
                            if _os != _ns:
                                _diff_parts.append(f"{_k_d}: '{_os}' -> '{_ns}'")
                        _change_summary = " | ".join(_diff_parts) if _diff_parts else "No field value changed"
                        _actor_u = str(st.session_state.get("staff_locked_user") or st.session_state.get("auth_user") or "").strip()
                        _role_u = "staff" if _is_strict_staff_session() else str(st.session_state.get("auth_role") or "").strip()
                        res_u = _update_row_in_sheet(
                            sheet_name,
                            row_raw,
                            {**final_updates, "change_details": _change_summary, "actor_name": _actor_u, "actor_role": _role_u},
                            id_col,
                            add_action,
                            target_id_for_sheet=str(row_disp[id_col]),
                        )
                        if res_u.get("status") == "success":
                            st.session_state[edit_state_key] = None
                            st.toast("Changes saved.")
                            st.rerun()
                        else:
                            st.error(res_u.get("message"))

        st.markdown("</div>", unsafe_allow_html=True)

def build_excel_bytes(sheets_dict, summary_rows=None):
    output = io.BytesIO()
    engine = None
    try:
        import openpyxl  # noqa: F401
        engine = "openpyxl"
    except Exception:
        try:
            import xlsxwriter  # noqa: F401
            engine = "xlsxwriter"
        except Exception:
            engine = None
    if not engine:
        return None
    with pd.ExcelWriter(output, engine=engine) as writer:
        if summary_rows:
            pd.DataFrame(summary_rows).to_excel(writer, sheet_name="Summary", index=False)
        for sname, df in sheets_dict.items():
            clean_name = str(sname)[:31]
            if df is None or df.empty:
                pd.DataFrame([{"Info": "No records found"}]).to_excel(writer, sheet_name=clean_name, index=False)
            else:
                drop_cols = [c for c in ["_dt", "Date_Sort"] if c in df.columns]
                df.drop(columns=drop_cols).to_excel(writer, sheet_name=clean_name, index=False)
    output.seek(0)
    return output.getvalue()

def append_grand_total_row(df: pd.DataFrame) -> pd.DataFrame:
    if df is None or df.empty:
        return df
    clean_df = df.drop(columns=[c for c in ["_dt", "Date_Sort"] if c in df.columns]).copy()
    num_cols = [
        c for c in clean_df.columns
        if pd.api.types.is_numeric_dtype(clean_df[c])
        and any(k in c.lower() for k in ["cash", "phonepe", "total", "amount", "paid", "balance", "handover", "retained", "expected", "actual", "opening"])
    ]
    if not num_cols:
        return clean_df
    total_row = {col: "" for col in clean_df.columns}
    total_row[clean_df.columns[0]] = "GRAND TOTAL"
    for col in num_cols:
        total_row[col] = round(float(pd.to_numeric(clean_df[col], errors="coerce").fillna(0.0).sum()), 2)
    return pd.concat([clean_df, pd.DataFrame([total_row])], ignore_index=True)

def render_report_downloads(prefix_key, filename_base, df, summary_rows=None):
    df_with_gt = append_grand_total_row(df) if (df is not None and not df.empty) else None
    csv_bytes = df_with_gt.to_csv(index=False).encode("utf-8-sig") if (df_with_gt is not None and not df_with_gt.empty) else "No records found\n".encode("utf-8-sig")
    xlsx_sheets = {filename_base[:28]: df_with_gt if df_with_gt is not None else df}
    xlsx_summary = list(summary_rows) if summary_rows else None
    if xlsx_summary:
        gt_sum = sum(float(r.get("Amount (₹)", 0.0)) for r in xlsx_summary if "Total" in str(r.get("Metric", "")) or "Grand" in str(r.get("Metric", "")))
        if gt_sum == 0.0:
            gt_sum = sum(float(r.get("Amount (₹)", 0.0)) for r in xlsx_summary)
        xlsx_summary.append({"Period": "Overall", "Metric": "GRAND TOTAL", "Amount (₹)": round(gt_sum, 2)})
    xlsx_bytes = build_excel_bytes(xlsx_sheets, summary_rows=xlsx_summary)
    if xlsx_bytes is not None:
        c1, c2 = st.columns(2)
        c1.download_button(
            label=f"Download Excel ({filename_base}.xlsx)",
            data=xlsx_bytes,
            file_name=f"{filename_base}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
            key=f"dl_xlsx_{prefix_key}",
        )
        c2.download_button(
            label=f"Download CSV ({filename_base}.csv)",
            data=csv_bytes,
            file_name=f"{filename_base}.csv",
            mime="text/csv",
            use_container_width=True,
            key=f"dl_csv_{prefix_key}",
        )
    else:
        st.download_button(
            label=f"Download CSV ({filename_base}.csv)",
            data=csv_bytes,
            file_name=f"{filename_base}.csv",
            mime="text/csv",
            use_container_width=True,
            key=f"dl_csv_{prefix_key}",
        )

def render_tab_daily_monthly_reports(tab_key, tab_label, df, selected_date_obj, mode="cash_upi"):
    if df is None or df.empty or "date" not in df.columns:
        return
    st.markdown("---")
    st.markdown(f"#### {tab_label} — Daily & Monthly Reports")

    rep_choice = st.radio(
        "Report View",
        ["Daily Report", "Monthly Report", "Daily & Monthly"],
        horizontal=True,
        key=f"tab_rep_choice_{tab_key}",
    )

    sel_iso = to_iso_date(selected_date_obj)
    sel_dd = format_ddmmyyyy(sel_iso)
    sel_ym = sel_iso[:7] if len(sel_iso) >= 7 else date.today().strftime("%Y-%m")

    def _sum(sub, col):
        if sub is None or sub.empty or col not in sub.columns:
            return 0.0
        return float(pd.to_numeric(sub[col], errors="coerce").fillna(0.0).sum())

    def _summary_rows(sub, title_lbl):
        if mode == "cash_upi":
            c_v = _sum(sub, "cash")
            p_v = _sum(sub, "phonepe")
            t_v = _sum(sub, "total") if (sub is not None and not sub.empty and "total" in sub.columns) else (c_v + p_v)
            return [
                {"Period": title_lbl, "Metric": "Cash Total", "Amount (₹)": round(c_v, 2)},
                {"Period": title_lbl, "Metric": "PhonePe Total", "Amount (₹)": round(p_v, 2)},
                {"Period": title_lbl, "Metric": "Grand Total", "Amount (₹)": round(t_v, 2)},
            ]
        elif mode == "ip":
            b_v = _sum(sub, "total_amount")
            c_v = _sum(sub, "cash_paid")
            p_v = _sum(sub, "phonepe_paid")
            t_v = _sum(sub, "total_paid") if (sub is not None and not sub.empty and "total_paid" in sub.columns) else (c_v + p_v)
            bal_v = max(0.0, b_v - t_v)
            return [
                {"Period": title_lbl, "Metric": "Total Bills", "Amount (₹)": round(b_v, 2)},
                {"Period": title_lbl, "Metric": "Total Paid", "Amount (₹)": round(t_v, 2)},
                {"Period": title_lbl, "Metric": "Paid Cash", "Amount (₹)": round(c_v, 2)},
                {"Period": title_lbl, "Metric": "Paid PhonePe", "Amount (₹)": round(p_v, 2)},
                {"Period": title_lbl, "Metric": "Balance", "Amount (₹)": round(bal_v, 2)},
            ]
        elif mode == "dist":
            s_v = _sum(sub, "stock_amount")
            c_v = _sum(sub, "paid_cash")
            p_v = _sum(sub, "paid_phonepe")
            t_v = _sum(sub, "total_paid") if (sub is not None and not sub.empty and "total_paid" in sub.columns) else (c_v + p_v)
            bal_v = max(0.0, s_v - t_v)
            return [
                {"Period": title_lbl, "Metric": "Stock Amount", "Amount (₹)": round(s_v, 2)},
                {"Period": title_lbl, "Metric": "Total Paid", "Amount (₹)": round(t_v, 2)},
                {"Period": title_lbl, "Metric": "Paid Cash", "Amount (₹)": round(c_v, 2)},
                {"Period": title_lbl, "Metric": "Paid PhonePe", "Amount (₹)": round(p_v, 2)},
                {"Period": title_lbl, "Metric": "Balance", "Amount (₹)": round(bal_v, 2)},
            ]
        elif mode == "exp":
            e_v = _sum(sub, "cash_amount")
            return [
                {"Period": title_lbl, "Metric": "Total Cash Expenditure", "Amount (₹)": round(e_v, 2)},
                {"Period": title_lbl, "Metric": "Entries Count", "Amount (₹)": len(sub) if sub is not None else 0},
            ]
        else:
            ho_v = _sum(sub, "handover_to_owner")
            rt_v = _sum(sub, "retained_in_counter")
            return [
                {"Period": title_lbl, "Metric": "Total Handover to Owner", "Amount (₹)": round(ho_v, 2)},
                {"Period": title_lbl, "Metric": "Total Retained in Counter", "Amount (₹)": round(rt_v, 2)},
            ]

    def _show_metrics(rows):
        m_map = {r["Metric"]: r["Amount (₹)"] for r in rows}
        if mode == "cash_upi":
            a, b, c = st.columns(3)
            a.metric("Cash Total", f"₹{m_map['Cash Total']:,.2f}")
            b.metric("PhonePe Total", f"₹{m_map['PhonePe Total']:,.2f}")
            c.metric("Grand Total", f"₹{m_map['Grand Total']:,.2f}")
        elif mode in ("ip", "dist"):
            a, b, c, d = st.columns(4)
            a.metric("Total Bills" if mode == "ip" else "Stock Amount", f"₹{m_map['Total Bills' if mode == 'ip' else 'Stock Amount']:,.2f}")
            b.metric("Total Paid", f"₹{m_map['Total Paid']:,.2f}", delta=f"Cash ₹{m_map['Paid Cash']:,.0f} | UPI ₹{m_map['Paid PhonePe']:,.0f}")
            c.metric("Paid Cash", f"₹{m_map['Paid Cash']:,.2f}")
            d.metric("Balance", f"₹{m_map['Balance']:,.2f}")
        elif mode == "exp":
            a, b = st.columns(2)
            a.metric("Total Cash Expenditure", f"₹{m_map['Total Cash Expenditure']:,.2f}")
            b.metric("Entries Count", f"{int(m_map['Entries Count'])}")
        else:
            a, b = st.columns(2)
            a.metric("Handover to Owner", f"₹{m_map['Total Handover to Owner']:,.2f}")
            b.metric("Retained in Counter", f"₹{m_map['Total Retained in Counter']:,.2f}")

    def _clean_sub_disp(sub_df):
        out = sub_df.drop(columns=[c for c in ["notes", "created_at", "updated_at", "actor_role", "txn_type"] if c in sub_df.columns]).copy()
        out["date"] = out["date"].apply(format_ddmmyyyy)
        for _id_c, _pfx in [("entry_id", ""), ("txn_id", "DIST")]:
            if _id_c in out.columns:
                out[_id_c] = [
                    format_short_id(v, prefix=_pfx, date_str=str(sub_df.iloc[k].get("date", "")), idx_one_based=k + 1)
                    for k, v in enumerate(out[_id_c])
                ]
        if "balance_amount" in out.columns:
            out["balance_amount"] = pd.to_numeric(out["balance_amount"], errors="coerce").fillna(0.0).clip(lower=0.0)
        return out

    if rep_choice in ("Daily Report", "Daily & Monthly"):
        d_sub = df[df["date"].astype(str).str.strip() == sel_iso].copy()
        st.markdown(f"**Daily Report — {sel_dd}**")
        if not d_sub.empty:
            st.dataframe(_clean_sub_disp(d_sub), use_container_width=True, hide_index=True)
        else:
            st.caption(f"No entries for {sel_dd}.")
        d_rows = _summary_rows(d_sub, f"Daily ({sel_dd})")
        _show_metrics(d_rows)
        render_report_downloads(f"{tab_key}_d_{sel_iso}", f"{tab_key}_Daily_{sel_dd.replace('/', '-')}", d_sub, d_rows)

    if rep_choice in ("Monthly Report", "Daily & Monthly"):
        m_sub = df[df["date"].astype(str).str.startswith(sel_ym)].copy()
        st.markdown(f"**Monthly Report — {sel_ym}**")
        if not m_sub.empty:
            st.dataframe(_clean_sub_disp(m_sub), use_container_width=True, hide_index=True)
        else:
            st.caption(f"No entries for {sel_ym}.")
        m_rows = _summary_rows(m_sub, f"Monthly ({sel_ym})")
        _show_metrics(m_rows)
        render_report_downloads(f"{tab_key}_m_{sel_ym}", f"{tab_key}_Monthly_{sel_ym}", m_sub, m_rows)

# -----------------------------------------------------------------------------
# 5. LOGIN & DATA LOAD
# -----------------------------------------------------------------------------
render_login_gate()

all_res = call_backend({"action": "get_all_data"})

if isinstance(all_res, dict) and all_res.get("status") == "success":
    df_op = safe_df(_extract_sheet_records(all_res, ["op_sales", "OP_Sales", "op_sale"]), ["entry_id", "date", "staff_name", "cash", "phonepe", "total", "notes"])
    df_dr = safe_df(_extract_sheet_records(all_res, ["dr_fees", "Dr_Fees", "dr_fee"]), ["entry_id", "date", "staff_name", "doctor_name", "cash", "phonepe", "total", "notes"])
    df_ip = safe_df(_extract_sheet_records(all_res, ["ip_sales", "IP_Sales", "ip_sale"]), ["entry_id", "date", "staff_name", "patient_name", "ip_num", "room_num", "admit_date", "discharge_date", "total_amount", "cash_paid", "phonepe_paid", "total_paid", "balance_amount", "notes"])
    df_dist = safe_df(_extract_sheet_records(all_res, ["dist_txns", "Distributor_Ledger", "dist_ledger"]), ["txn_id", "date", "staff_name", "distributor_name", "bill_no", "txn_type", "stock_amount", "paid_cash", "paid_phonepe", "total_paid", "balance_amount", "notes"])
    df_exp = safe_df(_extract_sheet_records(all_res, ["expenditures", "Expenditures", "expenditure"]), ["entry_id", "date", "staff_name", "category", "cash_amount", "notes"])
    df_handover = safe_df(_extract_sheet_records(all_res, ["handovers", "Owner_Handovers", "handover"]), ["entry_id", "date", "staff_name", "opening_cash", "total_cash_in", "total_phonepe_in", "total_cash_out", "expected_cash", "actual_cash", "handover_to_owner", "retained_in_counter", "notes"])
    df_audit = safe_df(_extract_sheet_records(all_res, ["audit_logs", "Audit_Logs"]), ["timestamp", "action", "sheet_name", "entry_id", "actor_name", "actor_role", "details"])
else:
    if isinstance(all_res, dict) and all_res.get("message"):
        st.caption(f"Sync notice: {all_res.get('message')}")
    df_op = safe_df([], ["entry_id", "date", "staff_name", "cash", "phonepe", "total", "notes"])
    df_dr = safe_df([], ["entry_id", "date", "staff_name", "doctor_name", "cash", "phonepe", "total", "notes"])
    df_ip = safe_df([], ["entry_id", "date", "staff_name", "patient_name", "ip_num", "room_num", "admit_date", "discharge_date", "total_amount", "cash_paid", "phonepe_paid", "total_paid", "balance_amount", "notes"])
    df_dist = safe_df([], ["txn_id", "date", "staff_name", "distributor_name", "bill_no", "txn_type", "stock_amount", "paid_cash", "paid_phonepe", "total_paid", "balance_amount", "notes"])
    df_exp = safe_df([], ["entry_id", "date", "staff_name", "category", "cash_amount", "notes"])
    df_handover = safe_df([], ["entry_id", "date", "staff_name", "opening_cash", "total_cash_in", "total_phonepe_in", "total_cash_out", "expected_cash", "actual_cash", "handover_to_owner", "retained_in_counter", "notes"])
    df_audit = safe_df([], ["timestamp", "action", "sheet_name", "entry_id", "actor_name", "actor_role", "details"])

df_op = to_num(df_op, ["cash", "phonepe", "total"])
df_dr = to_num(df_dr, ["cash", "phonepe", "total"])
df_ip = to_num(df_ip, ["total_amount", "cash_paid", "phonepe_paid", "total_paid", "balance_amount"])
df_dist = to_num(df_dist, ["stock_amount", "paid_cash", "paid_phonepe", "total_paid", "balance_amount"])
df_exp = to_num(df_exp, ["cash_amount"])
df_handover = to_num(df_handover, ["opening_cash", "total_cash_in", "total_phonepe_in", "total_cash_out", "expected_cash", "actual_cash", "handover_to_owner", "retained_in_counter"])

# -----------------------------------------------------------------------------
# 6. SINGLE-LINE CENTERED HORIZONTAL NAVIGATION DIRECTLY BELOW BANNER
# -----------------------------------------------------------------------------
TABS = [
    "1. Dr Fees",
    "2. OP Sale",
    "3. IP Sale",
    "4. Expendature",
    "5. Owner Handover",
    "6. Monthly Report",
    "7. Distributor Payments",
]

prev_selected_tab = st.session_state.get("_prev_selected_tab", None)
selected_tab = st.radio(
    "Select Section",
    TABS,
    horizontal=True,
    key="main_nav_tab_radio",
)
if prev_selected_tab == "6. Monthly Report" and selected_tab != "6. Monthly Report":
    st.session_state["owner_unlocked"] = False
st.session_state["_prev_selected_tab"] = selected_tab

_u_col, _l_col = st.columns([7, 1])
with _u_col:
    _disp_user = st.session_state.get("staff_locked_user") or st.session_state.get("auth_user", "")
    _disp_role = "STAFF" if _is_strict_staff_session() else str(st.session_state.get("auth_role", "")).upper()
    st.caption(f"User: **{_disp_user}** ({_disp_role})")
with _l_col:
    if st.button("Logout", key="btn_logout_top", use_container_width=True):
        st.session_state["auth_role"] = None
        st.session_state["auth_user"] = None
        st.session_state["staff_locked_user"] = None
        st.session_state["staff_session_locked"] = False
        st.session_state["owner_unlocked"] = False
        st.rerun()

st.markdown("<hr style='margin:4px 0 10px 0;opacity:0.2;'>", unsafe_allow_html=True)

EXPENSE_CATEGORY_OPTIONS = [
    "Select",
    "Distributor Payment",
    "Tea & Tiffin",
    "Covers & Stationery",
    "Cleaning & Maintenance",
    "Transport & Auto",
    "Electricity & Internet",
    "Advance & Other Expenses",
]

# =============================================================================
# TAB 1: 1. Dr Fees
# =============================================================================
if selected_tab == "1. Dr Fees":
    st.subheader("1. Dr Fees")

    def _submit_dr_fee():
        st.session_state["_trigger_save_dr"] = True

    c1, c2 = st.columns(2)
    with c1:
        dr_date = st.date_input("Date*", value=date.today(), format="DD/MM/YYYY", key="dr_date", on_change=reset_form_keys, args=(["dr_name", "dr_notes", "dr_cash", "dr_phonepe"],))
        dr_name = st.text_input("Doctor Name", placeholder="Dr. Ramesh", key=_widget_key("dr_name"))
    with c2:
        dr_staff = render_staff_selector("Staff Name", "dr_staff")
        dr_notes = st.text_input("Notes / OP Count", placeholder="25 Patients", key=_widget_key("dr_notes"))

    a1, a2, a3 = st.columns(3)
    with a1:
        dr_cash = amount_input("Cash (₹)", key="dr_cash", on_enter_callback=_submit_dr_fee)
    with a2:
        dr_phonepe = amount_input("PhonePe (₹)", key="dr_phonepe", on_enter_callback=_submit_dr_fee)
    dr_total = dr_cash + dr_phonepe
    with a3:
        st.metric("Total Paid", f"₹{dr_total:,.2f}")

    sel_iso = to_iso_date(dr_date)
    next_dr_id = generate_sequential_entry_id("DR", df_dr, "entry_id", dr_date)
    save_dr_clicked = st.button("Save Dr Fees", type="primary", use_container_width=True, key="btn_save_dr") or st.session_state.pop("_trigger_save_dr", False)

    if save_dr_clicked:
        if not dr_date:
            st.warning("Please select a date.")
        elif dr_total <= 0:
            st.warning("Enter Cash or PhonePe amount and press Enter.")
        else:
            res = call_backend({
                "action": "add_dr_fee",
                "entry_id": next_dr_id,
                "date": sel_iso,
                "staff_name": dr_staff,
                "doctor_name": dr_name,
                "cash": dr_cash,
                "phonepe": dr_phonepe,
                "total": dr_total,
                "notes": dr_notes,
            })
            if res.get("status") == "success":
                reset_form_keys(["dr_name", "dr_notes", "dr_cash", "dr_phonepe"])
                st.toast(f"Saved Dr Fees: ₹{dr_total:,.2f}")
                st.rerun()
            else:
                st.error(res.get("message"))

    if not df_dr.empty:
        st.markdown("#### Dr Fees Entries")
        render_editable_entries_table(
            tab_key="dr",
            sheet_name="Dr_Fees",
            raw_df=df_dr,
            id_col="entry_id",
            prefix="DR",
            add_action="add_dr_fee",
            display_cols_override=["entry_id", "date", "staff_name", "doctor_name", "cash", "phonepe", "total", "actor_name"],
            editable_fields=[
                {"name": "date", "label": "Date", "type": "date"},
                {"name": "staff_name", "label": "Staff", "type": "select", "options": STAFF_NAMES},
                {"name": "doctor_name", "label": "Doctor Name", "type": "text"},
                {"name": "cash", "label": "Cash (₹)", "type": "float"},
                {"name": "phonepe", "label": "PhonePe (₹)", "type": "float"},
                {"name": "notes", "label": "Notes", "type": "text"},
            ],
            recalc_fn=lambda orig, upd: {**upd, "total": float(upd.get("cash", 0.0)) + float(upd.get("phonepe", 0.0))},
        )
    render_tab_daily_monthly_reports("dr", "1. Dr Fees", df_dr, dr_date, mode="cash_upi")

# =============================================================================
# TAB 2: 2. OP Sale
# =============================================================================
elif selected_tab == "2. OP Sale":
    st.subheader("2. OP Sale")

    def _submit_op_sale():
        st.session_state["_trigger_save_op"] = True

    c1, c2 = st.columns(2)
    with c1:
        op_date = st.date_input("Date*", value=date.today(), format="DD/MM/YYYY", key="op_date", on_change=reset_form_keys, args=(["op_cash", "op_phonepe", "op_notes"],))
    with c2:
        op_staff = render_staff_selector("Staff Name", "op_staff")

    a1, a2, a3 = st.columns(3)
    with a1:
        op_cash = amount_input("Cash (₹)", key="op_cash", on_enter_callback=_submit_op_sale)
    with a2:
        op_phonepe = amount_input("PhonePe (₹)", key="op_phonepe", on_enter_callback=_submit_op_sale)
    op_total = op_cash + op_phonepe
    with a3:
        st.metric("Total Paid", f"₹{op_total:,.2f}")

    op_notes = st.text_input("Notes", placeholder="Morning & Evening OP Sales", key=_widget_key("op_notes"), on_change=_submit_op_sale)

    sel_iso = to_iso_date(op_date)
    next_op_id = generate_sequential_entry_id("OP", df_op, "entry_id", op_date)
    save_op_clicked = st.button("Save OP Sale", type="primary", use_container_width=True, key="btn_save_op") or st.session_state.pop("_trigger_save_op", False)

    if save_op_clicked:
        if not op_date:
            st.warning("Please select a date.")
        elif op_total <= 0:
            st.warning("Enter Cash or PhonePe amount and press Enter.")
        else:
            res = call_backend({
                "action": "add_op_sale",
                "entry_id": next_op_id,
                "date": sel_iso,
                "staff_name": op_staff,
                "cash": op_cash,
                "phonepe": op_phonepe,
                "total": op_total,
                "notes": op_notes,
            })
            if res.get("status") == "success":
                reset_form_keys(["op_cash", "op_phonepe", "op_notes"])
                st.toast(f"Saved OP Sale: ₹{op_total:,.2f}")
                st.rerun()
            else:
                st.error(res.get("message"))

    if not df_op.empty:
        st.markdown("#### OP Sale Entries")
        render_editable_entries_table(
            tab_key="op",
            sheet_name="OP_Sales",
            raw_df=df_op,
            id_col="entry_id",
            prefix="OP",
            add_action="add_op_sale",
            display_cols_override=["entry_id", "date", "staff_name", "cash", "phonepe", "total", "actor_name"],
            editable_fields=[
                {"name": "date", "label": "Date", "type": "date"},
                {"name": "staff_name", "label": "Staff", "type": "select", "options": STAFF_NAMES},
                {"name": "cash", "label": "Cash (₹)", "type": "float"},
                {"name": "phonepe", "label": "PhonePe (₹)", "type": "float"},
                {"name": "notes", "label": "Notes", "type": "text"},
            ],
            recalc_fn=lambda orig, upd: {**upd, "total": float(upd.get("cash", 0.0)) + float(upd.get("phonepe", 0.0))},
        )
    render_tab_daily_monthly_reports("op", "2. OP Sale", df_op, op_date, mode="cash_upi")

# =============================================================================
# TAB 3: 3. IP Sale
# =============================================================================
elif selected_tab == "3. IP Sale":
    st.subheader("3. IP Sale")

    def _submit_ip_sale():
        st.session_state["_trigger_save_ip"] = True

    patient_records = {}
    if not df_ip.empty:
        for _, r in df_ip.iterrows():
            p_id = str(r.get("ip_num", "")).strip()
            p_name = str(r.get("patient_name", "")).strip()
            if p_id or p_name:
                key_label = f"{p_id} — {p_name}" if p_id else p_name
                if key_label not in patient_records:
                    patient_records[key_label] = {
                        "patient_name": p_name,
                        "ip_num": p_id,
                        "room_num": str(r.get("room_num", "")).strip(),
                        "admit_date": str(r.get("admit_date", "")).strip(),
                    }

    patient_options = ["New Patient"] + sorted(list(patient_records.keys()))
    selected_patient_opt = st.selectbox("Select Patient", patient_options, key="ip_pat_select")
    is_existing_pat = selected_patient_opt != "New Patient"

    if is_existing_pat:
        sel_info = patient_records[selected_patient_opt]
        pat_hist = df_ip[
            (df_ip["ip_num"].astype(str).str.strip() == sel_info["ip_num"]) &
            (df_ip["patient_name"].astype(str).str.strip() == sel_info["patient_name"])
        ].sort_values(by="entry_id", ascending=False).copy()
        prev_pat_bill = float(pat_hist["total_amount"].sum())
        prev_pat_paid = float(pat_hist["total_paid"].sum())
        prev_pat_bal = max(0.0, prev_pat_bill - prev_pat_paid)

        st.markdown(f"#### Patient Ledger: **{sel_info['patient_name']}** (IP: `{sel_info['ip_num']}` | Room: `{sel_info['room_num']}`)")
        h1, h2, h3 = st.columns(3)
        h1.metric("Total Bill", f"₹{prev_pat_bill:,.2f}")
        h2.metric("Total Paid", f"₹{prev_pat_paid:,.2f}")
        h3.metric("Balance", f"₹{prev_pat_bal:,.2f}")

        disp_hist = pat_hist.drop(columns=[c for c in ["notes", "created_at", "updated_at", "actor_role"] if c in pat_hist.columns]).copy()
        disp_hist["date"] = disp_hist["date"].apply(format_ddmmyyyy)
        disp_hist["admit_date"] = disp_hist["admit_date"].apply(format_ddmmyyyy)
        disp_hist["discharge_date"] = disp_hist["discharge_date"].apply(format_ddmmyyyy)
        st.dataframe(disp_hist, use_container_width=True, hide_index=True)
        st.divider()

    c1, c2, c3 = st.columns(3)
    with c1:
        ip_entry_date = st.date_input("Entry Date*", value=date.today(), format="DD/MM/YYYY", key="ip_entry_date", on_change=reset_form_keys, args=(["ip_notes", "ip_total_bill", "ip_cash_paid", "ip_phonepe_paid"],))
        if is_existing_pat:
            patient_name = st.text_input("Patient Name*", value=patient_records[selected_patient_opt]["patient_name"], key=_widget_key("ip_p_name_ex"))
            ip_num = st.text_input("IP Number*", value=patient_records[selected_patient_opt]["ip_num"], key=_widget_key("ip_num_ex"))
        else:
            patient_name = st.text_input("Patient Name*", placeholder="K. Venkata Rao", key=_widget_key("ip_p_name_new"))
            ip_num = st.text_input("IP Number*", placeholder="IP-2026-104", key=_widget_key("ip_num_new"))

    with c2:
        ip_staff = render_staff_selector("Staff Name", "ip_staff")
        if is_existing_pat:
            room_num = st.text_input("Room Number", value=patient_records[selected_patient_opt]["room_num"], key=_widget_key("ip_room_ex"))
            try:
                adm_default = datetime.strptime(patient_records[selected_patient_opt]["admit_date"], "%Y-%m-%d").date()
            except Exception:
                adm_default = date.today()
            admit_date = st.date_input("Admit Date", value=adm_default, format="DD/MM/YYYY", key="admit_date_ex")
        else:
            room_num = st.text_input("Room Number", placeholder="Room 206", key=_widget_key("ip_room_new"))
            admit_date = st.date_input("Admit Date", value=date.today(), format="DD/MM/YYYY", key="admit_date_new")

    with c3:
        has_discharged = st.checkbox("Discharged", value=False, key="has_discharged")
        if has_discharged:
            d_obj = st.date_input("Discharge Date", value=date.today(), format="DD/MM/YYYY", key="discharge_date")
            discharge_date = to_iso_date(d_obj)
        else:
            discharge_date = "Admitted"
        ip_notes = st.text_input("Notes", placeholder="Medicine Bill", key=_widget_key("ip_notes"))

    p1, p2, p3, p4 = st.columns(4)
    with p1:
        ip_total_bill = amount_input("Bill Amount (₹)", key="ip_total_bill", on_enter_callback=_submit_ip_sale)
    with p2:
        ip_cash_paid = amount_input("Cash (₹)", key="ip_cash_paid", on_enter_callback=_submit_ip_sale)
    with p3:
        ip_phonepe_paid = amount_input("PhonePe (₹)", key="ip_phonepe_paid", on_enter_callback=_submit_ip_sale)
    ip_total_paid = ip_cash_paid + ip_phonepe_paid
    ip_balance = max(0.0, ip_total_bill - ip_total_paid)
    with p4:
        st.metric("Total Paid", f"₹{ip_total_paid:,.2f}", delta=f"Bal ₹{ip_balance:,.0f}")

    next_ip_id = generate_sequential_entry_id("IP", df_ip, "entry_id", ip_entry_date)
    save_ip_clicked = st.button("Save IP Sale", type="primary", use_container_width=True, key="btn_save_ip") or st.session_state.pop("_trigger_save_ip", False)

    if save_ip_clicked:
        if not ip_entry_date:
            st.warning("Please select an entry date.")
        elif not patient_name.strip() or not ip_num.strip():
            st.warning("Enter Patient Name and IP Number.")
        else:
            res = call_backend({
                "action": "add_ip_sale",
                "entry_id": next_ip_id,
                "date": to_iso_date(ip_entry_date),
                "staff_name": ip_staff,
                "patient_name": patient_name.strip(),
                "ip_num": ip_num.strip(),
                "room_num": room_num.strip(),
                "admit_date": to_iso_date(admit_date),
                "discharge_date": discharge_date,
                "total_amount": ip_total_bill,
                "cash_paid": ip_cash_paid,
                "phonepe_paid": ip_phonepe_paid,
                "total_paid": ip_total_paid,
                "balance_amount": ip_balance,
                "notes": ip_notes,
            })
            if res.get("status") == "success":
                reset_form_keys(["ip_notes", "ip_total_bill", "ip_cash_paid", "ip_phonepe_paid", "ip_p_name_new", "ip_num_new", "ip_room_new"])
                st.toast(f"Saved IP Sale: {patient_name}")
                st.rerun()
            else:
                st.error(res.get("message"))

    if not df_ip.empty:
        st.markdown("#### All IP Patient Bills & Balances")
        def _recalc_ip(orig, upd):
            bill = float(upd.get("total_amount", 0.0))
            cp = float(upd.get("cash_paid", 0.0))
            pp = float(upd.get("phonepe_paid", 0.0))
            tp = cp + pp
            return {**upd, "total_paid": tp, "balance_amount": max(0.0, bill - tp)}

        render_editable_entries_table(
            tab_key="ip",
            sheet_name="IP_Sales",
            raw_df=df_ip,
            id_col="entry_id",
            prefix="IP",
            add_action="add_ip_sale",
            display_cols_override=["entry_id", "date", "staff_name", "patient_name", "ip_num", "room_num", "total_amount", "cash_paid", "phonepe_paid", "total_paid", "balance_amount"],
            editable_fields=[
                {"name": "date", "label": "Date", "type": "date"},
                {"name": "staff_name", "label": "Staff", "type": "select", "options": STAFF_NAMES},
                {"name": "patient_name", "label": "Patient Name", "type": "text"},
                {"name": "ip_num", "label": "IP No", "type": "text"},
                {"name": "room_num", "label": "Room No", "type": "text"},
                {"name": "total_amount", "label": "Bill (₹)", "type": "float"},
                {"name": "cash_paid", "label": "Cash (₹)", "type": "float"},
                {"name": "phonepe_paid", "label": "PhonePe (₹)", "type": "float"},
                {"name": "notes", "label": "Notes", "type": "text"},
            ],
            recalc_fn=_recalc_ip,
        )
    render_tab_daily_monthly_reports("ip", "3. IP Sale", df_ip, ip_entry_date, mode="ip")

# =============================================================================
# TAB 4: 4. Expendature
# =============================================================================
elif selected_tab == "4. Expendature":
    st.subheader("4. Expendature")

    def _submit_exp():
        st.session_state["_trigger_save_exp"] = True

    c1, c2 = st.columns(2)
    with c1:
        exp_date = st.date_input("Date*", value=date.today(), format="DD/MM/YYYY", key="exp_date", on_change=reset_form_keys, args=(["exp_cash_amt", "exp_notes"],))
        exp_category = st.selectbox("Expense Category", EXPENSE_CATEGORY_OPTIONS, index=0, key=_widget_key("exp_cat_select"))
    with c2:
        exp_staff = render_staff_selector("Staff Name", "exp_staff")
        exp_cash_amt = amount_input("Cash Expenditure (₹)*", key="exp_cash_amt", on_enter_callback=_submit_exp)

    exp_notes = st.text_input("Description*", placeholder="Expense details", key=_widget_key("exp_notes"), on_change=_submit_exp)

    sel_iso = to_iso_date(exp_date)
    next_exp_id = generate_sequential_entry_id("EXP", df_exp, "entry_id", exp_date)
    save_exp_clicked = st.button("Save Cash Expenditure", type="primary", use_container_width=True, key="btn_save_exp") or st.session_state.pop("_trigger_save_exp", False)

    if save_exp_clicked:
        if not exp_date:
            st.warning("Please select a date.")
        elif exp_category == "Select":
            st.warning("Please select an Expense Category.")
        elif exp_cash_amt <= 0:
            st.warning("Enter Cash amount and press Enter.")
        else:
            res = call_backend({
                "action": "add_expenditure",
                "entry_id": next_exp_id,
                "date": sel_iso,
                "staff_name": exp_staff,
                "category": exp_category,
                "cash_amount": exp_cash_amt,
                "notes": exp_notes,
            })
            if res.get("status") == "success":
                reset_form_keys(["exp_cash_amt", "exp_notes", "exp_cat_select"])
                st.toast(f"Saved Expenditure: ₹{exp_cash_amt:,.2f}")
                st.rerun()
            else:
                st.error(res.get("message"))

    if not df_exp.empty:
        st.markdown("#### Cash Expenditure Entries")
        render_editable_entries_table(
            tab_key="exp",
            sheet_name="Expenditures",
            raw_df=df_exp,
            id_col="entry_id",
            prefix="EXP",
            add_action="add_expenditure",
            display_cols_override=["entry_id", "date", "staff_name", "category", "cash_amount", "actor_name"],
            editable_fields=[
                {"name": "date", "label": "Date", "type": "date"},
                {"name": "staff_name", "label": "Staff", "type": "select", "options": STAFF_NAMES},
                {"name": "category", "label": "Category", "type": "select", "options": [x for x in EXPENSE_CATEGORY_OPTIONS if x != "Select"]},
                {"name": "cash_amount", "label": "Cash Amount (₹)", "type": "float"},
                {"name": "notes", "label": "Notes", "type": "text"},
            ],
            recalc_fn=None,
        )
    render_tab_daily_monthly_reports("exp", "4. Expendature", df_exp, exp_date, mode="exp")

# =============================================================================
# TAB 5: 5. Owner Handover
# =============================================================================
elif selected_tab == "5. Owner Handover":
    st.subheader("5. Owner Handover")

    def _submit_ho():
        st.session_state["_trigger_save_ho"] = True

    c1, c2 = st.columns(2)
    with c1:
        ho_date = st.date_input("Date*", value=date.today(), format="DD/MM/YYYY", key="ho_date", on_change=reset_form_keys, args=(["ho_open", "ho_actual", "ho_amt", "ho_notes"],))
    with c2:
        ho_staff = render_staff_selector("Staff Name", "ho_staff")

    sel_d_str = to_iso_date(ho_date)
    sel_ddmmyyyy = format_ddmmyyyy(sel_d_str)

    suggested_open = 0.0
    if not df_handover.empty and "retained_in_counter" in df_handover.columns:
        prev_rows = df_handover[df_handover["date"].astype(str) < sel_d_str].sort_values(by="date", ascending=False)
        if not prev_rows.empty:
            suggested_open = float(prev_rows.iloc[0]["retained_in_counter"])

    op_c = float(df_op[df_op["date"].astype(str) == sel_d_str]["cash"].sum()) if not df_op.empty else 0.0
    op_p = float(df_op[df_op["date"].astype(str) == sel_d_str]["phonepe"].sum()) if not df_op.empty else 0.0

    dr_c = float(df_dr[df_dr["date"].astype(str) == sel_d_str]["cash"].sum()) if not df_dr.empty else 0.0
    dr_p = float(df_dr[df_dr["date"].astype(str) == sel_d_str]["phonepe"].sum()) if not df_dr.empty else 0.0

    ip_c = float(df_ip[df_ip["date"].astype(str) == sel_d_str]["cash_paid"].sum()) if not df_ip.empty else 0.0
    ip_p = float(df_ip[df_ip["date"].astype(str) == sel_d_str]["phonepe_paid"].sum()) if not df_ip.empty else 0.0

    exp_c = float(df_exp[df_exp["date"].astype(str) == sel_d_str]["cash_amount"].sum()) if not df_exp.empty else 0.0

    total_cash_in = op_c + dr_c + ip_c
    total_phonepe_in = op_p + dr_p + ip_p
    total_cash_out = exp_c

    s1, s2, s3, s4 = st.columns(4)
    s1.metric("Dr Fees (Cash / UPI)", f"₹{dr_c:,.0f} / ₹{dr_p:,.0f}")
    s2.metric("OP Sale (Cash / UPI)", f"₹{op_c:,.0f} / ₹{op_p:,.0f}")
    s3.metric("IP Sale (Cash / UPI)", f"₹{ip_c:,.0f} / ₹{ip_p:,.0f}")
    s4.metric("Cash Expenditure", f"₹{total_cash_out:,.0f}")

    st.divider()
    col_l, col_r = st.columns(2)
    with col_l:
        opening_cash = amount_input("Opening Counter Cash (₹)", key="ho_open", default_val=suggested_open, on_enter_callback=_submit_ho)
        expected_cash = opening_cash + total_cash_in - total_cash_out
        st.info(f"**Expected Cash:** ₹{expected_cash:,.2f}")
        actual_cash = amount_input("Actual Counter Cash (₹)", key="ho_actual", default_val=max(0.0, expected_cash), on_enter_callback=_submit_ho)

    with col_r:
        handover_amt = amount_input("Handover to Owner (₹)", key="ho_amt", default_val=max(0.0, actual_cash), on_enter_callback=_submit_ho)
        retained_cash = actual_cash - handover_amt
        st.success(f"**Retained in Counter:** ₹{retained_cash:,.2f}")
        ho_notes = st.text_input("Notes", placeholder="Handover notes", key=_widget_key("ho_notes"), on_change=_submit_ho)

    cash_diff = actual_cash - expected_cash
    if cash_diff < 0:
        st.error(f"Shortage: ₹{cash_diff:,.2f}")
    elif cash_diff > 0:
        st.warning(f"Excess: +₹{cash_diff:,.2f}")
    else:
        st.success("Cash Tally Matched.")

    next_ho_id = generate_sequential_entry_id("HO", df_handover, "entry_id", ho_date)
    save_ho_clicked = st.button("Save Owner Handover", type="primary", use_container_width=True, key="btn_save_ho") or st.session_state.pop("_trigger_save_ho", False)

    if save_ho_clicked:
        res = call_backend({
            "action": "add_handover",
            "entry_id": next_ho_id,
            "date": sel_d_str,
            "staff_name": ho_staff,
            "opening_cash": opening_cash,
            "total_cash_in": total_cash_in,
            "total_phonepe_in": total_phonepe_in,
            "total_cash_out": total_cash_out,
            "expected_cash": expected_cash,
            "actual_cash": actual_cash,
            "handover_to_owner": handover_amt,
            "retained_in_counter": retained_cash,
            "notes": ho_notes,
        })
        if res.get("status") == "success":
            st.toast("Owner Handover saved.")
            st.rerun()
        else:
            st.error(res.get("message"))

    st.markdown("### WhatsApp Daily Report")
    wa_msg = f"""*SRI LAKSHMI GAYATRI MEDICALS ({sel_ddmmyyyy})*
Staff: {ho_staff}
==================================
Opening Cash: ₹{opening_cash:,.0f}

COLLECTIONS (Cash | PhonePe):
• Dr Fees: ₹{dr_c:,.0f} | ₹{dr_p:,.0f}
• OP Sale: ₹{op_c:,.0f} | ₹{op_p:,.0f}
• IP Sale: ₹{ip_c:,.0f} | ₹{ip_p:,.0f}
• Total In: Cash ₹{total_cash_in:,.0f} | PhonePe ₹{total_phonepe_in:,.0f}

OUTFLOWS:
• Expenditure (Cash): ₹{exp_c:,.0f}
==================================
Expected Cash: ₹{expected_cash:,.0f}
Actual Cash: ₹{actual_cash:,.0f}
Handover to Owner: ₹{handover_amt:,.0f}
Next Day Counter Cash: ₹{retained_cash:,.0f}"""

    _copy_b64 = base64.b64encode(wa_msg.encode("utf-8")).decode("utf-8")
    _dl_b64 = base64.b64encode(wa_msg.encode("utf-8")).decode("utf-8")
    _dl_fname = f"WhatsApp_Report_{sel_ddmmyyyy.replace('/', '-')}.txt"
    _escaped_pre = (
        wa_msg.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )

    st.components.v1.html(
        f"""
        <div id="waCardWrap" style="
            background:#18181b; border:1px solid rgba(255,255,255,0.14); border-radius:10px;
            padding:12px 14px 16px 14px; font-family:ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,monospace; color:#f4f4f5;">
            <div style="display:flex; align-items:center; justify-content:space-between; margin-bottom:8px; padding-bottom:6px; border-bottom:1px solid rgba(255,255,255,0.1);">
                <span style="font-size:12px; font-weight:700; color:#99f6e4;">WhatsApp Report Card</span>
                <div style="display:flex; align-items:center; gap:6px;">
                    <button id="waCopyBtn" onclick="copyWaCard()" title="Copy" style="
                        width:30px; height:30px; border-radius:6px; border:1px solid rgba(255,255,255,0.18);
                        background:#27272a; color:#ffffff; font-size:14px; cursor:pointer;">📋</button>
                    <a href="data:text/plain;base64,{_dl_b64}" download="{_dl_fname}" title="Download" style="
                        display:inline-flex; align-items:center; justify-content:center;
                        width:30px; height:30px; border-radius:6px; border:1px solid rgba(255,255,255,0.18);
                        background:#27272a; color:#ffffff; font-size:14px; text-decoration:none;">⬇</a>
                </div>
            </div>
            <pre style="margin:0; white-space:pre-wrap; font-size:13.5px; line-height:1.45; color:#f4f4f5;">{_escaped_pre}</pre>
        </div>
        <script>
        function getWaText() {{
            const raw = atob("{_copy_b64}");
            const bytes = Uint8Array.from(raw, c => c.charCodeAt(0));
            return new TextDecoder().decode(bytes);
        }}
        function copyWaCard() {{
            const text = getWaText();
            const btn = document.getElementById("waCopyBtn");
            if (navigator.clipboard && navigator.clipboard.writeText) {{
                navigator.clipboard.writeText(text).then(() => {{
                    btn.textContent = "✓";
                    setTimeout(() => {{ btn.textContent = "📋"; }}, 1200);
                }}).catch(() => {{}});
            }}
        }}
        function resizeWaFrame() {{
            const wrap = document.getElementById("waCardWrap");
            if (wrap && window.frameElement) {{
                window.frameElement.style.height = (wrap.scrollHeight + 16) + "px";
            }}
        }}
        window.addEventListener("load", resizeWaFrame);
        setTimeout(resizeWaFrame, 80);
        </script>
        """,
        height=440,
    )

    if not df_handover.empty:
        st.markdown("#### Owner Handover Entries")
        def _recalc_ho(orig, upd):
            act = float(upd.get("actual_cash", 0.0))
            ho_a = float(upd.get("handover_to_owner", 0.0))
            return {**upd, "retained_in_counter": act - ho_a}

        render_editable_entries_table(
            tab_key="ho",
            sheet_name="Owner_Handovers",
            raw_df=df_handover,
            id_col="entry_id",
            prefix="HO",
            add_action="add_handover",
            display_cols_override=["entry_id", "date", "staff_name", "opening_cash", "total_cash_in", "total_cash_out", "actual_cash", "handover_to_owner", "retained_in_counter"],
            editable_fields=[
                {"name": "date", "label": "Date", "type": "date"},
                {"name": "staff_name", "label": "Staff", "type": "select", "options": STAFF_NAMES},
                {"name": "actual_cash", "label": "Actual Cash (₹)", "type": "float"},
                {"name": "handover_to_owner", "label": "Handover (₹)", "type": "float"},
                {"name": "notes", "label": "Notes", "type": "text"},
            ],
            recalc_fn=_recalc_ho,
        )
    render_tab_daily_monthly_reports("handover", "5. Owner Handover", df_handover, ho_date, mode="handover")

# =============================================================================
# TAB 6: 6. Monthly Report
# =============================================================================
elif selected_tab == "6. Monthly Report":
    if not st.session_state.get("owner_unlocked", False):
        st.warning("Monthly Report is restricted to Owner. Enter Owner PIN to view:")
        with st.form("tab6_owner_pin_form"):
            o_pin = st.text_input("Owner PIN", type="password", placeholder="••••")
            o_sub = st.form_submit_button("Unlock Monthly Report", type="primary")
        if o_sub:
            if str(o_pin or "").strip() == _get_effective_owner_pin() and _get_effective_owner_pin():
                st.session_state["owner_unlocked"] = True
                if not _is_strict_staff_session():
                    st.session_state["auth_role"] = "owner"
                st.rerun()
            else:
                st.error("Invalid Owner PIN.")
        st.stop()

    rc1, rc2 = st.columns([5, 1])
    with rc1:
        st.subheader("6. Monthly Report")
    with rc2:
        if st.button("Refresh Data", use_container_width=True):
            bump_cache_epoch()
            st.rerun()

    all_dates = []
    for dframe in [df_op, df_dr, df_ip, df_dist, df_exp, df_handover]:
        if not dframe.empty and "date" in dframe.columns:
            all_dates.extend(dframe["date"].dropna().astype(str).tolist())

    current_ym = date.today().strftime("%Y-%m")
    parsed_months = set([current_ym])
    for d_str in all_dates:
        if len(d_str) >= 7:
            parsed_months.add(d_str[:7])

    month_options = ["All Time"] + sorted(list(parsed_months), reverse=True)
    sel_month = st.selectbox("Select Month", month_options, index=1 if len(month_options) > 1 else 0)

    def filter_by_month(df):
        if df.empty or "date" not in df.columns or sel_month == "All Time":
            return df
        return df[df["date"].astype(str).str.startswith(sel_month)]

    f_op = filter_by_month(df_op)
    f_dr = filter_by_month(df_dr)
    f_ip = filter_by_month(df_ip)
    f_dist = filter_by_month(df_dist)
    f_exp = filter_by_month(df_exp)
    f_ho = filter_by_month(df_handover)

    tot_op_c, tot_op_p = f_op["cash"].sum(), f_op["phonepe"].sum()
    tot_dr_c, tot_dr_p = f_dr["cash"].sum(), f_dr["phonepe"].sum()
    tot_ip_c, tot_ip_p = f_ip["cash_paid"].sum(), f_ip["phonepe_paid"].sum()
    tot_ip_bal = f_ip["balance_amount"].apply(lambda x: max(0.0, float(x))).sum()

    tot_dist_stock = f_dist["stock_amount"].sum()
    tot_dist_c, tot_dist_p = f_dist["paid_cash"].sum(), f_dist["paid_phonepe"].sum()
    tot_dist_bal = max(0.0, tot_dist_stock - (tot_dist_c + tot_dist_p))

    tot_exp_c = f_exp["cash_amount"].sum()
    tot_ho_owner = f_ho["handover_to_owner"].sum()

    grand_cash_in = tot_op_c + tot_dr_c + tot_ip_c
    grand_phonepe_in = tot_op_p + tot_dr_p + tot_ip_p
    grand_total_in = grand_cash_in + grand_phonepe_in

    st.markdown(f"### Summary — {sel_month}")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Income (Dr+OP+IP)", f"₹{grand_total_in:,.0f}", delta=f"Cash ₹{grand_cash_in:,.0f} | UPI ₹{grand_phonepe_in:,.0f}")
    m2.metric("Distributor Paid", f"₹{(tot_dist_c + tot_dist_p):,.0f}", delta=f"Balance ₹{tot_dist_bal:,.0f}", delta_color="inverse")
    m3.metric("Cash Expenditure", f"₹{tot_exp_c:,.0f}")
    m4.metric("Owner Handover", f"₹{tot_ho_owner:,.0f}")

    breakdown_df = pd.DataFrame([
        {"Category": "Dr Fees", "Cash (₹)": tot_dr_c, "PhonePe (₹)": tot_dr_p, "Total Paid (₹)": tot_dr_c + tot_dr_p, "Balance (₹)": 0.0},
        {"Category": "OP Sale", "Cash (₹)": tot_op_c, "PhonePe (₹)": tot_op_p, "Total Paid (₹)": tot_op_c + tot_op_p, "Balance (₹)": 0.0},
        {"Category": "IP Sale", "Cash (₹)": tot_ip_c, "PhonePe (₹)": tot_ip_p, "Total Paid (₹)": tot_ip_c + tot_ip_p, "Balance (₹)": tot_ip_bal},
        {"Category": "Distributor Payments", "Cash (₹)": tot_dist_c, "PhonePe (₹)": tot_dist_p, "Total Paid (₹)": tot_dist_c + tot_dist_p, "Balance (₹)": tot_dist_bal},
        {"Category": "Expenditure (Cash)", "Cash (₹)": tot_exp_c, "PhonePe (₹)": 0.0, "Total Paid (₹)": tot_exp_c, "Balance (₹)": 0.0},
        {
            "Category": "GRAND TOTAL",
            "Cash (₹)": tot_dr_c + tot_op_c + tot_ip_c + tot_dist_c + tot_exp_c,
            "PhonePe (₹)": tot_dr_p + tot_op_p + tot_ip_p + tot_dist_p,
            "Total Paid (₹)": (tot_dr_c + tot_dr_p) + (tot_op_c + tot_op_p) + (tot_ip_c + tot_ip_p) + (tot_dist_c + tot_dist_p) + tot_exp_c,
            "Balance (₹)": tot_ip_bal + tot_dist_bal,
        },
    ])
    st.dataframe(breakdown_df, use_container_width=True, hide_index=True)

    chart_df = pd.DataFrame({
        "Section": ["Dr Fees", "OP Sale", "IP Sale", "Distributor Paid", "Expenditure"],
        "Cash": [tot_dr_c, tot_op_c, tot_ip_c, tot_dist_c, tot_exp_c],
        "PhonePe": [tot_dr_p, tot_op_p, tot_ip_p, tot_dist_p, 0.0],
    })
    fig = px.bar(chart_df, x="Section", y=["Cash", "PhonePe"], barmode="group", title=f"{sel_month} — Cash vs PhonePe")
    st.plotly_chart(fig, use_container_width=True)

    st.divider()
    st.markdown("### All Transactions")
    unified_rows = []
    for _, r in f_dr.iterrows():
        unified_rows.append({"Date_Sort": r["date"], "Date": format_ddmmyyyy(r["date"]), "ID": r.get("entry_id", ""), "Section": "Dr Fees", "Details": f"{r.get('doctor_name', '')} {r.get('notes', '')}".strip(), "Cash (₹)": r["cash"], "PhonePe (₹)": r["phonepe"], "Total Paid (₹)": r["total"], "Balance (₹)": 0.0, "Staff": r.get("staff_name", "")})
    for _, r in f_op.iterrows():
        unified_rows.append({"Date_Sort": r["date"], "Date": format_ddmmyyyy(r["date"]), "ID": r.get("entry_id", ""), "Section": "OP Sale", "Details": r.get("notes", "OP Sale"), "Cash (₹)": r["cash"], "PhonePe (₹)": r["phonepe"], "Total Paid (₹)": r["total"], "Balance (₹)": 0.0, "Staff": r.get("staff_name", "")})
    for _, r in f_ip.iterrows():
        unified_rows.append({"Date_Sort": r["date"], "Date": format_ddmmyyyy(r["date"]), "ID": r.get("entry_id", ""), "Section": "IP Sale", "Details": f"{r.get('patient_name', '')} ({r.get('ip_num', '')} | Room {r.get('room_num', '')})", "Cash (₹)": r["cash_paid"], "PhonePe (₹)": r["phonepe_paid"], "Total Paid (₹)": r["total_paid"], "Balance (₹)": max(0.0, float(r["balance_amount"])), "Staff": r.get("staff_name", "")})
    for _, r in f_dist.iterrows():
        unified_rows.append({"Date_Sort": r["date"], "Date": format_ddmmyyyy(r["date"]), "ID": r.get("txn_id", ""), "Section": "Distributor", "Details": f"{r.get('distributor_name', '')} (Bill {r.get('bill_no', '')} | Stock ₹{r['stock_amount']:,.0f})", "Cash (₹)": r["paid_cash"], "PhonePe (₹)": r["paid_phonepe"], "Total Paid (₹)": r["total_paid"], "Balance (₹)": max(0.0, float(r["balance_amount"])), "Staff": r.get("staff_name", "")})
    for _, r in f_exp.iterrows():
        unified_rows.append({"Date_Sort": r["date"], "Date": format_ddmmyyyy(r["date"]), "ID": r.get("entry_id", ""), "Section": "Expendature", "Details": f"{r.get('category', '')} - {r.get('notes', '')}", "Cash (₹)": r["cash_amount"], "PhonePe (₹)": 0.0, "Total Paid (₹)": r["cash_amount"], "Balance (₹)": 0.0, "Staff": r.get("staff_name", "")})
    for _, r in f_ho.iterrows():
        unified_rows.append({"Date_Sort": r["date"], "Date": format_ddmmyyyy(r["date"]), "ID": r.get("entry_id", ""), "Section": "Owner Handover", "Details": f"Handover ₹{r['handover_to_owner']:,.0f} | Counter ₹{r['retained_in_counter']:,.0f}", "Cash (₹)": r["handover_to_owner"], "PhonePe (₹)": 0.0, "Total Paid (₹)": r["handover_to_owner"], "Balance (₹)": 0.0, "Staff": r.get("staff_name", "")})

    if unified_rows:
        df_unified = pd.DataFrame(unified_rows)
        def _u_key(r):
            yr_n, seq_n, is_yr_seq = _extract_year_and_seq(r.get("ID", ""), r.get("Date_Sort", ""))
            return (str(r.get("Date_Sort", "")), 0 if is_yr_seq else 1, yr_n, seq_n, str(r.get("ID", "")))
        df_unified["_uk"] = df_unified.apply(_u_key, axis=1)
        df_unified = df_unified.sort_values(by="_uk", ascending=True).drop(columns=["Date_Sort", "_uk"]).reset_index(drop=True)
        if "ID" in df_unified.columns:
            df_unified["ID"] = [format_short_id(v, date_str="", idx_one_based=k + 1) for k, v in enumerate(df_unified["ID"])]
        st.dataframe(df_unified, use_container_width=True, hide_index=True)

        render_report_downloads(f"overall_{sel_month}", f"SLGM_Report_{sel_month}", df_unified, summary_rows=breakdown_df.to_dict("records"))
        full_wb = build_excel_bytes(
            {
                "1_Dr_Fees": append_grand_total_row(f_dr),
                "2_OP_Sale": append_grand_total_row(f_op),
                "3_IP_Sale": append_grand_total_row(f_ip),
                "4_Expendature": append_grand_total_row(f_exp),
                "5_Handover": append_grand_total_row(f_ho),
                "7_Distributor": append_grand_total_row(f_dist),
            },
            summary_rows=breakdown_df.to_dict("records"),
        )
        if full_wb is not None:
            st.download_button(
                label=f"Download All Sheets Workbook ({sel_month}.xlsx)",
                data=full_wb,
                file_name=f"SLGM_All_Sheets_{sel_month}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
                key=f"dl_full_wb_{sel_month}",
            )
    else:
        st.info("No transactions recorded for this period.")

    st.divider()
    st.subheader("Audit Log")
    if df_audit is not None and not df_audit.empty:
        aud_disp = df_audit.copy()
        if sel_month != "All Time" and "timestamp" in aud_disp.columns:
            aud_m = aud_disp[aud_disp["timestamp"].astype(str).str.startswith(sel_month)]
            if not aud_m.empty:
                aud_disp = aud_m
        aud_disp = aud_disp.iloc[::-1].reset_index(drop=True)
        st.dataframe(aud_disp, use_container_width=True, hide_index=True)
    else:
        st.info("No audit logs recorded yet.")

# =============================================================================
# TAB 7: 7. Distributor Payments
# =============================================================================
elif selected_tab == "7. Distributor Payments":
    st.subheader("7. Distributor Payments")

    def _submit_dist():
        st.session_state["_trigger_save_dist"] = True

    if "custom_distributors" not in st.session_state:
        st.session_state["custom_distributors"] = []

    sheet_dists = sorted(df_dist["distributor_name"].dropna().astype(str).unique().tolist()) if not df_dist.empty else []
    all_dists = sorted(list(set([d.strip().upper() for d in (sheet_dists + st.session_state["custom_distributors"]) if d.strip()])))

    dist_options = ["+ New Distributor"] + all_dists
    selected_dist = st.selectbox("Distributor Name*", dist_options, index=1 if len(all_dists) > 0 else 0, key="dist_select_box")

    if selected_dist == "+ New Distributor":
        dist_name = st.text_input("New Distributor Name*", placeholder="APOLLO PHARMA", key=_widget_key("new_dist_inline")).strip().upper()
    else:
        dist_name = selected_dist

    if dist_name and not df_dist.empty:
        d_hist = df_dist[df_dist["distributor_name"].astype(str).str.upper() == dist_name].sort_values(by="txn_id", ascending=False).copy()
        if not d_hist.empty:
            prev_dist_stock = float(d_hist["stock_amount"].sum())
            prev_dist_paid = float(d_hist["total_paid"].sum())
            prev_dist_bal = max(0.0, prev_dist_stock - prev_dist_paid)

            st.markdown(f"#### {dist_name} — Ledger")
            dh1, dh2, dh3 = st.columns(3)
            dh1.metric("Total Stock", f"₹{prev_dist_stock:,.2f}")
            dh2.metric("Total Paid", f"₹{prev_dist_paid:,.2f}")
            dh3.metric("Pending Balance", f"₹{prev_dist_bal:,.2f}")

            disp_d_hist = sort_sequential_df(d_hist, "txn_id", ascending=True, prefix="DIST").drop(columns=[c for c in ["notes", "created_at", "updated_at", "actor_role", "txn_type"] if c in d_hist.columns]).copy()
            disp_d_hist["date"] = disp_d_hist["date"].apply(format_ddmmyyyy)
            disp_d_hist["balance_amount"] = disp_d_hist["balance_amount"].apply(lambda x: max(0.0, float(x)))
            st.dataframe(disp_d_hist, use_container_width=True, hide_index=True)
            st.divider()

    c1, c2, c3 = st.columns(3)
    with c1:
        d_date = st.date_input("Date*", value=date.today(), format="DD/MM/YYYY", key="d_date", on_change=reset_form_keys, args=(["d_bill", "d_stock", "d_notes", "d_cash", "d_phonepe"],))
        d_staff = render_staff_selector("Staff Name", "d_staff")
    with c2:
        bill_no = st.text_input("Bill Number", placeholder="INV-2045", key=_widget_key("d_bill"))
        stock_amt = amount_input("Stock Amount (₹)", key="d_stock", on_enter_callback=_submit_dist)
        d_notes = st.text_input("Notes", placeholder="New Stock", key=_widget_key("d_notes"))
    with c3:
        paid_cash = amount_input("Cash (₹)", key="d_cash", on_enter_callback=_submit_dist)
        paid_phonepe = amount_input("PhonePe (₹)", key="d_phonepe", on_enter_callback=_submit_dist)

    total_paid_now = paid_cash + paid_phonepe
    bal_now = max(0.0, stock_amt - total_paid_now)

    m1, m2, m3 = st.columns(3)
    m1.metric("Stock Amount", f"₹{stock_amt:,.2f}")
    m2.metric("Total Paid", f"₹{total_paid_now:,.2f}")
    m3.metric("Bill Balance", f"₹{bal_now:,.2f}")

    next_dist_id = generate_sequential_entry_id("DIST", df_dist, "txn_id", d_date)
    save_dist_clicked = st.button("Save Distributor Payment", type="primary", use_container_width=True, key="btn_save_dist") or st.session_state.pop("_trigger_save_dist", False)

    if save_dist_clicked:
        if not d_date:
            st.warning("Please select a date.")
        elif not dist_name:
            st.warning("Enter Distributor Name.")
        elif stock_amt <= 0 and total_paid_now <= 0:
            st.warning("Enter Stock or Paid amount and press Enter.")
        else:
            if dist_name not in st.session_state["custom_distributors"]:
                st.session_state["custom_distributors"].append(dist_name)
            res = call_backend({
                "action": "add_dist_txn",
                "txn_id": next_dist_id,
                "entry_id": next_dist_id,
                "date": to_iso_date(d_date),
                "staff_name": d_staff,
                "distributor_name": dist_name,
                "bill_no": bill_no,
                "txn_type": "Stock & Payment",
                "stock_amount": stock_amt,
                "paid_cash": paid_cash,
                "paid_phonepe": paid_phonepe,
                "total_paid": total_paid_now,
                "balance_amount": bal_now,
                "notes": d_notes,
            })
            if res.get("status") == "success":
                reset_form_keys(["d_bill", "d_stock", "d_notes", "d_cash", "d_phonepe", "new_dist_inline"])
                st.toast(f"Saved Distributor Entry: {dist_name}")
                st.rerun()
            else:
                st.error(res.get("message"))

    st.divider()
    st.subheader("Distributor Summary")
    if df_dist.empty:
        st.info("No distributor entries yet.")
    else:
        summary_df = df_dist.groupby("distributor_name", as_index=False).agg(
            Stock_Amount=("stock_amount", "sum"),
            Paid_Cash=("paid_cash", "sum"),
            Paid_PhonePe=("paid_phonepe", "sum"),
            Paid_Amount=("total_paid", "sum"),
        )
        summary_df["Balance_Amount"] = (summary_df["Stock_Amount"] - summary_df["Paid_Amount"]).clip(lower=0.0)

        k1, k2, k3 = st.columns(3)
        k1.metric("Total Stock", f"₹{summary_df['Stock_Amount'].sum():,.2f}")
        k2.metric("Total Paid", f"₹{summary_df['Paid_Amount'].sum():,.2f}")
        k3.metric("Total Balance", f"₹{summary_df['Balance_Amount'].sum():,.2f}")

        st.dataframe(
            summary_df.rename(columns={
                "distributor_name": "Distributor Name",
                "Stock_Amount": "Stock (₹)",
                "Paid_Cash": "Cash (₹)",
                "Paid_PhonePe": "PhonePe (₹)",
                "Paid_Amount": "Total Paid (₹)",
                "Balance_Amount": "Balance (₹)",
            }),
            use_container_width=True,
            hide_index=True,
        )

        st.markdown("#### Distributor Transactions")
        def _recalc_dist(orig, upd):
            stk = float(upd.get("stock_amount", 0.0))
            pc = float(upd.get("paid_cash", 0.0))
            pp = float(upd.get("paid_phonepe", 0.0))
            tp = pc + pp
            return {**upd, "total_paid": tp, "balance_amount": max(0.0, stk - tp)}

        render_editable_entries_table(
            tab_key="dist",
            sheet_name="Distributor_Ledger",
            raw_df=df_dist,
            id_col="txn_id",
            prefix="DIST",
            add_action="add_dist_txn",
            display_cols_override=["txn_id", "date", "staff_name", "distributor_name", "bill_no", "stock_amount", "paid_cash", "paid_phonepe", "total_paid", "balance_amount"],
            editable_fields=[
                {"name": "date", "label": "Date", "type": "date"},
                {"name": "staff_name", "label": "Staff", "type": "select", "options": STAFF_NAMES},
                {"name": "distributor_name", "label": "Distributor", "type": "text"},
                {"name": "bill_no", "label": "Bill No", "type": "text"},
                {"name": "stock_amount", "label": "Stock (₹)", "type": "float"},
                {"name": "paid_cash", "label": "Cash (₹)", "type": "float"},
                {"name": "paid_phonepe", "label": "PhonePe (₹)", "type": "float"},
                {"name": "notes", "label": "Notes", "type": "text"},
            ],
            recalc_fn=_recalc_dist,
        )
    render_tab_daily_monthly_reports("dist", "7. Distributor Payments", df_dist, d_date, mode="dist")
