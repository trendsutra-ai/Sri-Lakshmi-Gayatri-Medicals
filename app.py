import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import base64
import io
import os
from datetime import date, datetime
from google import genai

# -----------------------------------------------------------------------------
# 1. PAGE CONFIG
# -----------------------------------------------------------------------------
from PIL import Image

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
    initial_sidebar_state="collapsed"
)

# -----------------------------------------------------------------------------
# 2. CUSTOM CSS (Larger Letters, Centered Tabs Below Banner, Clean UI)
# -----------------------------------------------------------------------------
st.markdown("""
<style>
    /* కుడి వైపు పైన Share, Star, Edit/Pencil ఐకాన్లు తొలగించి 3-dots (System/Light/Dark) మాత్రమే ఉంచడం */
    [data-testid="stToolbarActions"],
    [data-testid="stDecoration"],
    .stDeployButton,
    button[kind="header"] {
        display: none !important;
    }
    #MainMenu {
        visibility: visible !important;
    }

    /* Streamlit టాప్ హెడర్ కింద బ్యానర్ కట్ అవ్వకుండా సరైన పై ఖాళీ */
    header[data-testid="stHeader"] {
        background: transparent !important;
    }
    .block-container {
        padding-top: 2.6rem !important;
        padding-bottom: 2rem !important;
    }

    /* Banner Styling */
    .top-banner {
        background: linear-gradient(135deg, #0d9488 0%, #115e59 100%);
        padding: 1.25rem 1.75rem;
        border-radius: 14px;
        color: white;
        margin-top: 0rem;
        margin-bottom: 1rem;
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: center;
        gap: 18px;
        box-shadow: 0 5px 16px rgba(13, 148, 136, 0.28);
        text-align: center;
        overflow: visible;
    }
    .banner-text-box {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        min-width: 0;
        max-width: 100%;
    }
    .banner-title {
        margin: 0;
        color: #ffffff;
        font-size: clamp(1.9rem, 3.6vw, 3.1rem);
        font-weight: 800;
        white-space: normal;
        word-break: break-word;
        line-height: 1.2;
        letter-spacing: 0.4px;
    }
    .banner-subtitle {
        margin: 6px 0 0 0;
        color: #e0f2fe;
        font-size: clamp(1.15rem, 1.8vw, 1.45rem);
        font-weight: 600;
        letter-spacing: 0.4px;
    }

    /* Larger, crisp letters across UI (both English & Telugu) */
    html, body, [class*="st-"], .stMarkdown, .stMarkdown p, .stMarkdown li,
    label, .stTextInput label, .stSelectbox label, .stDateInput label, .stRadio label,
    .stCheckbox label, .stAlert, .stCaption, [data-testid="stCaptionContainer"] {
        font-size: 1.04rem !important;
        line-height: 1.5 !important;
    }
    input, textarea, select, [data-testid="stDataFrame"], [data-testid="stTable"], code, pre {
        font-size: 1.06rem !important;
    }
    h1, .stMarkdown h1 {
        font-size: 1.7rem !important;
        font-weight: 800 !important;
    }
    h2, .stMarkdown h2 {
        font-size: 1.45rem !important;
        font-weight: 800 !important;
    }
    h3, .stMarkdown h3, [data-testid="stSubheader"] {
        font-size: 1.28rem !important;
        font-weight: 700 !important;
    }
    h4, .stMarkdown h4 {
        font-size: 1.12rem !important;
        font-weight: 700 !important;
    }
    [data-testid="stMetricLabel"] {
        font-size: 1.02rem !important;
        font-weight: 600 !important;
    }
    [data-testid="stMetricValue"] {
        font-size: 1.5rem !important;
        font-weight: 800 !important;
    }

    /* "విభాగాన్ని ఎంచుకోండి :" + 7 Tabs Radio Group Centered Below Banner */
    [data-testid="stRadio"] {
        display: flex !important;
        flex-direction: column !important;
        align-items: center !important;
        justify-content: center !important;
        width: 100% !important;
    }
    [data-testid="stRadio"] > label {
        display: block !important;
        width: 100% !important;
        text-align: center !important;
        font-size: 1.12rem !important;
        font-weight: 700 !important;
        margin-bottom: 8px !important;
    }
    div[role="radiogroup"] {
        display: flex !important;
        flex-wrap: wrap !important;
        justify-content: center !important;
        align-items: center !important;
        margin: 0 auto !important;
        width: fit-content !important;
        max-width: 100% !important;
        gap: 10px !important;
        background-color: rgba(13, 148, 136, 0.08) !important;
        padding: 12px 16px !important;
        border-radius: 12px !important;
        border: 1px solid rgba(13, 148, 136, 0.25) !important;
    }
    div[role="radiogroup"] label {
        padding: 6px 12px !important;
        border-radius: 8px !important;
        font-weight: 700 !important;
        font-size: 1.02rem !important;
    }

    /* Placeholder (0.00 watermark) */
    input::placeholder {
        opacity: 0.5 !important;
        font-style: italic;
    }

    /* Buttons & Download Buttons */
    .stButton>button, .stDownloadButton>button {
        border-radius: 8px;
        font-weight: 700;
        padding: 0.55rem 1rem;
        font-size: 1.04rem !important;
    }
    button[kind="secondary"] {
        padding: 0.16rem 0.48rem !important;
        font-size: 0.84rem !important;
        min-height: 1.75rem !important;
        line-height: 1.05 !important;
        margin-top: 0px !important;
        margin-bottom: 0px !important;
    }
    [data-testid="stHorizontalBlock"] {
        gap: 0.45rem !important;
    }
</style>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# 3. LOGO & TOP-ALIGNED LARGE HEADER BANNER
# -----------------------------------------------------------------------------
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
    f'style="width:94px;height:94px;border-radius:50%;object-fit:cover;background:transparent;padding:0;flex-shrink:0;" />'
    if logo_src
    else '<div style="width:94px;height:94px;border-radius:50%;background:rgba(255,255,255,0.18);color:#ffffff;display:flex;align-items:center;justify-content:center;font-size:36px;font-weight:bold;flex-shrink:0;">🏥</div>'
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
# 4. SECRETS, DATE & AMOUNT HELPERS
# -----------------------------------------------------------------------------
APPS_SCRIPT_URL = st.secrets.get("APPS_SCRIPT_URL", "")
GEMINI_KEYS = st.secrets.get("GEMINI_KEYS", [])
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

    st.markdown("### 🔐 లాగిన్ / Staff & Owner Login Gate")
    st.info("ఈ యాప్ మా స్టాఫ్ మరియు ఓనర్ కోసం మాత్రమే. దయచేసి మీ రోల్ మరియు PIN ఎంటర్ చేయండి.")

    role_choice = st.selectbox(
        "లాగిన్ రకం / Login As",
        ["Staff (సిబ్బంది)", "Owner (ఓనర్)"],
        key="login_role_select",
    )

    is_owner_role = role_choice.startswith("Owner")
    name_label = "ఓనర్ పేరు / Owner Name" if is_owner_role else "సిబ్బంది పేరు / Staff Name"
    placeholder_name = "-- Select Name --"
    if is_owner_role:
        name_options = [OWNER_NAME]
    else:
        name_options = [placeholder_name] + [n for n in STAFF_NAMES if n != placeholder_name]

    with st.form("login_gate_form", clear_on_submit=False):
        selected_person = st.selectbox(name_label, name_options, index=0, key="login_person_select")
        entered_pin = st.text_input("PIN ఎంటర్ చేయండి / Enter PIN", type="password", placeholder="••••", key="login_pin_input")
        submitted = st.form_submit_button("🔓 లాగిన్ అవ్వండి / Login", type="primary", use_container_width=True)

    if submitted:
        if not is_owner_role and selected_person == placeholder_name:
            st.warning("⚠️ దయచేసి ముందుగా మీ పేరు ఎంచుకోండి / Please select your name first.")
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
                st.error("❌ తప్పు Owner PIN! దయచేసి సరైన Owner PIN ఎంటర్ చేయండి.")
        else:
            if _is_valid_staff_pin(selected_person, pin_clean):
                st.session_state["auth_role"] = "staff"
                st.session_state["auth_user"] = selected_person
                st.session_state["staff_locked_user"] = selected_person
                st.session_state["staff_session_locked"] = True
                st.session_state["owner_unlocked"] = False
                st.rerun()
            else:
                st.error("❌ తప్పు Staff PIN! ఈ సిబ్బందికి కేటాయించిన సరైన PIN ఎంటర్ చేయండి.")

    st.write("")
    with st.expander("🔑 PIN మర్చిపోయారా? / Forgot or Reset PIN", expanded=False):
        st.caption(
            "స్టాఫ్ PIN మర్చిపోతే, Owner PIN ద్వారా ఇక్కడే కొత్త PIN సెట్ చేయవచ్చు. "
            "శాశ్వతంగా సేవ్ అవ్వడానికి Streamlit **Settings > Secrets** లో కూడా అప్‌డేట్ చేయండి."
        )
        reset_target_options = [f"Owner ({OWNER_NAME})"] + [n for n in STAFF_NAMES if n != placeholder_name]
        r_col1, r_col2, r_col3 = st.columns(3)
        with r_col1:
            r_target = st.selectbox("ఎవరి PIN రీసెట్ చేయాలి?", reset_target_options, key="reset_pin_target")
        with r_col2:
            r_owner_pin = st.text_input("Owner PIN (నిర్ధారణ కోసం)", type="password", placeholder="••••", key="reset_confirm_owner_pin")
        with r_col3:
            r_new_pin = st.text_input("కొత్త 4-అంకెల PIN", type="password", placeholder="••••", key="reset_new_pin_val")

        if st.button("🔄 PIN రీసెట్ చేయండి / Reset PIN", key="btn_do_reset_pin", use_container_width=True):
            confirm_o = str(r_owner_pin or "").strip()
            new_p = str(r_new_pin or "").strip()
            if not confirm_o or confirm_o != _get_effective_owner_pin():
                st.error("❌ సరైన Owner PIN ఎంటర్ చేయండి.")
            elif not new_p or len(new_p) < 4:
                st.warning("⚠️ కనీసం 4 అంకెల కొత్త PIN ఎంటర్ చేయండి.")
            else:
                if r_target.startswith("Owner"):
                    st.session_state["runtime_owner_pin"] = new_p
                    st.success(f"✅ Owner PIN రీసెట్ అయింది! Secrets లో `OWNER_PIN = \"{new_p}\"` గా కూడా సేవ్ చేయండి.")
                else:
                    s_key = r_target.strip().lower()
                    rmap = dict(st.session_state.get("runtime_staff_pin_map", {}))
                    rmap[s_key] = new_p
                    st.session_state["runtime_staff_pin_map"] = rmap
                    st.success(
                        f"✅ **{r_target}** కొత్త PIN సెట్ అయింది! "
                        f"Secrets లో `[STAFF_PINS]` కింద `\"{r_target}\" = \"{new_p}\"` అని కూడా చేర్చండి."
                    )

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

def call_backend(payload: dict):
    if not APPS_SCRIPT_URL:
        return {"status": "error", "message": "APPS_SCRIPT_URL సెట్ చేయబడలేదు (Streamlit Secrets చెక్ చేయండి)."}
    enriched = dict(payload or {})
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
    if enriched.get("action") == "delete_entry" and auth_user and not enriched.get("deleted_by"):
        enriched["deleted_by"] = auth_user
    try:
        resp = requests.post(APPS_SCRIPT_URL, json=enriched, timeout=25)
        return resp.json()
    except Exception as e:
        return {"status": "error", "message": f"కనెక్షన్ ఎర్రర్: {str(e)}"}

def ask_gemini_ai(prompt_text: str):
    valid_keys = [str(k).strip() for k in GEMINI_KEYS if str(k).strip() and "YOUR_" not in str(k)]
    if not valid_keys:
        return "⚠️ Streamlit Secrets లో సరైన GEMINI_KEYS ఇవ్వబడలేదు. దయచేసి Google AI Studio నుండి పొందిన సరైన API Key ని Secrets లో చేర్చండి."
    last_err = ""
    for key in valid_keys:
        try:
            client = genai.Client(api_key=key)
            res = None
            model_err = ""
            for m_name in ["gemini-3.5-flash-lite", "gemini-2.5-flash-lite", "gemini-2.5-flash"]:
                try:
                    res = client.models.generate_content(
                        model=m_name,
                        contents=prompt_text
                    )
                    if res and getattr(res, "text", None):
                        break
                except Exception as me:
                    model_err = str(me)
                    res = None
            if not res or not getattr(res, "text", None):
                raise RuntimeError(model_err or "Empty AI response")
            return res.text
        except Exception as e:
            last_err = str(e)
            continue
    return f"⚠️ AI రిపోర్ట్ విఫలమైంది (API Key చెక్ చేయండి): {last_err}"

def _widget_key(base_key: str) -> str:
    ver = int(st.session_state.get(f"_ver_{base_key}", 0))
    return f"{base_key}_v{ver}"

def reset_form_keys(keys_to_clear):
    for k in keys_to_clear:
        st.session_state[f"_ver_{k}"] = int(st.session_state.get(f"_ver_{k}", 0)) + 1
        cur_wkey = f"{k}_v{int(st.session_state.get(f'_ver_{k}', 0)) - 1}"
        if cur_wkey in st.session_state:
            del st.session_state[cur_wkey]
        if k in st.session_state:
            del st.session_state[k]

def amount_input(label: str, key: str, default_val: float = None) -> float:
    """0.00 లైట్ వాటర్‌మార్క్‌తో సులభంగా అమౌంట్ టైప్ చేసే బాక్స్ (0.00 Watermark Box)"""
    wkey = _widget_key(key)
    init_str = f"{default_val:.2f}" if (default_val is not None and default_val > 0) else ""
    raw_val = st.text_input(label, value=init_str, placeholder="0.00", key=wkey)
    cleaned = str(raw_val).replace(",", "").strip()
    if not cleaned:
        return 0.0
    try:
        num = float(cleaned)
        return max(0.0, num)
    except ValueError:
        st.caption("⚠️ దయచేసి అంకెలు (Numbers) మాత్రమే టైప్ చేయండి / Please type numbers only.")
        return 0.0

def format_ddmmyyyy(d_val) -> str:
    """ఏ తేదీనైనా DD/MM/YYYY ఫార్మాట్‌లోకి మార్చడం"""
    if not d_val:
        return ""
    s = str(d_val).strip()
    if len(s) >= 10 and s[4] == "-" and s[7] == "-":
        parts = s[:10].split("-")
        return f"{parts[2]}/{parts[1]}/{parts[0]}"
    return s

def to_iso_date(d_obj) -> str:
    """Google Sheet లో సేవ్ చేయడానికి YYYY-MM-DD ఫార్మాట్"""
    if isinstance(d_obj, date):
        return d_obj.strftime("%Y-%m-%d")
    return str(d_obj)

def safe_df(data_list, expected_cols):
    if not data_list:
        return pd.DataFrame(columns=expected_cols)
    df = pd.DataFrame(data_list)
    for col in expected_cols:
        if col not in df.columns:
            df[col] = 0.0 if any(k in col for k in ["amount", "cash", "phonepe", "paid", "balance", "closing", "total"]) else ""
    return df

def to_num(df, cols):
    for c in cols:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0.0)
    return df

def _update_row_in_sheet(sheet_name: str, raw_row: dict, updates: dict, id_col: str, add_action: str, target_id_for_sheet: str = ""):
    """Google Sheet లో రోను అప్‌డేట్ చేస్తుంది (App లో చూపించే ID నే Google Sheet లోనూ సేవ్ చేస్తుంది)."""
    merged = dict(raw_row)
    merged.update(updates)
    old_real_id = str(raw_row.get(id_col, "")).strip()
    new_sheet_id = str(target_id_for_sheet or old_real_id).strip()
    if new_sheet_id:
        merged[id_col] = new_sheet_id
        merged["entry_id"] = new_sheet_id
        if id_col == "txn_id":
            merged["txn_id"] = new_sheet_id

    # 1. Try direct update_entry if backend supports it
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
    # 2. Fallback: delete old row in Google Sheet and re-append updated row with synced ID
    res_del = call_backend({
        "action": "delete_entry",
        "sheet_name": sheet_name,
        "entry_id": old_real_id,
    })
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
):
    """
    టేబుల్ లోని notes స్థానంలో చిన్న Edit & Delete బటన్లతో వరుసల జాబితా చూపిస్తుంది.
    Edit నొక్కినప్పుడు వచ్చే సెక్షన్ లో Save ఆప్షన్ ఉంటుంది.
    """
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

    base_cols = [c for c in disp_df.columns if c not in ("notes", "_seq_sort")]
    col_weights = []
    for c in base_cols:
        if c in (id_col, "date", "ip_num", "room_num", "bill_no", "admit_date", "discharge_date"):
            col_weights.append(1.15)
        elif c in ("staff_name", "patient_name", "distributor_name", "doctor_name", "category"):
            col_weights.append(1.45)
        else:
            col_weights.append(1.0)
    col_weights.append(1.25)

    hdr_cols = st.columns(col_weights)
    for idx_c, c in enumerate(base_cols):
        hdr_cols[idx_c].markdown(f"**{c}**")
    hdr_cols[-1].markdown("**Edit / Delete**")
    st.markdown("<hr style='margin:2px 0 4px 0;opacity:0.28;'>", unsafe_allow_html=True)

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
                val_str = f"₹{float(val):,.2f}"
            else:
                val_str = str(val)
            row_cols[idx_c].write(val_str)

        with row_cols[-1]:
            note_txt = str(row_raw.get("notes", "") or "").strip()
            if note_txt:
                st.caption(f"📝 {note_txt}")
            b1, b2, _ = st.columns([1.0, 1.05, 0.75])
            with b1:
                if st.button("✏️ Edit", key=f"ed_btn_{tab_key}_{r_idx}_{real_id}"):
                    st.session_state[edit_state_key] = None if is_editing else real_id
                    st.rerun()
            with b2:
                del_inline_clicked = st.button("🗑️ Delete", key=f"dl_btn_{tab_key}_{r_idx}_{real_id}")

        if del_inline_clicked:
            if not real_id:
                st.warning("Entry ID కనబడలేదు / Entry ID missing.")
            else:
                with st.spinner("తొలగించబడుతోంది / Deleting..."):
                    res_d = call_backend({
                        "action": "delete_entry",
                        "sheet_name": sheet_name,
                        "entry_id": real_id,
                    })
                    if res_d.get("status") != "success" and str(row_disp[id_col]).strip() and str(row_disp[id_col]).strip() != real_id:
                        res_d = call_backend({
                            "action": "delete_entry",
                            "sheet_name": sheet_name,
                            "entry_id": str(row_disp[id_col]).strip(),
                        })
                    if res_d.get("status") == "success":
                        if st.session_state.get(edit_state_key) == real_id:
                            st.session_state[edit_state_key] = None
                        st.success(f"✅ తొలగించబడింది / Deleted ({row_disp[id_col]})!")
                        st.rerun()
                    else:
                        st.error(res_d.get("message"))

        if is_editing:
            with st.container(border=True):
                st.markdown(f"**✏️ ఎంట్రీ సవరణ / Edit Entry: `{row_disp[id_col]}`**")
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
                                    st.caption("⚠️ దయచేసి అంకెలు మాత్రమే టైప్ చేయండి.")
                                    updated_vals[fname] = cur_num
                        elif ftype == "select":
                            locked_staff = str(st.session_state.get("staff_locked_user", "") or "").strip()
                            if fname == "staff_name" and _is_strict_staff_session() and locked_staff:
                                st.text_input(
                                    flabel,
                                    value=locked_staff,
                                    disabled=True,
                                    key=f"ed_inp_{tab_key}_{real_id}_{fname}_locked",
                                )
                                updated_vals[fname] = locked_staff
                            else:
                                opts = f_spec.get("options", [])
                                if str(cur_val) and str(cur_val) not in opts:
                                    opts = [str(cur_val)] + list(opts)
                                idx_opt = opts.index(str(cur_val)) if str(cur_val) in opts else 0
                                updated_vals[fname] = st.selectbox(
                                    flabel,
                                    opts,
                                    index=idx_opt,
                                    key=f"ed_inp_{tab_key}_{real_id}_{fname}",
                                )
                        elif ftype == "date":
                            try:
                                d_init = datetime.strptime(str(cur_val)[:10], "%Y-%m-%d").date()
                            except Exception:
                                d_init = date.today()
                            d_picked = st.date_input(
                                flabel,
                                value=d_init,
                                format="DD/MM/YYYY",
                                key=f"ed_inp_{tab_key}_{real_id}_{fname}",
                            )
                            updated_vals[fname] = to_iso_date(d_picked)
                        else:
                            updated_vals[fname] = st.text_input(
                                flabel,
                                value=str(cur_val or ""),
                                key=f"ed_inp_{tab_key}_{real_id}_{fname}",
                            )

                c_sv2, c_cn2 = st.columns([2, 1])
                with c_sv2:
                    save_box_clicked = st.button(
                        "💾 మార్పులు సేవ్ చేయండి / Save Changes",
                        type="primary",
                        use_container_width=True,
                        key=f"ed_box_sv_{tab_key}_{real_id}",
                    )
                with c_cn2:
                    if st.button("✖️ రద్దు / Cancel", use_container_width=True, key=f"ed_box_cn_{tab_key}_{real_id}"):
                        st.session_state[edit_state_key] = None
                        st.rerun()

                if save_box_clicked:
                    final_updates = dict(updated_vals)
                    if recalc_fn is not None:
                        final_updates = recalc_fn(row_raw, final_updates)
                    with st.spinner("అప్‌డేట్ అవుతోంది / Updating..."):
                        _diff_parts = []
                        for _k_d, _new_v_d in final_updates.items():
                            _old_v_d = row_raw.get(_k_d, "")
                            _os = str(_old_v_d).strip()
                            _ns = str(_new_v_d).strip()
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
                            st.success(f"✅ అప్‌డేట్ అయింది / Updated ({row_disp[id_col]})!")
                            st.rerun()
                        else:
                            st.error(res_u.get("message"))

def build_excel_bytes(sheets_dict, summary_rows=None):
    """ఒకటి లేదా అంతకంటే ఎక్కువ డేటా టేబుళ్లను Excel (.xlsx) ఫైల్ బైట్స్‌గా మారుస్తుంది."""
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
    """న్యూమరిక్ కాలమ్స్ మొత్తాలతో చివరలో GRAND TOTAL రో చేరుస్తుంది."""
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
    label_col = clean_df.columns[0]
    total_row[label_col] = "GRAND TOTAL"
    for col in num_cols:
        total_row[col] = round(float(pd.to_numeric(clean_df[col], errors="coerce").fillna(0.0).sum()), 2)
    return pd.concat([clean_df, pd.DataFrame([total_row])], ignore_index=True)

def render_report_downloads(prefix_key, filename_base, df, summary_rows=None):
    """CSV మరియు వీలైతే Excel (.xlsx) డౌన్‌లోడ్ బటన్లు చూపిస్తుంది (Grand Total తో)."""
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
            label=f"📥 Download Excel ({filename_base}.xlsx)",
            data=xlsx_bytes,
            file_name=f"{filename_base}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
            key=f"dl_xlsx_{prefix_key}",
        )
        c2.download_button(
            label=f"📄 Download CSV ({filename_base}.csv)",
            data=csv_bytes,
            file_name=f"{filename_base}.csv",
            mime="text/csv",
            use_container_width=True,
            key=f"dl_csv_{prefix_key}",
        )
    else:
        st.download_button(
            label=f"📄 Download CSV ({filename_base}.csv)",
            data=csv_bytes,
            file_name=f"{filename_base}.csv",
            mime="text/csv",
            use_container_width=True,
            key=f"dl_csv_{prefix_key}",
        )

def render_tab_daily_monthly_reports(tab_key, tab_label, df, selected_date_obj, mode="cash_upi"):
    """ప్రతి ట్యాబ్‌కు Daily Report & Monthly Report టోటల్స్, బ్యాలెన్స్ మరియు డౌన్‌లోడ్‌లు అందిస్తుంది."""
    if df is None or df.empty or "date" not in df.columns:
        return
    st.markdown("---")
    st.markdown(f"#### 📑 {tab_label} — Daily & Monthly Reports")

    rep_choice = st.radio(
        "రిపోర్ట్ రకం ఎంచుకోండి:",
        ["📅 Daily Report", "📆 Monthly Report", "📊 Daily & Monthly"],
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
            a.metric("Total Bills / Stock", f"₹{m_map['Total Bills' if mode=='ip' else 'Stock Amount']:,.2f}")
            b.metric("Total Paid", f"₹{m_map['Total Paid']:,.2f}", delta=f"Cash ₹{m_map['Paid Cash']:,.0f} | UPI ₹{m_map['Paid PhonePe']:,.0f}")
            c.metric("Paid Cash", f"₹{m_map['Paid Cash']:,.2f}")
            d.metric("Balance", f"₹{m_map['Balance']:,.2f}")
        elif mode == "exp":
            a, b = st.columns(2)
            a.metric("Total Cash Expenditure", f"₹{m_map['Total Cash Expenditure']:,.2f}")
            b.metric("Entries Count", f"{int(m_map['Entries Count'])}")
        else:
            a, b = st.columns(2)
            a.metric("Total Handover to Owner", f"₹{m_map['Total Handover to Owner']:,.2f}")
            b.metric("Total Retained in Counter", f"₹{m_map['Total Retained in Counter']:,.2f}")

    if rep_choice in ("📅 Daily Report", "📊 Daily & Monthly"):
        d_sub = df[df["date"].astype(str).str.strip() == sel_iso].copy()
        st.markdown(f"**📅 Daily Report — {sel_dd}**")
        if not d_sub.empty:
            d_disp = d_sub.copy()
            d_disp["date"] = d_disp["date"].apply(format_ddmmyyyy)
            for _id_c, _pfx in [("entry_id", ""), ("txn_id", "DIST")]:
                if _id_c in d_disp.columns:
                    d_disp[_id_c] = [
                        format_short_id(v, prefix=_pfx, date_str=str(d_sub.iloc[k].get("date", "")), idx_one_based=k + 1)
                        for k, v in enumerate(d_disp[_id_c])
                    ]
            if "balance_amount" in d_disp.columns:
                d_disp["balance_amount"] = pd.to_numeric(d_disp["balance_amount"], errors="coerce").fillna(0.0).clip(lower=0.0)
            st.dataframe(d_disp, use_container_width=True)
        else:
            st.caption(f"{sel_dd} తేదీకి రికార్డులు లేవు.")
        d_rows = _summary_rows(d_sub, f"Daily ({sel_dd})")
        _show_metrics(d_rows)
        render_report_downloads(f"{tab_key}_d_{sel_iso}", f"{tab_key}_Daily_{sel_dd.replace('/', '-')}", d_sub, d_rows)

    if rep_choice in ("📆 Monthly Report", "📊 Daily & Monthly"):
        m_sub = df[df["date"].astype(str).str.startswith(sel_ym)].copy()
        st.markdown(f"**📆 Monthly Report — {sel_ym}**")
        if not m_sub.empty:
            m_disp = m_sub.copy()
            m_disp["date"] = m_disp["date"].apply(format_ddmmyyyy)
            for _id_c, _pfx in [("entry_id", ""), ("txn_id", "DIST")]:
                if _id_c in m_disp.columns:
                    m_disp[_id_c] = [
                        format_short_id(v, prefix=_pfx, date_str=str(m_sub.iloc[k].get("date", "")), idx_one_based=k + 1)
                        for k, v in enumerate(m_disp[_id_c])
                    ]
            if "balance_amount" in m_disp.columns:
                m_disp["balance_amount"] = pd.to_numeric(m_disp["balance_amount"], errors="coerce").fillna(0.0).clip(lower=0.0)
            st.dataframe(m_disp, use_container_width=True)
        else:
            st.caption(f"{sel_ym} నెలకు రికార్డులు లేవు.")
        m_rows = _summary_rows(m_sub, f"Monthly ({sel_ym})")
        _show_metrics(m_rows)
        render_report_downloads(f"{tab_key}_m_{sel_ym}", f"{tab_key}_Monthly_{sel_ym}", m_sub, m_rows)

def _extract_year_and_seq(raw_id: str, fallback_date_str: str = ""):
    s = str(raw_id or "").strip().upper()
    digits = "".join(ch for ch in s if ch.isdigit())
    yr_str = ""
    if len(fallback_date_str) >= 4 and fallback_date_str[:4].isdigit():
        yr_str = fallback_date_str[:4]
    if len(digits) >= 6 and digits[:4].isdigit() and 2000 <= int(digits[:4]) <= 2099 and len(digits) <= 10:
        yr_num = int(digits[:4])
        seq_num = int(digits[4:])
        return (yr_num, seq_num, True)
    if digits.isdigit():
        yr_num = int(yr_str) if yr_str else date.today().year
        return (yr_num, int(digits), False)
    yr_num = int(yr_str) if yr_str else date.today().year
    return (yr_num, 10**9, False)

def format_short_id(raw_id: str, prefix: str = "", date_str: str = "", idx_one_based: int = 1) -> str:
    """టేబుల్ మరియు రిపోర్ట్‌లలో OP-202601 లాగా చిన్న ID చూపిస్తుంది (అసలు ID Google Sheet కోసం అలాగే ఉంటుంది)."""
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
    """సంవత్సరం ముందుగా వచ్చేలా వరుస క్రమంలో Entry ID రూపొందిస్తుంది (ఉదా: OP-202601, OP-202602)."""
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
    """అసలు Entry ID / Txn ID ను మార్చకుండా (Google Sheet లో ఉన్న ID ని అలాగే ఉంచి) క్రమంలో అమరుస్తుంది."""
    if df is None or df.empty:
        return df
    out = df.copy()
    def _sort_key(row):
        eid = str(row.get(id_col, "")).strip().upper()
        d_str = str(row.get("date", "")).strip()
        yr_n, seq_n, is_yr_seq = _extract_year_and_seq(eid, d_str)
        bucket = 0 if is_yr_seq else 1
        return (d_str, bucket, yr_n, seq_n, eid)
    out["_seq_sort"] = out.apply(_sort_key, axis=1)
    out = out.sort_values(by="_seq_sort", ascending=ascending).drop(columns=["_seq_sort"]).reset_index(drop=True)
    return out

# -----------------------------------------------------------------------------
# 5. FETCH LIVE DATA FROM GOOGLE SHEETS
# -----------------------------------------------------------------------------
render_login_gate()

_logout_l, _logout_r = st.columns([5, 1])
with _logout_l:
    _disp_user = st.session_state.get("staff_locked_user") or st.session_state.get("auth_user", "")
    _disp_role = "STAFF (LOCKED)" if _is_strict_staff_session() else str(st.session_state.get("auth_role", "")).upper()
    _lock_note = "స్టాఫ్ పేరు లాక్ చేయబడింది." if _is_strict_staff_session() else "Owner యాక్సెస్."
    st.caption(f"👤 లాగిన్ అయినవారు: **{_disp_user}** ({_disp_role}) — {_lock_note}")
with _logout_r:
    if st.button("🔒 Logout", key="btn_logout_top", use_container_width=True):
        st.session_state["auth_role"] = None
        st.session_state["auth_user"] = None
        st.session_state["staff_locked_user"] = None
        st.session_state["staff_session_locked"] = False
        st.session_state["owner_unlocked"] = False
        st.rerun()

all_res = call_backend({"action": "get_all_data"})

if all_res.get("status") == "success":
    df_op = safe_df(all_res.get("op_sales", []), ["entry_id", "date", "staff_name", "cash", "phonepe", "total", "notes"])
    df_dr = safe_df(all_res.get("dr_fees", []), ["entry_id", "date", "staff_name", "doctor_name", "cash", "phonepe", "total", "notes"])
    df_ip = safe_df(all_res.get("ip_sales", []), ["entry_id", "date", "staff_name", "patient_name", "ip_num", "room_num", "admit_date", "discharge_date", "total_amount", "cash_paid", "phonepe_paid", "total_paid", "balance_amount", "notes"])
    df_dist = safe_df(all_res.get("dist_txns", []), ["txn_id", "date", "staff_name", "distributor_name", "bill_no", "txn_type", "stock_amount", "paid_cash", "paid_phonepe", "total_paid", "balance_amount", "notes"])
    df_exp = safe_df(all_res.get("expenditures", []), ["entry_id", "date", "staff_name", "category", "cash_amount", "notes"])
    df_handover = safe_df(all_res.get("handovers", []), ["entry_id", "date", "staff_name", "opening_cash", "total_cash_in", "total_phonepe_in", "total_cash_out", "expected_cash", "actual_cash", "handover_to_owner", "retained_in_counter", "notes"])
    df_audit = safe_df(all_res.get("audit_logs", []), ["timestamp", "action", "sheet_name", "entry_id", "actor_name", "actor_role", "details"])
else:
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
# 6. NAVIGATION — 7 TABS (CENTERED BELOW BANNER)
# -----------------------------------------------------------------------------
TABS = [
    "1. OP Sale",
    "2. Dr Fees",
    "3. IP Sale",
    "4. Distributor payments",
    "5. Expendature",
    "6. Owner Handover",
    "7. Monthly Report"
]

prev_selected_tab = st.session_state.get("_prev_selected_tab", None)
selected_tab = st.radio(
    "విభాగాన్ని ఎంచుకోండి :",
    TABS,
    horizontal=True,
    key="main_nav_tab_radio"
)
if prev_selected_tab == "7. Monthly Report" and selected_tab != "7. Monthly Report":
    st.session_state["owner_unlocked"] = False
st.session_state["_prev_selected_tab"] = selected_tab

st.divider()

# =============================================================================
# TAB 1: 1. OP Sale
# =============================================================================
if selected_tab == "1. OP Sale":
    st.subheader("💊 1. OP Sale (OP అమ్మకాలు / Out-Patient Sales)")

    c1, c2 = st.columns(2)
    with c1:
        op_date = st.date_input("తేదీ / Date (DD/MM/YYYY)*", value=date.today(), format="DD/MM/YYYY", key="op_date", on_change=reset_form_keys, args=(["op_cash", "op_phonepe", "op_notes"],))
        op_cash = amount_input("క్యాష్ / Cash (₹)", key="op_cash")
    with c2:
        op_staff = render_staff_selector("సిబ్బంది పేరు / Staff Name", "op_staff")
        op_phonepe = amount_input("ఫోన్‌పే / PhonePe UPI (₹)", key="op_phonepe")

    op_notes = st.text_input("వివరాలు / Notes & Remarks (Optional)", placeholder="ఉదా: OP సేల్స్ / Ex: Morning & Evening OP Sales", key=_widget_key("op_notes"))
    op_total = op_cash + op_phonepe

    sel_iso = to_iso_date(op_date)
    next_op_id = generate_sequential_entry_id("OP", df_op, "entry_id", op_date)

    m1, m2, m3 = st.columns(3)
    m1.metric("ప్రస్తుత క్యాష్ / Current Cash", f"₹{op_cash:,.2f}")
    m2.metric("ప్రస్తుత ఫోన్‌పే / Current PhonePe", f"₹{op_phonepe:,.2f}")
    m3.metric("ఈ ఎంట్రీ మొత్తం / Entry Total", f"₹{op_total:,.2f}")

    b_save, b_reset = st.columns([3, 1])
    with b_save:
        save_op_clicked = st.button("💾 OP Sale సేవ్ చేయండి / Save OP Sale", type="primary", use_container_width=True, key="btn_save_op")
    with b_reset:
        if st.button("🔄 రీసెట్ / Reset", use_container_width=True, key="btn_reset_op"):
            reset_form_keys(["op_cash", "op_phonepe", "op_notes"])
            st.rerun()

    if save_op_clicked:
        if not op_date:
            st.warning("దయచేసి తేదీ ఎంచుకోండి / Please select Date!")
        elif op_total <= 0:
            st.warning("దయచేసి Cash లేదా PhonePe మొత్తం ఎంటర్ చేయండి / Please enter Cash or PhonePe amount.")
        else:
            with st.spinner("సేవ్ అవుతోంది / Saving..."):
                res = call_backend({
                    "action": "add_op_sale",
                    "entry_id": next_op_id,
                    "date": sel_iso,
                    "staff_name": op_staff,
                    "cash": op_cash,
                    "phonepe": op_phonepe,
                    "total": op_total,
                    "notes": op_notes
                })
                if res.get("status") == "success":
                    reset_form_keys(["op_cash", "op_phonepe", "op_notes"])
                    st.success(f"✅ సేవ్ అయింది / Saved! {format_ddmmyyyy(sel_iso)} | మొత్తం / Total: ₹{op_total:,.2f}")
                    st.rerun()
                else:
                    st.error(res.get("message"))

    if not df_op.empty:
        st.markdown("#### 📜 OP Sale ఎంట్రీలు / OP Sale Entries")
        render_editable_entries_table(
            tab_key="op",
            sheet_name="OP_Sales",
            raw_df=df_op,
            id_col="entry_id",
            prefix="OP",
            add_action="add_op_sale",
            editable_fields=[
                {"name": "date", "label": "తేదీ / Date", "type": "date"},
                {"name": "staff_name", "label": "సిబ్బంది / Staff", "type": "select", "options": STAFF_NAMES},
                {"name": "cash", "label": "క్యాష్ / Cash (₹)", "type": "float"},
                {"name": "phonepe", "label": "ఫోన్‌పే / PhonePe (₹)", "type": "float"},
                {"name": "notes", "label": "వివరాలు / Notes", "type": "text"},
            ],
            recalc_fn=lambda orig, upd: {**upd, "total": float(upd.get("cash", 0.0)) + float(upd.get("phonepe", 0.0))},
        )
    render_tab_daily_monthly_reports("op", "1. OP Sale", df_op, op_date, mode="cash_upi")

# =============================================================================
# TAB 2: 2. Dr Fees
# =============================================================================
elif selected_tab == "2. Dr Fees":
    st.subheader("🩺 2. Dr Fees (డాక్టర్ ఫీజులు / Doctor Consultation Fees)")

    c1, c2 = st.columns(2)
    with c1:
        dr_date = st.date_input("తేదీ / Date (DD/MM/YYYY)*", value=date.today(), format="DD/MM/YYYY", key="dr_date", on_change=reset_form_keys, args=(["dr_name", "dr_notes", "dr_cash", "dr_phonepe"],))
        dr_name = st.text_input("డాక్టర్ పేరు / Doctor Name (Optional)", placeholder="ఉదా: Dr. రమేష్ / Ex: Dr. Ramesh", key=_widget_key("dr_name"))
        dr_cash = amount_input("క్యాష్ / Cash (₹)", key="dr_cash")
    with c2:
        dr_staff = render_staff_selector("సిబ్బంది పేరు / Staff Name", "dr_staff")
        dr_notes = st.text_input("వివరాలు & OP కౌంట్ / Notes & OP Count (Optional)", placeholder="ఉదా: 25 పేషెంట్లు / Ex: 25 Patients", key=_widget_key("dr_notes"))
        dr_phonepe = amount_input("ఫోన్‌పే / PhonePe UPI (₹)", key="dr_phonepe")

    dr_total = dr_cash + dr_phonepe
    sel_iso = to_iso_date(dr_date)
    next_dr_id = generate_sequential_entry_id("DR", df_dr, "entry_id", dr_date)

    m1, m2, m3 = st.columns(3)
    m1.metric("ప్రస్తుత క్యాష్ / Current Cash", f"₹{dr_cash:,.2f}")
    m2.metric("ప్రస్తుత ఫోన్‌పే / Current PhonePe", f"₹{dr_phonepe:,.2f}")
    m3.metric("ఈ ఎంట్రీ మొత్తం / Entry Total", f"₹{dr_total:,.2f}")

    b_save, b_reset = st.columns([3, 1])
    with b_save:
        save_dr_clicked = st.button("💾 Dr Fees సేవ్ చేయండి / Save Dr Fees", type="primary", use_container_width=True, key="btn_save_dr")
    with b_reset:
        if st.button("🔄 రీసెట్ / Reset", use_container_width=True, key="btn_reset_dr"):
            reset_form_keys(["dr_name", "dr_notes", "dr_cash", "dr_phonepe"])
            st.rerun()

    if save_dr_clicked:
        if not dr_date:
            st.warning("దయచేసి తేదీ ఎంచుకోండి / Please select Date!")
        elif dr_total <= 0:
            st.warning("దయచేసి Cash లేదా PhonePe మొత్తం ఎంటర్ చేయండి / Please enter Cash or PhonePe amount.")
        else:
            with st.spinner("సేవ్ అవుతోంది / Saving..."):
                res = call_backend({
                    "action": "add_dr_fee",
                    "entry_id": next_dr_id,
                    "date": sel_iso,
                    "staff_name": dr_staff,
                    "doctor_name": dr_name,
                    "cash": dr_cash,
                    "phonepe": dr_phonepe,
                    "total": dr_total,
                    "notes": dr_notes
                })
                if res.get("status") == "success":
                    reset_form_keys(["dr_name", "dr_notes", "dr_cash", "dr_phonepe"])
                    st.success(f"✅ సేవ్ అయింది / Saved! {format_ddmmyyyy(sel_iso)} | మొత్తం / Total: ₹{dr_total:,.2f}")
                    st.rerun()
                else:
                    st.error(res.get("message"))

    if not df_dr.empty:
        st.markdown("#### 📜 Dr Fees ఎంట్రీలు / Dr Fees Entries")
        render_editable_entries_table(
            tab_key="dr",
            sheet_name="Dr_Fees",
            raw_df=df_dr,
            id_col="entry_id",
            prefix="DR",
            add_action="add_dr_fee",
            editable_fields=[
                {"name": "date", "label": "తేదీ / Date", "type": "date"},
                {"name": "staff_name", "label": "సిబ్బంది / Staff", "type": "select", "options": STAFF_NAMES},
                {"name": "doctor_name", "label": "డాక్టర్ పేరు / Doctor Name", "type": "text"},
                {"name": "cash", "label": "క్యాష్ / Cash (₹)", "type": "float"},
                {"name": "phonepe", "label": "ఫోన్‌పే / PhonePe (₹)", "type": "float"},
                {"name": "notes", "label": "వివరాలు / Notes", "type": "text"},
            ],
            recalc_fn=lambda orig, upd: {**upd, "total": float(upd.get("cash", 0.0)) + float(upd.get("phonepe", 0.0))},
        )
    render_tab_daily_monthly_reports("dr", "2. Dr Fees", df_dr, dr_date, mode="cash_upi")

# =============================================================================
# TAB 3: 3. IP Sale
# =============================================================================
elif selected_tab == "3. IP Sale":
    st.subheader("🛏️ 3. IP Sale (ఇన్-పేషెంట్ బిల్లులు, హిస్టరీ & పేమెంట్స్)")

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
                        "admit_date": str(r.get("admit_date", "")).strip()
                    }

    patient_options = ["➕ కొత్త పేషెంట్ (New Patient Entry)"] + sorted(list(patient_records.keys()))
    selected_patient_opt = st.selectbox("పేషెంట్ ఎంచుకోండి (Select Existing Patient or Add New):", patient_options, key="ip_pat_select")
    is_existing_pat = selected_patient_opt != "➕ కొత్త పేషెంట్ (New Patient Entry)"

    prev_pat_bill = 0.0
    prev_pat_paid = 0.0
    prev_pat_bal = 0.0
    if is_existing_pat:
        sel_info = patient_records[selected_patient_opt]
        pat_hist = df_ip[
            (df_ip["ip_num"].astype(str).str.strip() == sel_info["ip_num"]) &
            (df_ip["patient_name"].astype(str).str.strip() == sel_info["patient_name"])
        ].sort_values(by="entry_id", ascending=False).copy()
        prev_pat_bill = float(pat_hist["total_amount"].sum())
        prev_pat_paid = float(pat_hist["total_paid"].sum())
        prev_pat_bal = max(0.0, prev_pat_bill - prev_pat_paid)

        st.markdown(f"#### 📂 పేషెంట్ పూర్తి హిస్టరీ: **{sel_info['patient_name']}** (IP No: `{sel_info['ip_num']}` | Room: `{sel_info['room_num']}`)")
        h1, h2, h3 = st.columns(3)
        h1.metric("ఇప్పటివరకు మొత్తం బిల్లు", f"₹{prev_pat_bill:,.2f}")
        h2.metric("ఇప్పటివరకు కట్టిన మొత్తం", f"₹{prev_pat_paid:,.2f}")
        h3.metric("ఇప్పటివరకు ఉన్న బ్యాలెన్స్", f"₹{prev_pat_bal:,.2f}")

        disp_hist = pat_hist.copy()
        disp_hist["date"] = disp_hist["date"].apply(format_ddmmyyyy)
        disp_hist["admit_date"] = disp_hist["admit_date"].apply(format_ddmmyyyy)
        disp_hist["discharge_date"] = disp_hist["discharge_date"].apply(format_ddmmyyyy)
        st.dataframe(disp_hist, use_container_width=True)
        st.divider()

    c1, c2, c3 = st.columns(3)
    with c1:
        ip_entry_date = st.date_input("తేదీ / Entry Date (DD/MM/YYYY)*", value=date.today(), format="DD/MM/YYYY", key="ip_entry_date", on_change=reset_form_keys, args=(["ip_notes", "ip_total_bill", "ip_cash_paid", "ip_phonepe_paid"],))
        if is_existing_pat:
            patient_name = st.text_input("పేషెంట్ పేరు / Patient Name*", value=patient_records[selected_patient_opt]["patient_name"], key=_widget_key("ip_p_name_ex"))
            ip_num = st.text_input("IP నంబర్ / IP Number*", value=patient_records[selected_patient_opt]["ip_num"], key=_widget_key("ip_num_ex"))
        else:
            patient_name = st.text_input("పేషెంట్ పేరు / Patient Name*", placeholder="ఉదా: K. వెంకటేశ్వరరావు / Ex: K. Venkata Rao", key=_widget_key("ip_p_name_new"))
            ip_num = st.text_input("IP నంబర్ / IP Number*", placeholder="ఉదా: IP-2026-104", key=_widget_key("ip_num_new"))

    with c2:
        ip_staff = render_staff_selector("సిబ్బంది పేరు / Staff Name", "ip_staff")
        if is_existing_pat:
            room_num = st.text_input("రూమ్ నంబర్ / Room Number", value=patient_records[selected_patient_opt]["room_num"], key=_widget_key("ip_room_ex"))
            try:
                adm_default = datetime.strptime(patient_records[selected_patient_opt]["admit_date"], "%Y-%m-%d").date()
            except Exception:
                adm_default = date.today()
            admit_date = st.date_input("చేరిన తేదీ / Admit Date (DD/MM/YYYY)", value=adm_default, format="DD/MM/YYYY", key="admit_date_ex")
        else:
            room_num = st.text_input("రూమ్ నంబర్ / Room Number", placeholder="ఉదా: Room 206", key=_widget_key("ip_room_new"))
            admit_date = st.date_input("చేరిన తేదీ / Admit Date (DD/MM/YYYY)", value=date.today(), format="DD/MM/YYYY", key="admit_date_new")

    with c3:
        has_discharged = st.checkbox("డిశ్చార్జ్ అయ్యారా? / Discharged?", value=False, key="has_discharged")
        if has_discharged:
            d_obj = st.date_input("డిశ్చార్జ్ తేదీ / Discharge Date (DD/MM/YYYY)", value=date.today(), format="DD/MM/YYYY", key="discharge_date")
            discharge_date = to_iso_date(d_obj)
        else:
            discharge_date = "Admitted"
        ip_notes = st.text_input("వివరాలు / Notes & Remarks", placeholder="ఉదా: మందుల బిల్లు / Ex: Medicine Bill", key=_widget_key("ip_notes"))

    st.markdown("#### 💳 చెల్లింపు వివరాలు / Payments Details (Cash & PhonePe)")
    p1, p2, p3 = st.columns(3)
    with p1:
        ip_total_bill = amount_input("ఈ బిల్లు మొత్తం / Bill Amount (₹)", key="ip_total_bill")
    with p2:
        ip_cash_paid = amount_input("కట్టిన క్యాష్ / Paid Cash (₹)", key="ip_cash_paid")
    with p3:
        ip_phonepe_paid = amount_input("కట్టిన ఫోన్‌పే / Paid PhonePe (₹)", key="ip_phonepe_paid")

    ip_total_paid = ip_cash_paid + ip_phonepe_paid
    ip_balance = max(0.0, ip_total_bill - ip_total_paid)
    next_ip_id = generate_sequential_entry_id("IP", df_ip, "entry_id", ip_entry_date)

    if ip_total_paid > ip_total_bill and ip_total_bill > 0:
        st.caption("ℹ️ కట్టిన మొత్తం బిల్లు కంటే ఎక్కువగా ఉన్నా బ్యాలెన్స్ ₹0.00 / Balance shown as ₹0.00 if paid exceeds bill.")

    k1, k2, k3 = st.columns(3)
    k1.metric("ఈ బిల్లు మొత్తం / Bill Amount", f"₹{ip_total_bill:,.2f}")
    k2.metric("ఈసారి కట్టినది / Paid Now", f"₹{ip_total_paid:,.2f}", delta=f"Cash: ₹{ip_cash_paid:,.0f} | UPI: ₹{ip_phonepe_paid:,.0f}")
    k3.metric("ఈ ఎంట్రీ బ్యాలెన్స్ / Entry Balance", f"₹{ip_balance:,.2f}")

    b_save, b_reset = st.columns([3, 1])
    with b_save:
        save_ip_clicked = st.button("💾 IP Sale సేవ్ చేయండి / Save IP Sale", type="primary", use_container_width=True, key="btn_save_ip")
    with b_reset:
        if st.button("🔄 రీసెట్ / Reset", use_container_width=True, key="btn_reset_ip"):
            reset_form_keys(["ip_notes", "ip_total_bill", "ip_cash_paid", "ip_phonepe_paid", "ip_p_name_new", "ip_num_new", "ip_room_new"])
            st.rerun()

    if save_ip_clicked:
        if not ip_entry_date:
            st.warning("దయచేసి తేదీ ఎంచుకోండి / Please select Date!")
        elif not patient_name.strip() or not ip_num.strip():
            st.warning("దయచేసి Patient Name మరియు IP Number ఎంటర్ చేయండి / Please enter Patient Name and IP Number!")
        else:
            with st.spinner("IP Sale సేవ్ అవుతోంది / Saving IP Sale..."):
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
                    "notes": ip_notes
                })
                if res.get("status") == "success":
                    reset_form_keys(["ip_notes", "ip_total_bill", "ip_cash_paid", "ip_phonepe_paid", "ip_p_name_new", "ip_num_new", "ip_room_new"])
                    st.success(f"✅ IP Sale సేవ్ అయింది / Saved! — {patient_name}")
                    st.rerun()
                else:
                    st.error(res.get("message"))

    if not df_ip.empty:
        st.markdown("#### 📋 అన్ని IP పేషెంట్ల హిస్టరీ / All IP Patient Bills & Balances")
        def _recalc_ip(orig, upd):
            bill = float(upd.get("total_amount", 0.0))
            cp = float(upd.get("cash_paid", 0.0))
            pp = float(upd.get("phonepe_paid", 0.0))
            tp = cp + pp
            bal = max(0.0, bill - tp)
            return {**upd, "total_paid": tp, "balance_amount": bal}

        render_editable_entries_table(
            tab_key="ip",
            sheet_name="IP_Sales",
            raw_df=df_ip,
            id_col="entry_id",
            prefix="IP",
            add_action="add_ip_sale",
            editable_fields=[
                {"name": "date", "label": "తేదీ / Date", "type": "date"},
                {"name": "staff_name", "label": "సిబ్బంది / Staff", "type": "select", "options": STAFF_NAMES},
                {"name": "patient_name", "label": "పేషెంట్ / Patient Name", "type": "text"},
                {"name": "ip_num", "label": "IP నంబర్ / IP No", "type": "text"},
                {"name": "room_num", "label": "రూమ్ / Room No", "type": "text"},
                {"name": "total_amount", "label": "బిల్లు మొత్తం / Bill (₹)", "type": "float"},
                {"name": "cash_paid", "label": "క్యాష్ / Paid Cash (₹)", "type": "float"},
                {"name": "phonepe_paid", "label": "ఫోన్‌పే / Paid PhonePe (₹)", "type": "float"},
                {"name": "notes", "label": "వివరాలు / Notes", "type": "text"},
            ],
            recalc_fn=_recalc_ip,
        )
    render_tab_daily_monthly_reports("ip", "3. IP Sale", df_ip, ip_entry_date, mode="ip")

# =============================================================================
# TAB 4: 4. Distributor payments
# =============================================================================
elif selected_tab == "4. Distributor payments":
    st.subheader("🚚 4. Distributor payments (స్టాక్ బిల్లులు, హిస్టరీ & చెల్లింపులు)")

    if "custom_distributors" not in st.session_state:
        st.session_state["custom_distributors"] = []

    sheet_dists = sorted(df_dist["distributor_name"].dropna().astype(str).unique().tolist()) if not df_dist.empty else []
    all_dists = sorted(list(set([d.strip().upper() for d in (sheet_dists + st.session_state["custom_distributors"]) if d.strip()])))

    with st.expander("➕ కొత్త డిస్ట్రిబ్యూటర్ పేరు యాడ్ చేయండి / Add New Distributor", expanded=False):
        nc1, nc2 = st.columns([3, 1])
        with nc1:
            new_dist_input = st.text_input("కొత్త డిస్ట్రిబ్యూటర్ పేరు / New Distributor Name", placeholder="ఉదా: SRI BALAJI PHARMA DISTRIBUTORS", key=_widget_key("new_dist_box"))
        with nc2:
            st.write("")
            st.write("")
            if st.button("➕ యాడ్ చేయండి / Add Name", use_container_width=True):
                clean_name = new_dist_input.strip().upper()
                if clean_name:
                    if clean_name not in st.session_state["custom_distributors"]:
                        st.session_state["custom_distributors"].append(clean_name)
                    reset_form_keys(["new_dist_box"])
                    st.success(f"'{clean_name}' జాబితాలో చేర్చబడింది / Added to list!")
                else:
                    st.warning("దయచేసి పేరు టైప్ చేయండి / Please type a name.")

    dist_options = ["+ కొత్త డిస్ట్రిబ్యూటర్ / + New Distributor"] + all_dists
    selected_dist = st.selectbox("డిస్ట్రిబ్యూటర్ పేరు / Distributor Name*", dist_options, index=1 if len(all_dists) > 0 else 0, key="dist_select_box")

    if selected_dist == "+ కొత్త డిస్ట్రిబ్యూటర్ / + New Distributor":
        dist_name = st.text_input("డిస్ట్రిబ్యూటర్ పేరు / Distributor Name*", placeholder="ఉదా: APOLLO PHARMA", key=_widget_key("new_dist_inline")).strip().upper()
    else:
        dist_name = selected_dist

    prev_dist_stock = 0.0
    prev_dist_paid = 0.0
    prev_dist_bal = 0.0
    if dist_name and not df_dist.empty:
        d_hist = df_dist[df_dist["distributor_name"].astype(str).str.upper() == dist_name].sort_values(by="txn_id", ascending=False).copy()
        if not d_hist.empty:
            prev_dist_stock = float(d_hist["stock_amount"].sum())
            prev_dist_paid = float(d_hist["total_paid"].sum())
            prev_dist_bal = max(0.0, prev_dist_stock - prev_dist_paid)

            st.markdown(f"#### 📂 **{dist_name}** — ఖాతా & హిస్టరీ / Ledger & History")
            dh1, dh2, dh3 = st.columns(3)
            dh1.metric("మొత్తం స్టాక్ / Total Stock", f"₹{prev_dist_stock:,.2f}")
            dh2.metric("కట్టిన మొత్తం / Total Paid", f"₹{prev_dist_paid:,.2f}")
            dh3.metric("మిగిలిన బాకీ / Pending Balance", f"₹{prev_dist_bal:,.2f}")

            disp_d_hist = sort_sequential_df(d_hist, "txn_id", ascending=True, prefix="DIST").copy()
            disp_d_hist["date"] = disp_d_hist["date"].apply(format_ddmmyyyy)
            disp_d_hist["balance_amount"] = disp_d_hist["balance_amount"].apply(lambda x: max(0.0, float(x)))
            st.dataframe(disp_d_hist, use_container_width=True)
            st.divider()

    c1, c2, c3 = st.columns(3)
    with c1:
        d_date = st.date_input("తేదీ / Date (DD/MM/YYYY)*", value=date.today(), format="DD/MM/YYYY", key="d_date", on_change=reset_form_keys, args=(["d_bill", "d_stock", "d_notes", "d_cash", "d_phonepe"],))
        d_staff = render_staff_selector("సిబ్బంది పేరు / Staff Name", "d_staff")
    with c2:
        bill_no = st.text_input("బిల్ నంబర్ / Bill Number", placeholder="INV-2045", key=_widget_key("d_bill"))
        stock_amt = amount_input("స్టాక్ మొత్తం / Stock Amount (₹)", key="d_stock")
        d_notes = st.text_input("వివరాలు / Notes & Remarks", placeholder="ఉదా: కొత్త స్టాక్ / Ex: New Stock", key=_widget_key("d_notes"))
    with c3:
        paid_cash = amount_input("కట్టిన క్యాష్ / Paid Cash (₹)", key="d_cash")
        paid_phonepe = amount_input("కట్టిన ఫోన్‌పే / Paid PhonePe (₹)", key="d_phonepe")

    total_paid_now = paid_cash + paid_phonepe
    bal_now = max(0.0, stock_amt - total_paid_now)
    next_dist_id = generate_sequential_entry_id("DIST", df_dist, "txn_id", d_date)

    m1, m2, m3 = st.columns(3)
    m1.metric("స్టాక్ మొత్తం / Stock Amount", f"₹{stock_amt:,.2f}")
    m2.metric("కట్టిన మొత్తం / Paid Amount", f"₹{total_paid_now:,.2f}")
    m3.metric("ఈ బిల్లు బ్యాలెన్స్ / Bill Balance", f"₹{bal_now:,.2f}")

    b_save, b_reset = st.columns([3, 1])
    with b_save:
        save_dist_clicked = st.button("💾 పేమెంట్ సేవ్ చేయండి / Save Distributor Payment", type="primary", use_container_width=True, key="btn_save_dist")
    with b_reset:
        if st.button("🔄 రీసెట్ / Reset", use_container_width=True, key="btn_reset_dist"):
            reset_form_keys(["d_bill", "d_stock", "d_notes", "d_cash", "d_phonepe", "new_dist_inline"])
            st.rerun()

    if save_dist_clicked:
        if not d_date:
            st.warning("దయచేసి తేదీ ఎంచుకోండి / Please select Date!")
        elif not dist_name:
            st.warning("దయచేసి Distributor Name ఎంటర్ చేయండి / Please enter Distributor Name!")
        elif stock_amt <= 0 and total_paid_now <= 0:
            st.warning("దయచేసి Stock Amount లేదా Paid Amount ఎంటర్ చేయండి / Please enter Stock or Paid amount!")
        else:
            if dist_name not in st.session_state["custom_distributors"]:
                st.session_state["custom_distributors"].append(dist_name)
            with st.spinner("సేవ్ అవుతోంది / Saving..."):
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
                    "notes": d_notes
                })
                if res.get("status") == "success":
                    reset_form_keys(["d_bill", "d_stock", "d_notes", "d_cash", "d_phonepe", "new_dist_inline"])
                    st.success(f"✅ సేవ్ అయింది / Saved! — {dist_name}")
                    st.rerun()
                else:
                    st.error(res.get("message"))

    st.divider()
    st.subheader("📋 డిస్ట్రిబ్యూటర్ల సారాంశం & లావాదేవీలు / Distributor Summary & Transactions")
    if df_dist.empty:
        st.info("ఇంకా డిస్ట్రిబ్యూటర్ ఎంట్రీలు లేవు / No distributor entries yet.")
    else:
        summary_df = df_dist.groupby("distributor_name", as_index=False).agg(
            Stock_Amount=("stock_amount", "sum"),
            Paid_Cash=("paid_cash", "sum"),
            Paid_PhonePe=("paid_phonepe", "sum"),
            Paid_Amount=("total_paid", "sum")
        )
        summary_df["Balance_Amount"] = (summary_df["Stock_Amount"] - summary_df["Paid_Amount"]).clip(lower=0.0)
        
        k1, k2, k3 = st.columns(3)
        k1.metric("మొత్తం స్టాక్ / Total Stock", f"₹{summary_df['Stock_Amount'].sum():,.2f}")
        k2.metric("కట్టిన మొత్తం / Total Paid", f"₹{summary_df['Paid_Amount'].sum():,.2f}")
        k3.metric("మిగిలిన బాకీ / Total Balance", f"₹{summary_df['Balance_Amount'].sum():,.2f}")

        st.dataframe(summary_df.rename(columns={
            "distributor_name": "డిస్ట్రిబ్యూటర్ / Distributor Name",
            "Stock_Amount": "స్టాక్ / Stock (₹)",
            "Paid_Cash": "క్యాష్ / Paid Cash (₹)",
            "Paid_PhonePe": "ఫోన్‌పే / Paid PhonePe (₹)",
            "Paid_Amount": "కట్టినది / Total Paid (₹)",
            "Balance_Amount": "బాకీ / Balance (₹)"
        }), use_container_width=True)

        st.markdown("#### 📜 డిస్ట్రిబ్యూటర్ లావాదేవీలు / Distributor Transactions")
        def _recalc_dist(orig, upd):
            stk = float(upd.get("stock_amount", 0.0))
            pc = float(upd.get("paid_cash", 0.0))
            pp = float(upd.get("paid_phonepe", 0.0))
            tp = pc + pp
            bal = max(0.0, stk - tp)
            return {**upd, "total_paid": tp, "balance_amount": bal}

        render_editable_entries_table(
            tab_key="dist",
            sheet_name="Distributor_Ledger",
            raw_df=df_dist,
            id_col="txn_id",
            prefix="DIST",
            add_action="add_dist_txn",
            editable_fields=[
                {"name": "date", "label": "తేదీ / Date", "type": "date"},
                {"name": "staff_name", "label": "సిబ్బంది / Staff", "type": "select", "options": STAFF_NAMES},
                {"name": "distributor_name", "label": "డిస్ట్రిబ్యూటర్ / Distributor", "type": "text"},
                {"name": "bill_no", "label": "బిల్ నంబర్ / Bill No", "type": "text"},
                {"name": "stock_amount", "label": "స్టాక్ / Stock (₹)", "type": "float"},
                {"name": "paid_cash", "label": "క్యాష్ / Paid Cash (₹)", "type": "float"},
                {"name": "paid_phonepe", "label": "ఫోన్‌పే / Paid PhonePe (₹)", "type": "float"},
                {"name": "notes", "label": "వివరాలు / Notes", "type": "text"},
            ],
            recalc_fn=_recalc_dist,
        )
    render_tab_daily_monthly_reports("dist", "4. Distributor Payments", df_dist, d_date, mode="dist")

# =============================================================================
# TAB 5: 5. Expendature (ONLY CASH TRANSACTIONS — NO PHONEPE)
# =============================================================================
elif selected_tab == "5. Expendature":
    st.subheader("💸 5. Expendature (ఖర్చులు / Daily Cash Expenditure)")
    st.info("ℹ️ గమనిక: ఈ విభాగంలో క్యాష్ ఖర్చులు మాత్రమే నమోదు అవుతాయి / Note: Only Cash expenses are recorded here.")

    c1, c2 = st.columns(2)
    with c1:
        exp_date = st.date_input("తేదీ / Date (DD/MM/YYYY)*", value=date.today(), format="DD/MM/YYYY", key="exp_date", on_change=reset_form_keys, args=(["exp_cash_amt", "exp_notes"],))
        exp_category = st.selectbox("ఖర్చు రకం / Expense Category", [
            "టీ & టిఫిన్ / Tea & Tiffin",
            "కవర్లు & స్టేషనరీ / Covers & Stationery",
            "క్లీనింగ్ & మెయింటెనెన్స్ / Cleaning & Maintenance",
            "రవాణా / Transport & Auto",
            "కరెంట్ & ఇంటర్నెట్ / Electricity & Internet",
            "ఇతర ఖర్చులు / Advance & Other Expenses"
        ])
    with c2:
        exp_staff = render_staff_selector("సిబ్బంది పేరు / Staff Name", "exp_staff")
        exp_cash_amt = amount_input("క్యాష్ ఖర్చు మొత్తం / Cash Expenditure (₹)*", key="exp_cash_amt")

    exp_notes = st.text_input("ఖర్చు వివరాలు / Expense Description*", placeholder="ఉదా: స్టాఫ్ టీ & టిఫిన్ / Ex: Staff Tea & Tiffin", key=_widget_key("exp_notes"))

    sel_iso = to_iso_date(exp_date)
    next_exp_id = generate_sequential_entry_id("EXP", df_exp, "entry_id", exp_date)

    st.metric("ఈ ఎంట్రీ క్యాష్ ఖర్చు / Current Cash Expense", f"₹{exp_cash_amt:,.2f}")

    b_save, b_reset = st.columns([3, 1])
    with b_save:
        save_exp_clicked = st.button("💾 ఖర్చు సేవ్ చేయండి / Save Cash Expenditure", type="primary", use_container_width=True, key="btn_save_exp")
    with b_reset:
        if st.button("🔄 రీసెట్ / Reset", use_container_width=True, key="btn_reset_exp"):
            reset_form_keys(["exp_cash_amt", "exp_notes"])
            st.rerun()

    if save_exp_clicked:
        if not exp_date:
            st.warning("దయచేసి తేదీ ఎంచుకోండి / Please select Date!")
        elif exp_cash_amt <= 0:
            st.warning("దయచేసి క్యాష్ ఖర్చు మొత్తం ఎంటర్ చేయండి / Please enter Cash amount.")
        else:
            with st.spinner("ఖర్చు సేవ్ అవుతోంది / Saving expense..."):
                res = call_backend({
                    "action": "add_expenditure",
                    "entry_id": next_exp_id,
                    "date": sel_iso,
                    "staff_name": exp_staff,
                    "category": exp_category,
                    "cash_amount": exp_cash_amt,
                    "notes": exp_notes
                })
                if res.get("status") == "success":
                    reset_form_keys(["exp_cash_amt", "exp_notes"])
                    st.success(f"✅ సేవ్ అయింది / Saved! {format_ddmmyyyy(sel_iso)} | క్యాష్ ఖర్చు / Cash Expense: ₹{exp_cash_amt:,.2f}")
                    st.rerun()
                else:
                    st.error(res.get("message"))

    if not df_exp.empty:
        st.markdown("#### 📜 క్యాష్ ఖర్చుల జాబితా / Cash Expenditure List")
        exp_cats = [
            "టీ & టిఫిన్ / Tea & Tiffin",
            "కవర్లు & స్టేషనరీ / Covers & Stationery",
            "క్లీనింగ్ & మెయింటెనెన్స్ / Cleaning & Maintenance",
            "రవాణా / Transport & Auto",
            "కరెంట్ & ఇంటర్నెట్ / Electricity & Internet",
            "ఇతర ఖర్చులు / Advance & Other Expenses",
        ]
        render_editable_entries_table(
            tab_key="exp",
            sheet_name="Expenditures",
            raw_df=df_exp,
            id_col="entry_id",
            prefix="EXP",
            add_action="add_expenditure",
            editable_fields=[
                {"name": "date", "label": "తేదీ / Date", "type": "date"},
                {"name": "staff_name", "label": "సిబ్బంది / Staff", "type": "select", "options": STAFF_NAMES},
                {"name": "category", "label": "ఖర్చు రకం / Category", "type": "select", "options": exp_cats},
                {"name": "cash_amount", "label": "క్యాష్ ఖర్చు / Cash Amount (₹)", "type": "float"},
                {"name": "notes", "label": "వివరాలు / Notes", "type": "text"},
            ],
            recalc_fn=None,
        )
    render_tab_daily_monthly_reports("exp", "5. Expendature", df_exp, exp_date, mode="exp")

# =============================================================================
# TAB 6: 6. Owner Handover
# =============================================================================
elif selected_tab == "6. Owner Handover":
    st.subheader("🤝 6. Owner Handover (ఓనర్ హ్యాండోవర్ / Daily Cash Tally & Owner Handover)")

    c1, c2 = st.columns(2)
    with c1:
        ho_date = st.date_input("తేదీ / Date (DD/MM/YYYY)*", value=date.today(), format="DD/MM/YYYY", key="ho_date", on_change=reset_form_keys, args=(["ho_open", "ho_actual", "ho_amt", "ho_notes"],))
    with c2:
        ho_staff = render_staff_selector("సిబ్బంది పేరు / Staff Name", "ho_staff")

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

    dist_c = float(df_dist[df_dist["date"].astype(str) == sel_d_str]["paid_cash"].sum()) if not df_dist.empty else 0.0
    dist_p = float(df_dist[df_dist["date"].astype(str) == sel_d_str]["paid_phonepe"].sum()) if not df_dist.empty else 0.0

    exp_c = float(df_exp[df_exp["date"].astype(str) == sel_d_str]["cash_amount"].sum()) if not df_exp.empty else 0.0

    total_cash_in = op_c + dr_c + ip_c
    total_phonepe_in = op_p + dr_p + ip_p
    total_cash_out = dist_c + exp_c

    st.markdown(f"#### 📊 {sel_ddmmyyyy} సారాంశం / Auto Summary (Tabs 1–5)")
    s1, s2, s3, s4 = st.columns(4)
    s1.metric("OP Sale (Cash / PhonePe)", f"₹{op_c:,.0f} / ₹{op_p:,.0f}")
    s2.metric("Dr Fees (Cash / PhonePe)", f"₹{dr_c:,.0f} / ₹{dr_p:,.0f}")
    s3.metric("IP Sale (Cash / PhonePe)", f"₹{ip_c:,.0f} / ₹{ip_p:,.0f}")
    s4.metric("ఖర్చులు + Dist / Outflows (Cash)", f"₹{total_cash_out:,.0f}")

    st.divider()
    col_l, col_r = st.columns(2)
    with col_l:
        opening_cash = amount_input("ఓపెనింగ్ క్యాష్ / Opening Counter Cash (₹)", key="ho_open", default_val=suggested_open)
        expected_cash = opening_cash + total_cash_in - total_cash_out
        st.info(f"🧮 **ఉండాల్సిన క్యాష్ / Expected Cash:** ₹{expected_cash:,.2f}")
        actual_cash = amount_input("అసలు క్యాష్ / Actual Cash in Counter (₹)", key="ho_actual", default_val=max(0.0, expected_cash))

    with col_r:
        handover_amt = amount_input("ఓనర్‌కు ఇచ్చే క్యాష్ / Owner Handover Cash (₹)", key="ho_amt", default_val=max(0.0, actual_cash))
        retained_cash = actual_cash - handover_amt
        st.success(f"🏦 **కౌంటర్‌లో ఉంచే క్యాష్ / Retained Cash:** ₹{retained_cash:,.2f}")
        ho_notes = st.text_input("హ్యాండోవర్ నోట్స్ / Handover Notes", placeholder="ఉదా: ఓనర్‌కు క్యాష్ ఇచ్చాము / Ex: Handed over to owner", key=_widget_key("ho_notes"))

    cash_diff = actual_cash - expected_cash
    if cash_diff < 0:
        st.error(f"⚠️ క్యాష్ తక్కువ / Shortage: ₹{cash_diff:,.2f}")
    elif cash_diff > 0:
        st.warning(f"ℹ️ క్యాష్ ఎక్కువ / Excess: +₹{cash_diff:,.2f}")
    else:
        st.success("✅ క్యాష్ సరిపోయింది / Tally Matched 100%!")

    next_ho_id = generate_sequential_entry_id("HO", df_handover, "entry_id", ho_date)

    b_save, b_reset = st.columns([3, 1])
    with b_save:
        save_ho_clicked = st.button("💾 హ్యాండోవర్ సేవ్ చేయండి / Save Owner Handover", type="primary", use_container_width=True, key="btn_save_ho")
    with b_reset:
        if st.button("🔄 రీసెట్ / Reset", use_container_width=True, key="btn_reset_ho"):
            reset_form_keys(["ho_open", "ho_actual", "ho_amt", "ho_notes"])
            st.rerun()

    if save_ho_clicked:
        with st.spinner("హ్యాండోవర్ వివరాలు సేవ్ అవుతున్నాయి..."):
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
                "notes": ho_notes
            })
            if res.get("status") == "success":
                st.success(res.get("message", "Owner Handover సేవ్ అయింది!"))
                st.rerun()
            else:
                st.error(res.get("message"))

    st.markdown("### 📲 ఓనర్‌కు పంపడానికి WhatsApp డైలీ రిపోర్ట్")
    wa_msg = f"""🏥 *SRI LAKSHMI GAYATRI MEDICALS ({sel_ddmmyyyy})*
👤 Staff: {ho_staff}
==================================
💰 *Opening Cash:* ₹{opening_cash:,.0f}

📥 *COLLECTIONS (Cash | PhonePe):*
• 1. OP Sale: ₹{op_c:,.0f} | ₹{op_p:,.0f}
• 2. Dr Fees: ₹{dr_c:,.0f} | ₹{dr_p:,.0f}
• 3. IP Sale: ₹{ip_c:,.0f} | ₹{ip_p:,.0f}
• *Total In:* Cash ₹{total_cash_in:,.0f} | PhonePe ₹{total_phonepe_in:,.0f}

💸 *OUTFLOWS:*
• 4. Distributor Paid: Cash ₹{dist_c:,.0f} | PhonePe ₹{dist_p:,.0f}
• 5. Expenditure (Cash): ₹{exp_c:,.0f}
==================================
🧮 *Expected Cash:* ₹{expected_cash:,.0f}
✅ *Actual Cash:* ₹{actual_cash:,.0f}
🤝 *Handover to Owner:* ₹{handover_amt:,.0f}
🏦 *Next Day Counter Cash:* ₹{retained_cash:,.0f}
"""
    st.code(wa_msg, language="text")

    if not df_handover.empty:
        st.markdown("#### 📜 Owner Handover ఎంట్రీలు / Owner Handover Entries")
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
            editable_fields=[
                {"name": "date", "label": "తేదీ / Date", "type": "date"},
                {"name": "staff_name", "label": "సిబ్బంది / Staff", "type": "select", "options": STAFF_NAMES},
                {"name": "actual_cash", "label": "అసలు క్యాష్ / Actual Cash (₹)", "type": "float"},
                {"name": "handover_to_owner", "label": "ఓనర్‌కు క్యాష్ / Handover (₹)", "type": "float"},
                {"name": "notes", "label": "నోట్స్ / Notes", "type": "text"},
            ],
            recalc_fn=_recalc_ho,
        )
    render_tab_daily_monthly_reports("handover", "6. Owner Handover", df_handover, ho_date, mode="handover")

# =============================================================================
# TAB 7: 7. Monthly Report
# =============================================================================
elif selected_tab == "7. Monthly Report":
    if not st.session_state.get("owner_unlocked", False):
        st.warning("🔒 **7. Monthly Report** ఓనర్ కోసం మాత్రమే. చూడటానికి Owner PIN ఎంటర్ చేయండి:")
        with st.form("tab7_owner_pin_form"):
            o_pin = st.text_input("Owner PIN", type="password", placeholder="••••")
            o_sub = st.form_submit_button("🔓 Unlock Monthly Report", type="primary")
        if o_sub:
            if str(o_pin or "").strip() == _get_effective_owner_pin() and _get_effective_owner_pin():
                st.session_state["owner_unlocked"] = True
                if not _is_strict_staff_session():
                    st.session_state["auth_role"] = "owner"
                st.rerun()
            else:
                st.error("❌ తప్పు Owner PIN!")
        st.stop()
    rc1, rc2 = st.columns([4, 1])
    with rc1:
        st.subheader("📊 7. Monthly Report (నెలవారీ పూర్తి నివేదిక & అన్ని లావాదేవీలు)")
    with rc2:
        if st.button("🔄 Refresh Data", use_container_width=True):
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

    month_options = ["All Time (అన్ని నెలలు)"] + sorted(list(parsed_months), reverse=True)
    sel_month = st.selectbox("రిపోర్ట్ కాలపరిమితి ఎంచుకోండి (Select Month):", month_options, index=1 if len(month_options) > 1 else 0)

    def filter_by_month(df):
        if df.empty or "date" not in df.columns:
            return df
        if sel_month == "All Time (అన్ని నెలలు)":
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

    st.markdown(f"### 📈 సారాంశం — {sel_month}")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("మొత్తం ఆదాయం (OP+Dr+IP)", f"₹{grand_total_in:,.0f}", delta=f"Cash: ₹{grand_cash_in:,.0f} | UPI: ₹{grand_phonepe_in:,.0f}")
    m2.metric("Distributor Paid (Cash+UPI)", f"₹{(tot_dist_c + tot_dist_p):,.0f}", delta=f"Pending Bal: ₹{tot_dist_bal:,.0f}", delta_color="inverse")
    m3.metric("మొత్తం Cash ఖర్చులు", f"₹{tot_exp_c:,.0f}")
    m4.metric("Owner Handover మొత్తం", f"₹{tot_ho_owner:,.0f}")

    breakdown_df = pd.DataFrame([
        {"విభాగం (Category)": "1. OP Sale", "Cash (₹)": tot_op_c, "PhonePe (₹)": tot_op_p, "మొత్తం (Total ₹)": tot_op_c + tot_op_p, "బ్యాలెన్స్ (Balance ₹)": 0.0},
        {"విభాగం (Category)": "2. Dr Fees", "Cash (₹)": tot_dr_c, "PhonePe (₹)": tot_dr_p, "మొత్తం (Total ₹)": tot_dr_c + tot_dr_p, "బ్యాలెన్స్ (Balance ₹)": 0.0},
        {"విభాగం (Category)": "3. IP Sale (Collections)", "Cash (₹)": tot_ip_c, "PhonePe (₹)": tot_ip_p, "మొత్తం (Total ₹)": tot_ip_c + tot_ip_p, "బ్యాలెన్స్ (Balance ₹)": tot_ip_bal},
        {"విభాగం (Category)": "4. Distributor Payments", "Cash (₹)": tot_dist_c, "PhonePe (₹)": tot_dist_p, "మొత్తం (Total ₹)": tot_dist_c + tot_dist_p, "బ్యాలెన్స్ (Balance ₹)": tot_dist_bal},
        {"విభాగం (Category)": "5. Expenditure (Only Cash)", "Cash (₹)": tot_exp_c, "PhonePe (₹)": 0.0, "మొత్తం (Total ₹)": tot_exp_c, "బ్యాలెన్స్ (Balance ₹)": 0.0},
        {
            "విభాగం (Category)": "GRAND TOTAL",
            "Cash (₹)": tot_op_c + tot_dr_c + tot_ip_c + tot_dist_c + tot_exp_c,
            "PhonePe (₹)": tot_op_p + tot_dr_p + tot_ip_p + tot_dist_p,
            "మొత్తం (Total ₹)": (tot_op_c + tot_op_p) + (tot_dr_c + tot_dr_p) + (tot_ip_c + tot_ip_p) + (tot_dist_c + tot_dist_p) + tot_exp_c,
            "బ్యాలెన్స్ (Balance ₹)": tot_ip_bal + tot_dist_bal,
        },
    ])
    st.dataframe(breakdown_df, use_container_width=True)

    chart_df = pd.DataFrame({
        "విభాగం": ["OP Sale", "Dr Fees", "IP Sale", "Distributor Paid", "Expenditure"],
        "Cash": [tot_op_c, tot_dr_c, tot_ip_c, tot_dist_c, tot_exp_c],
        "PhonePe": [tot_op_p, tot_dr_p, tot_ip_p, tot_dist_p, 0.0]
    })
    fig = px.bar(chart_df, x="విభాగం", y=["Cash", "PhonePe"], barmode="group", title=f"{sel_month} — విభాగాల వారీగా Cash vs PhonePe పోలిక")
    st.plotly_chart(fig, use_container_width=True)

    st.divider()
    st.markdown("### 📑 అన్ని విభాగాల పూర్తి లావాదేవీలు (All Updated Transactions)")
    unified_rows = []
    for _, r in f_op.iterrows():
        unified_rows.append({"Date_Sort": r["date"], "Date": format_ddmmyyyy(r["date"]), "ID": r.get("entry_id",""), "Tab": "1. OP Sale", "Details": r.get("notes", "OP Sale"), "Cash (₹)": r["cash"], "PhonePe (₹)": r["phonepe"], "Total (₹)": r["total"], "Balance (₹)": 0.0, "Staff": r.get("staff_name", "")})
    for _, r in f_dr.iterrows():
        unified_rows.append({"Date_Sort": r["date"], "Date": format_ddmmyyyy(r["date"]), "ID": r.get("entry_id",""), "Tab": "2. Dr Fees", "Details": f"{r.get('doctor_name', '')} {r.get('notes', '')}".strip(), "Cash (₹)": r["cash"], "PhonePe (₹)": r["phonepe"], "Total (₹)": r["total"], "Balance (₹)": 0.0, "Staff": r.get("staff_name", "")})
    for _, r in f_ip.iterrows():
        unified_rows.append({"Date_Sort": r["date"], "Date": format_ddmmyyyy(r["date"]), "ID": r.get("entry_id",""), "Tab": "3. IP Sale", "Details": f"{r.get('patient_name', '')} ({r.get('ip_num', '')} | Room: {r.get('room_num', '')})", "Cash (₹)": r["cash_paid"], "PhonePe (₹)": r["phonepe_paid"], "Total (₹)": r["total_paid"], "Balance (₹)": max(0.0, float(r["balance_amount"])), "Staff": r.get("staff_name", "")})
    for _, r in f_dist.iterrows():
        unified_rows.append({"Date_Sort": r["date"], "Date": format_ddmmyyyy(r["date"]), "ID": r.get("txn_id",""), "Tab": "4. Distributor", "Details": f"{r.get('distributor_name', '')} (Bill: {r.get('bill_no', '')} | Stock: ₹{r['stock_amount']:,.0f})", "Cash (₹)": r["paid_cash"], "PhonePe (₹)": r["paid_phonepe"], "Total (₹)": r["total_paid"], "Balance (₹)": max(0.0, float(r["balance_amount"])), "Staff": r.get("staff_name", "")})
    for _, r in f_exp.iterrows():
        unified_rows.append({"Date_Sort": r["date"], "Date": format_ddmmyyyy(r["date"]), "ID": r.get("entry_id",""), "Tab": "5. Expendature", "Details": f"{r.get('category', '')} - {r.get('notes', '')}", "Cash (₹)": r["cash_amount"], "PhonePe (₹)": 0.0, "Total (₹)": r["cash_amount"], "Balance (₹)": 0.0, "Staff": r.get("staff_name", "")})
    for _, r in f_ho.iterrows():
        unified_rows.append({"Date_Sort": r["date"], "Date": format_ddmmyyyy(r["date"]), "ID": r.get("entry_id",""), "Tab": "6. Owner Handover", "Details": f"Handover: ₹{r['handover_to_owner']:,.0f} | Counter Retained: ₹{r['retained_in_counter']:,.0f}", "Cash (₹)": r["handover_to_owner"], "PhonePe (₹)": 0.0, "Total (₹)": r["handover_to_owner"], "Balance (₹)": 0.0, "Staff": r.get("staff_name", "")})

    if unified_rows:
        df_unified = pd.DataFrame(unified_rows)
        def _u_key(r):
            yr_n, seq_n, is_yr_seq = _extract_year_and_seq(r.get("ID", ""), r.get("Date_Sort", ""))
            return (str(r.get("Date_Sort", "")), 0 if is_yr_seq else 1, yr_n, seq_n, str(r.get("ID", "")))
        df_unified["_uk"] = df_unified.apply(_u_key, axis=1)
        df_unified = df_unified.sort_values(by="_uk", ascending=True).drop(columns=["Date_Sort", "_uk"]).reset_index(drop=True)
        if "ID" in df_unified.columns:
            df_unified["ID"] = [
                format_short_id(v, date_str="", idx_one_based=k + 1)
                for k, v in enumerate(df_unified["ID"])
            ]
        st.dataframe(df_unified, use_container_width=True)
        
        render_report_downloads(
            f"overall_{sel_month}",
            f"SLGM_Report_{sel_month}",
            df_unified,
            summary_rows=breakdown_df.to_dict("records"),
        )
        full_wb = build_excel_bytes(
            {
                "1_OP_Sale": append_grand_total_row(f_op),
                "2_Dr_Fees": append_grand_total_row(f_dr),
                "3_IP_Sale": append_grand_total_row(f_ip),
                "4_Distributor": append_grand_total_row(f_dist),
                "5_Expendature": append_grand_total_row(f_exp),
                "6_Handover": append_grand_total_row(f_ho),
            },
            summary_rows=breakdown_df.to_dict("records"),
        )
        if full_wb is not None:
            st.download_button(
                label=f"📦 Download All Sheets Workbook (SLGM_All_Sheets_{sel_month}.xlsx)",
                data=full_wb,
                file_name=f"SLGM_All_Sheets_{sel_month}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
                key=f"dl_full_wb_{sel_month}",
            )
    else:
        st.info("ఎంచుకున్న కాలపరిమితిలో ఇంకా లావాదేవీలు నమోదు కాలేదు.")

    st.divider()
    st.subheader("🕵️ ఎంట్రీ మార్పుల హిస్టరీ / Edit & Delete Audit Log")
    if df_audit is not None and not df_audit.empty:
        aud_disp = df_audit.copy()
        if sel_month != "All Time (అన్ని నెలలు)" and "timestamp" in aud_disp.columns:
            aud_m = aud_disp[aud_disp["timestamp"].astype(str).str.startswith(sel_month)]
            if not aud_m.empty:
                aud_disp = aud_m
        aud_disp = aud_disp.iloc[::-1].reset_index(drop=True)
        st.dataframe(aud_disp, use_container_width=True)
    else:
        st.info("ఇంకా ఎడిట్ / డిలీట్ మార్పుల లాగ్‌లు నమోదు కాలేదు.")

    st.divider()
    st.subheader("🤖 Gemini AI అకౌంటెంట్ ఆడిట్")
    if st.button("✨ AI ఆడిట్ రిపోర్ట్ తయారు చేయండి", type="primary"):
        with st.spinner("Gemini AI మొత్తం లెక్కలను పరిశీలిస్తోంది..."):
            prompt = f"""
            నీవు Sri Lakshmi Gayatri Medicals హాస్పిటల్ ఫార్మసీ ఆడిటర్‌వి. క్రింది {sel_month} నెల డేటా ఆధారంగా ఓనర్‌కు స్పష్టమైన తెలుగులో ఆడిట్ రిపోర్ట్ ఇవ్వండి:
            - OP Sale: Cash ₹{tot_op_c:,.0f}, PhonePe ₹{tot_op_p:,.0f}
            - Dr Fees: Cash ₹{tot_dr_c:,.0f}, PhonePe ₹{tot_dr_p:,.0f}
            - IP Sale: Cash ₹{tot_ip_c:,.0f}, PhonePe ₹{tot_ip_p:,.0f}, Pending IP Balance ₹{tot_ip_bal:,.0f}
            - Distributor Stock: ₹{tot_dist_stock:,.0f}, Paid Cash: ₹{tot_dist_c:,.0f}, Paid PhonePe: ₹{tot_dist_p:,.0f}, Pending Balance: ₹{tot_dist_bal:,.0f}
            - Cash Expenditure: ₹{tot_exp_c:,.0f}
            - Owner Handover: ₹{tot_ho_owner:,.0f}
            ముఖ్య అంశాలు, పెండింగ్ బ్యాలెన్స్‌లు మరియు 3 ఆర్థిక సలహాలు ఇవ్వండి.
            """
            st.markdown(ask_gemini_ai(prompt))
