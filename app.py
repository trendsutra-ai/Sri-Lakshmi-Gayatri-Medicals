import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import base64
import os
from datetime import date, datetime
from google import genai

# -----------------------------------------------------------------------------
# 1. PAGE CONFIG
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Sri Lakshmi Gayatri Medicals — Accounts & Expenditure",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# -----------------------------------------------------------------------------
# 2. CUSTOM CSS (Centered Large Heading, Clean UI, Hide Share/Star/Pencil Icons)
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

    /* Banner Styling - Heading మధ్యలో (Center) & పెద్దదిగా ఒకే లైన్‌లో */
    .top-banner {
        background: linear-gradient(135deg, #0d9488 0%, #115e59 100%);
        padding: 1.25rem 1.5rem;
        border-radius: 14px;
        color: white;
        margin-bottom: 1.1rem;
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 18px;
        box-shadow: 0 4px 14px rgba(13, 148, 136, 0.25);
        text-align: center;
    }
    .banner-text-box {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        min-width: 0;
    }
    .banner-title {
        margin: 0;
        color: #ffffff;
        font-size: clamp(1.45rem, 3vw, 2.35rem);
        font-weight: 800;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
        line-height: 1.2;
        letter-spacing: 0.4px;
    }
    .banner-subtitle {
        margin: 6px 0 0 0;
        color: #e0f2fe;
        font-size: clamp(0.95rem, 1.4vw, 1.15rem);
        font-weight: 500;
        letter-spacing: 0.4px;
    }

    /* 7 Tabs Radio Pills Styling */
    div[role="radiogroup"] {
        flex-wrap: wrap;
        gap: 8px;
        background-color: rgba(13, 148, 136, 0.06);
        padding: 10px;
        border-radius: 10px;
        border: 1px solid rgba(13, 148, 136, 0.2);
    }
    div[role="radiogroup"] label {
        padding: 6px 12px !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
    }

    /* Placeholder (0.00 watermark) మరింత స్పష్టంగా కనిపించేలా */
    input::placeholder {
        opacity: 0.45 !important;
        font-style: italic;
    }

    /* Buttons & Metrics */
    .stButton>button {
        border-radius: 8px;
        font-weight: 600;
        padding: 0.5rem 1rem;
    }
    [data-testid="stMetricValue"] {
        font-size: 1.55rem !important;
        font-weight: 700 !important;
    }
</style>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# 3. LOGO & CENTERED HEADER BANNER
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
    f'style="width:64px;height:64px;object-fit:contain;border-radius:12px;background:#ffffff;padding:5px;flex-shrink:0;" />'
    if logo_src
    else '<div style="width:64px;height:64px;border-radius:12px;background:#ffffff;color:#0f766e;display:flex;align-items:center;justify-content:center;font-size:30px;font-weight:bold;flex-shrink:0;">🏥</div>'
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
STAFF_NAMES = st.secrets.get("STAFF_NAMES", ["Hemachandra", "Staff 2"])

def call_backend(payload: dict):
    if not APPS_SCRIPT_URL:
        return {"status": "error", "message": "APPS_SCRIPT_URL సెట్ చేయబడలేదు (Streamlit Secrets చెక్ చేయండి)."}
    try:
        resp = requests.post(APPS_SCRIPT_URL, json=payload, timeout=25)
        return resp.json()
    except Exception as e:
        return {"status": "error", "message": f"కనెక్షన్ ఎర్రర్: {str(e)}"}

def ask_gemini_ai(prompt_text: str):
    # Secrets లో ఉన్న keys నుండి ఖాళీ strings తొలగించి clean చేయడం
    valid_keys = [str(k).strip() for k in GEMINI_KEYS if str(k).strip() and "YOUR_" not in str(k)]
    if not valid_keys:
        return "⚠️ Streamlit Secrets లో సరైన GEMINI_KEYS ఇవ్వబడలేదు. దయచేసి Google AI Studio నుండి పొందిన సరైన API Key ని Secrets లో చేర్చండి."
    last_err = ""
    for key in valid_keys:
        try:
            client = genai.Client(api_key=key)
            res = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt_text
            )
            return res.text
        except Exception as e:
            last_err = str(e)
            continue
    return f"⚠️ AI రిపోర్ట్ విఫలమైంది (API Key చెక్ చేయండి): {last_err}"

def amount_input(label: str, key: str, default_val: float = None) -> float:
    """0.00 లైట్ వాటర్‌మార్క్‌తో సులభంగా అమౌంట్ టైప్ చేసే బాక్స్"""
    init_str = f"{default_val:.2f}" if (default_val is not None and default_val > 0) else ""
    raw_val = st.text_input(label, value=init_str, placeholder="0.00", key=key)
    cleaned = str(raw_val).replace(",", "").strip()
    if not cleaned:
        return 0.0
    try:
        num = float(cleaned)
        return max(0.0, num)
    except ValueError:
        st.caption("⚠️ దయచేసి అంకెలు (Numbers) మాత్రమే టైప్ చేయండి.")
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

def render_delete_section(sheet_name: str, df: pd.DataFrame, id_col: str, label_builder):
    """ఏ ట్యాబ్ నుండైనా తప్పు ఎంట్రీని Google Sheet నుండి కూడా డిలీట్ చేసే విభాగం"""
    if df.empty or id_col not in df.columns:
        return
    with st.expander("🗑️ తప్పు ఎంట్రీని తొలగించండి (Delete Wrong Entry from App & Google Sheet)"):
        df_rev = df.iloc[::-1].copy()
        options_map = {}
        for _, r in df_rev.iterrows():
            eid = str(r.get(id_col, "")).strip()
            if eid:
                options_map[label_builder(r)] = eid
        if not options_map:
            st.info("తొలగించడానికి ఎంట్రీ ఐడీలు లేవు.")
            return
        sel_label = st.selectbox("తొలగించాల్సిన ఎంట్రీని ఎంచుకోండి:", list(options_map.keys()), key=f"del_sel_{sheet_name}")
        target_id = options_map[sel_label]
        confirm_del = st.checkbox(f"అవును, ఈ ఎంట్రీని ({target_id}) Google Sheet నుండి శాశ్వతంగా తొలగించండి", key=f"del_chk_{sheet_name}")
        if st.button("🗑️ Delete Entry", type="secondary", key=f"del_btn_{sheet_name}"):
            if not confirm_del:
                st.warning("దయచేసి ముందుగా పై చెక్‌బాక్స్ టిక్ చేయండి.")
            else:
                with st.spinner("Google Sheet నుండి తొలగించబడుతోంది..."):
                    res = call_backend({
                        "action": "delete_entry",
                        "sheet_name": sheet_name,
                        "entry_id": target_id
                    })
                    if res.get("status") == "success":
                        st.success(res.get("message", "ఎంట్రీ తొలగించబడింది!"))
                        st.rerun()
                    else:
                        st.error(res.get("message"))

# -----------------------------------------------------------------------------
# 5. FETCH LIVE DATA FROM GOOGLE SHEETS
# -----------------------------------------------------------------------------
all_res = call_backend({"action": "get_all_data"})

if all_res.get("status") == "success":
    df_op = safe_df(all_res.get("op_sales", []), ["entry_id", "date", "staff_name", "cash", "phonepe", "total", "notes"])
    df_dr = safe_df(all_res.get("dr_fees", []), ["entry_id", "date", "staff_name", "doctor_name", "cash", "phonepe", "total", "notes"])
    df_ip = safe_df(all_res.get("ip_sales", []), ["entry_id", "date", "staff_name", "patient_name", "ip_num", "room_num", "admit_date", "discharge_date", "total_amount", "cash_paid", "phonepe_paid", "total_paid", "balance_amount", "notes"])
    df_dist = safe_df(all_res.get("dist_txns", []), ["txn_id", "date", "staff_name", "distributor_name", "bill_no", "txn_type", "stock_amount", "paid_cash", "paid_phonepe", "total_paid", "balance_amount", "notes"])
    df_exp = safe_df(all_res.get("expenditures", []), ["entry_id", "date", "staff_name", "category", "cash_amount", "notes"])
    df_handover = safe_df(all_res.get("handovers", []), ["entry_id", "date", "staff_name", "opening_cash", "total_cash_in", "total_phonepe_in", "total_cash_out", "expected_cash", "actual_cash", "handover_to_owner", "retained_in_counter", "notes"])
else:
    df_op = safe_df([], ["entry_id", "date", "staff_name", "cash", "phonepe", "total", "notes"])
    df_dr = safe_df([], ["entry_id", "date", "staff_name", "doctor_name", "cash", "phonepe", "total", "notes"])
    df_ip = safe_df([], ["entry_id", "date", "staff_name", "patient_name", "ip_num", "room_num", "admit_date", "discharge_date", "total_amount", "cash_paid", "phonepe_paid", "total_paid", "balance_amount", "notes"])
    df_dist = safe_df([], ["txn_id", "date", "staff_name", "distributor_name", "bill_no", "txn_type", "stock_amount", "paid_cash", "paid_phonepe", "total_paid", "balance_amount", "notes"])
    df_exp = safe_df([], ["entry_id", "date", "staff_name", "category", "cash_amount", "notes"])
    df_handover = safe_df([], ["entry_id", "date", "staff_name", "opening_cash", "total_cash_in", "total_phonepe_in", "total_cash_out", "expected_cash", "actual_cash", "handover_to_owner", "retained_in_counter", "notes"])

df_op = to_num(df_op, ["cash", "phonepe", "total"])
df_dr = to_num(df_dr, ["cash", "phonepe", "total"])
df_ip = to_num(df_ip, ["total_amount", "cash_paid", "phonepe_paid", "total_paid", "balance_amount"])
df_dist = to_num(df_dist, ["stock_amount", "paid_cash", "paid_phonepe", "total_paid", "balance_amount"])
df_exp = to_num(df_exp, ["cash_amount"])
df_handover = to_num(df_handover, ["opening_cash", "total_cash_in", "total_phonepe_in", "total_cash_out", "expected_cash", "actual_cash", "handover_to_owner", "retained_in_counter"])

# -----------------------------------------------------------------------------
# 6. NAVIGATION — 7 TABS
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

selected_tab = st.radio(
    "విభాగాన్ని ఎంచుకోండి :",
    TABS,
    horizontal=True
)

st.divider()

# =============================================================================
# TAB 1: 1. OP Sale
# =============================================================================
if selected_tab == "1. OP Sale":
    st.subheader("💊 1. OP Sale (ఔట్ పేషెంట్ మందుల అమ్మకాలు)")
    
    c1, c2 = st.columns(2)
    with c1:
        op_date = st.date_input("తేదీ (Date - DD/MM/YYYY)*", value=date.today(), format="DD/MM/YYYY", key="op_date")
        op_cash = amount_input("Cash (క్యాష్ వసూళ్లు ₹)", key="op_cash")
    with c2:
        op_staff = st.selectbox("Staff Name (ఎంట్రీ చేసిన వారు)", STAFF_NAMES, key="op_staff")
        op_phonepe = amount_input("PhonePe / UPI (ఆన్‌లైన్ వసూళ్లు ₹)", key="op_phonepe")
    
    op_notes = st.text_input("వివరాలు / రిమార్క్స్ (Optional)", placeholder="ఉదా: మార్నింగ్ & ఈవెనింగ్ OP సేల్స్", key="op_notes")
    op_total = op_cash + op_phonepe

    # ఎంచుకున్న తేదీకి ఇప్పటికే సేవ్ అయిన మొత్తం + తాజా ఎంట్రీ కలిపి చూపించడం
    sel_iso = to_iso_date(op_date)
    prev_op_today = float(df_op[df_op["date"].astype(str) == sel_iso]["total"].sum()) if not df_op.empty else 0.0
    updated_op_today = prev_op_today + op_total

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("ప్రస్తుత Cash", f"₹{op_cash:,.2f}")
    m2.metric("ప్రస్తుత PhonePe", f"₹{op_phonepe:,.2f}")
    m3.metric("ఈ ఎంట్రీ మొత్తం", f"₹{op_total:,.2f}")
    m4.metric(f"{format_ddmmyyyy(sel_iso)} అప్‌డేట్ టోటల్", f"₹{updated_op_today:,.2f}", delta=f"+₹{op_total:,.2f}" if op_total > 0 else None)

    if st.button("💾 OP Sale సేవ్ చేయండి", type="primary", use_container_width=True):
        if not op_date:
            st.warning("దయచేసి తేదీ (Date) తప్పనిసరిగా ఎంచుకోండి!")
        elif op_total <= 0:
            st.warning("దయచేసి Cash లేదా PhonePe మొత్తం ఎంటర్ చేయండి.")
        else:
            with st.spinner("సేవ్ అవుతోంది..."):
                res = call_backend({
                    "action": "add_op_sale",
                    "date": sel_iso,
                    "staff_name": op_staff,
                    "cash": op_cash,
                    "phonepe": op_phonepe,
                    "total": op_total,
                    "notes": op_notes
                })
                if res.get("status") == "success":
                    st.success(f"✅ సేవ్ అయింది! {format_ddmmyyyy(sel_iso)} తేదీ మొత్తం OP Sale: ₹{updated_op_today:,.2f}")
                    st.rerun()
                else:
                    st.error(res.get("message"))

    if not df_op.empty:
        st.markdown("#### 📜 ఇటీవలి OP Sale ఎంట్రీలు")
        disp_op = df_op.sort_values(by="entry_id", ascending=False).copy()
        disp_op["date"] = disp_op["date"].apply(format_ddmmyyyy)
        st.dataframe(disp_op, use_container_width=True)
        render_delete_section(
            "OP_Sales", df_op, "entry_id",
            lambda r: f"{format_ddmmyyyy(r['date'])} | Cash: ₹{r['cash']:,.0f} | PhonePe: ₹{r['phonepe']:,.0f} | Total: ₹{r['total']:,.0f} ({r['entry_id']})"
        )

# =============================================================================
# TAB 2: 2. Dr Fees
# =============================================================================
elif selected_tab == "2. Dr Fees":
    st.subheader("🩺 2. Dr Fees (డాక్టర్ కన్సల్టేషన్ ఫీజులు)")
    
    c1, c2 = st.columns(2)
    with c1:
        dr_date = st.date_input("తేదీ (Date - DD/MM/YYYY)*", value=date.today(), format="DD/MM/YYYY", key="dr_date")
        dr_name = st.text_input("డాక్టర్ పేరు (Doctor Name - Optional)", placeholder="ఉదా: Dr. రమేష్ గారు", key="dr_name")
        dr_cash = amount_input("Cash (క్యాష్ వసూళ్లు ₹)", key="dr_cash")
    with c2:
        dr_staff = st.selectbox("Staff Name (ఎంట్రీ చేసిన వారు)", STAFF_NAMES, key="dr_staff")
        dr_notes = st.text_input("వివరాలు / OP కౌంట్ (Optional)", placeholder="ఉదా: 25 మంది పేషెంట్లు", key="dr_notes")
        dr_phonepe = amount_input("PhonePe / UPI (ఆన్‌లైన్ వసూళ్లు ₹)", key="dr_phonepe")

    dr_total = dr_cash + dr_phonepe
    sel_iso = to_iso_date(dr_date)
    prev_dr_today = float(df_dr[df_dr["date"].astype(str) == sel_iso]["total"].sum()) if not df_dr.empty else 0.0
    updated_dr_today = prev_dr_today + dr_total

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("ప్రస్తుత Cash", f"₹{dr_cash:,.2f}")
    m2.metric("ప్రస్తుత PhonePe", f"₹{dr_phonepe:,.2f}")
    m3.metric("ఈ ఎంట్రీ మొత్తం", f"₹{dr_total:,.2f}")
    m4.metric(f"{format_ddmmyyyy(sel_iso)} అప్‌డేట్ టోటల్", f"₹{updated_dr_today:,.2f}", delta=f"+₹{dr_total:,.2f}" if dr_total > 0 else None)

    if st.button("💾 Dr Fees సేవ్ చేయండి", type="primary", use_container_width=True):
        if not dr_date:
            st.warning("దయచేసి తేదీ (Date) తప్పనిసరిగా ఎంచుకోండి!")
        elif dr_total <= 0:
            st.warning("దయచేసి Cash లేదా PhonePe మొత్తం ఎంటర్ చేయండి.")
        else:
            with st.spinner("సేవ్ అవుతోంది..."):
                res = call_backend({
                    "action": "add_dr_fee",
                    "date": sel_iso,
                    "staff_name": dr_staff,
                    "doctor_name": dr_name,
                    "cash": dr_cash,
                    "phonepe": dr_phonepe,
                    "total": dr_total,
                    "notes": dr_notes
                })
                if res.get("status") == "success":
                    st.success(f"✅ సేవ్ అయింది! {format_ddmmyyyy(sel_iso)} తేదీ మొత్తం Dr Fees: ₹{updated_dr_today:,.2f}")
                    st.rerun()
                else:
                    st.error(res.get("message"))

    if not df_dr.empty:
        st.markdown("#### 📜 ఇటీవలి Dr Fees ఎంట్రీలు")
        disp_dr = df_dr.sort_values(by="entry_id", ascending=False).copy()
        disp_dr["date"] = disp_dr["date"].apply(format_ddmmyyyy)
        st.dataframe(disp_dr, use_container_width=True)
        render_delete_section(
            "Dr_Fees", df_dr, "entry_id",
            lambda r: f"{format_ddmmyyyy(r['date'])} | {r.get('doctor_name','Dr')} | Cash: ₹{r['cash']:,.0f} | PhonePe: ₹{r['phonepe']:,.0f} ({r['entry_id']})"
        )

# =============================================================================
# TAB 3: 3. IP Sale (PATIENT DROPDOWN + FULL PATIENT HISTORY + COMPULSORY DATE)
# =============================================================================
elif selected_tab == "3. IP Sale":
    st.subheader("🛏️ 3. IP Sale (ఇన్-పేషెంట్ బిల్లులు & పేమెంట్స్)")

    # పాత పేషెంట్ల డేటా నుండి డ్రాప్‌డౌన్ జాబితా తయారు చేయడం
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

    # పాత పేషెంట్ సెలెక్ట్ చేస్తే వారి పూర్తి హిస్టరీ & టోటల్ అప్‌డేట్ బ్యాలెన్స్ చూపించడం
    prev_pat_bill = 0.0
    prev_pat_paid = 0.0
    prev_pat_bal = 0.0
    if is_existing_pat:
        sel_info = patient_records[selected_patient_opt]
        pat_hist = df_ip[
            (df_ip["ip_num"].astype(str).str.strip() == sel_info["ip_num"]) &
            (df_ip["patient_name"].astype(str).str.strip() == sel_info["patient_name"])
        ].copy()
        prev_pat_bill = float(pat_hist["total_amount"].sum())
        prev_pat_paid = float(pat_hist["total_paid"].sum())
        prev_pat_bal = prev_pat_bill - prev_pat_paid

        st.markdown(f"#### 📂 పేషెంట్ పూర్తి హిస్టరీ: **{sel_info['patient_name']}** (IP No: `{sel_info['ip_num']}` | Room: `{sel_info['room_num']}`)")
        h1, h2, h3 = st.columns(3)
        h1.metric("ఇప్పటివరకు మొత్తం బిల్లు", f"₹{prev_pat_bill:,.2f}")
        h2.metric("ఇప్పటివరకు కట్టిన మొత్తం", f"₹{prev_pat_paid:,.2f}")
        h3.metric("ఇప్పటివరకు ఉన్న బ్యాలెన్స్", f"₹{prev_pat_bal:,.2f}")

        disp_hist = pat_hist.copy()
        disp_hist["date"] = disp_hist["date"].apply(format_ddmmyyyy)
        disp_hist["admit_date"] = disp_hist["admit_date"].apply(format_ddmmyyyy)
        st.dataframe(disp_hist, use_container_width=True)
        st.divider()

    c1, c2, c3 = st.columns(3)
    with c1:
        ip_entry_date = st.date_input("పేమెంట్ / ఎంట్రీ తేదీ (Date - DD/MM/YYYY)*", value=date.today(), format="DD/MM/YYYY", key="ip_entry_date")
        if is_existing_pat:
            patient_name = st.text_input("Patient Name (పేషెంట్ పేరు)*", value=patient_records[selected_patient_opt]["patient_name"], key="ip_p_name_ex")
            ip_num = st.text_input("IP Number (IP నంబర్)*", value=patient_records[selected_patient_opt]["ip_num"], key="ip_num_ex")
        else:
            patient_name = st.text_input("Patient Name (పేషెంట్ పేరు)*", placeholder="ఉదా: K. వెంకటేశ్వరరావు", key="ip_p_name_new")
            ip_num = st.text_input("IP Number (IP నంబర్)*", placeholder="ఉదా: IP-2026-104", key="ip_num_new")

    with c2:
        ip_staff = st.selectbox("Staff Name (ఎంట్రీ చేసిన వారు)", STAFF_NAMES, key="ip_staff")
        if is_existing_pat:
            room_num = st.text_input("Room Number (రూమ్ నంబర్)", value=patient_records[selected_patient_opt]["room_num"], key="ip_room_ex")
            try:
                adm_default = datetime.strptime(patient_records[selected_patient_opt]["admit_date"], "%Y-%m-%d").date()
            except Exception:
                adm_default = date.today()
            admit_date = st.date_input("Admit Date (చేరిన తేదీ - DD/MM/YYYY)", value=adm_default, format="DD/MM/YYYY", key="admit_date_ex")
        else:
            room_num = st.text_input("Room Number (రూమ్ నంబర్)", placeholder="ఉదా: Room 206", key="ip_room_new")
            admit_date = st.date_input("Admit Date (చేరిన తేదీ - DD/MM/YYYY)", value=date.today(), format="DD/MM/YYYY", key="admit_date_new")

    with c3:
        has_discharged = st.checkbox("డిశ్చార్జ్ అయ్యారా? (Discharged?)", value=False, key="has_discharged")
        if has_discharged:
            d_obj = st.date_input("Discharge Date (డిశ్చార్జ్ తేదీ - DD/MM/YYYY)", value=date.today(), format="DD/MM/YYYY", key="discharge_date")
            discharge_date = to_iso_date(d_obj)
        else:
            discharge_date = "Admitted"
        ip_notes = st.text_input("వివరాలు / రిమార్క్స్", placeholder="ఉదా: మందుల బిల్లు / అడ్వాన్స్ పేమెంట్", key="ip_notes")

    st.markdown("#### 💳 Payments వివరాలు (Cash & PhonePe)")
    p1, p2, p3 = st.columns(3)
    with p1:
        ip_total_bill = amount_input("ఈ బిల్లు మొత్తం (Bill Amount ₹)", key="ip_total_bill")
    with p2:
        ip_cash_paid = amount_input("Paid — Cash (కట్టిన క్యాష్ ₹)", key="ip_cash_paid")
    with p3:
        ip_phonepe_paid = amount_input("Paid — PhonePe (కట్టిన PhonePe ₹)", key="ip_phonepe_paid")

    ip_total_paid = ip_cash_paid + ip_phonepe_paid
    ip_balance = ip_total_bill - ip_total_paid
    new_overall_pat_bal = prev_pat_bal + ip_balance

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("ఈ బిల్లు మొత్తం", f"₹{ip_total_bill:,.2f}")
    k2.metric("ఈసారి కట్టినది (Paid)", f"₹{ip_total_paid:,.2f}", delta=f"Cash: ₹{ip_cash_paid:,.0f} | UPI: ₹{ip_phonepe_paid:,.0f}")
    k3.metric("ఈ ఎంట్రీ బ్యాలెన్స్", f"₹{ip_balance:,.2f}")
    k4.metric("పేషెంట్ మొత్తం అప్‌డేట్ బ్యాలెన్స్", f"₹{new_overall_pat_bal:,.2f}")

    if st.button("💾 IP Sale ఎంట్రీ సేవ్ చేయండి", type="primary", use_container_width=True):
        if not ip_entry_date:
            st.warning("దయచేసి తేదీ (Date) తప్పనిసరిగా ఎంచుకోండి!")
        elif not patient_name.strip() or not ip_num.strip():
            st.warning("దయచేసి Patient Name మరియు IP Number తప్పనిసరిగా ఎంటర్ చేయండి!")
        elif ip_total_bill <= 0 and ip_total_paid <= 0:
            st.warning("దయచేసి Bill Amount లేదా Paid Amount ఎంటర్ చేయండి!")
        else:
            with st.spinner("IP Sale సేవ్ అవుతోంది..."):
                res = call_backend({
                    "action": "add_ip_sale",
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
                    st.success(f"✅ IP Sale సేవ్ అయింది! {patient_name} అప్‌డేట్ బ్యాలెన్స్: ₹{new_overall_pat_bal:,.2f}")
                    st.rerun()
                else:
                    st.error(res.get("message"))

    if not df_ip.empty:
        st.markdown("#### 📋 అన్ని IP పేషెంట్ల బిల్లు & బ్యాలెన్స్ జాబితా")
        disp_ip = df_ip.sort_values(by="entry_id", ascending=False).copy()
        disp_ip["date"] = disp_ip["date"].apply(format_ddmmyyyy)
        disp_ip["admit_date"] = disp_ip["admit_date"].apply(format_ddmmyyyy)
        disp_ip["discharge_date"] = disp_ip["discharge_date"].apply(format_ddmmyyyy)
        st.dataframe(disp_ip, use_container_width=True)
        render_delete_section(
            "IP_Sales", df_ip, "entry_id",
            lambda r: f"{format_ddmmyyyy(r['date'])} | {r['patient_name']} ({r['ip_num']}) | Paid: ₹{r['total_paid']:,.0f} ({r['entry_id']})"
        )

# =============================================================================
# TAB 4: 4. Distributor payments (HISTORY ON SELECT + COMPULSORY DATE + DELETE)
# =============================================================================
elif selected_tab == "4. Distributor payments":
    st.subheader("🚚 4. Distributor payments (స్టాక్ బిల్లులు & చెల్లింపులు)")

    if "custom_distributors" not in st.session_state:
        st.session_state["custom_distributors"] = []

    sheet_dists = sorted(df_dist["distributor_name"].dropna().astype(str).unique().tolist()) if not df_dist.empty else []
    all_dists = sorted(list(set([d.strip().upper() for d in (sheet_dists + st.session_state["custom_distributors"]) if d.strip()])))

    # కొత్త డిస్ట్రిబ్యూటర్ పేరు యాడ్ చేసే ఆప్షన్
    with st.expander("➕ కొత్త Distributor Name యాడ్ చేయండి (Add New Distributor)", expanded=False):
        nc1, nc2 = st.columns([3, 1])
        with nc1:
            new_dist_input = st.text_input("కొత్త డిస్ట్రిబ్యూటర్ పేరు టైప్ చేయండి", placeholder="ఉదా: SRI BALAJI PHARMA DISTRIBUTORS", key="new_dist_box")
        with nc2:
            st.write("")
            st.write("")
            if st.button("➕ పేరు యాడ్ చేయండి", use_container_width=True):
                clean_name = new_dist_input.strip().upper()
                if clean_name:
                    if clean_name not in st.session_state["custom_distributors"]:
                        st.session_state["custom_distributors"].append(clean_name)
                    st.success(f"'{clean_name}' జాబితాలో చేర్చబడింది! కింద డ్రాప్‌డౌన్‌లో ఎంచుకోండి.")
                else:
                    st.warning("దయచేసి పేరు టైప్ చేయండి.")

    dist_options = ["+ కొత్త డిస్ట్రిబ్యూటర్ టైప్ చేయండి"] + all_dists
    selected_dist = st.selectbox("Distributor Name ఎంచుకోండి*", dist_options, index=1 if len(all_dists) > 0 else 0, key="dist_select_box")

    if selected_dist == "+ కొత్త డిస్ట్రిబ్యూటర్ టైప్ చేయండి":
        dist_name = st.text_input("డిస్ట్రిబ్యూటర్ పేరు*", placeholder="ఉదా: APOLLO PHARMA", key="new_dist_inline").strip().upper()
    else:
        dist_name = selected_dist

    # ఎంచుకున్న డిస్ట్రిబ్యూటర్ పూర్తి హిస్టరీ & పాత బ్యాలెన్స్ చూపించడం
    prev_dist_stock = 0.0
    prev_dist_paid = 0.0
    prev_dist_bal = 0.0
    if dist_name and not df_dist.empty:
        d_hist = df_dist[df_dist["distributor_name"].astype(str).str.upper() == dist_name].copy()
        if not d_hist.empty:
            prev_dist_stock = float(d_hist["stock_amount"].sum())
            prev_dist_paid = float(d_hist["total_paid"].sum())
            prev_dist_bal = prev_dist_stock - prev_dist_paid

            st.markdown(f"#### 📂 **{dist_name}** — పూర్తి ఖాతా హిస్టరీ")
            dh1, dh2, dh3 = st.columns(3)
            dh1.metric("ఇప్పటివరకు మొత్తం స్టాక్", f"₹{prev_dist_stock:,.2f}")
            dh2.metric("ఇప్పటివరకు కట్టినది", f"₹{prev_dist_paid:,.2f}")
            dh3.metric("ఇప్పటివరకు మిగిలిన బాకీ", f"₹{prev_dist_bal:,.2f}")

            disp_d_hist = d_hist.sort_values(by="txn_id", ascending=False).copy()
            disp_d_hist["date"] = disp_d_hist["date"].apply(format_ddmmyyyy)
            st.dataframe(disp_d_hist, use_container_width=True)
            st.divider()

    c1, c2, c3 = st.columns(3)
    with c1:
        d_date = st.date_input("పేమెంట్ / బిల్లు తేదీ (Date - DD/MM/YYYY)*", value=date.today(), format="DD/MM/YYYY", key="d_date")
        d_staff = st.selectbox("Staff Name", STAFF_NAMES, key="d_staff")
    with c2:
        bill_no = st.text_input("ఇన్‌వాయిస్ / బిల్ నంబర్", placeholder="INV-2045", key="d_bill")
        stock_amt = amount_input("Stock Amount (కొన్న స్టాక్ బిల్లు మొత్తం ₹)", key="d_stock")
        d_notes = st.text_input("వివరాలు / రిమార్క్స్", placeholder="ఉదా: కొత్త స్టాక్ / పాత బాకీ చెల్లింపు", key="d_notes")
    with c3:
        paid_cash = amount_input("Paid Amount — Cash (క్యాష్ చెల్లింపు ₹)", key="d_cash")
        paid_phonepe = amount_input("Paid Amount — PhonePe (ఆన్‌లైన్ చెల్లింపు ₹)", key="d_phonepe")

    total_paid_now = paid_cash + paid_phonepe
    bal_now = stock_amt - total_paid_now
    updated_dist_bal = prev_dist_bal + bal_now

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Stock Amount", f"₹{stock_amt:,.2f}")
    m2.metric("Paid Amount (Cash + UPI)", f"₹{total_paid_now:,.2f}")
    m3.metric("ఈ బిల్లు తేడా", f"₹{bal_now:,.2f}")
    m4.metric(f"{dist_name or 'Distributor'} అప్‌డేట్ బ్యాలెన్స్", f"₹{updated_dist_bal:,.2f}")

    if st.button("💾 Distributor Payment సేవ్ చేయండి", type="primary", use_container_width=True):
        if not d_date:
            st.warning("దయచేసి తేదీ (Date) తప్పనిసరిగా ఎంచుకోండి!")
        elif not dist_name:
            st.warning("దయచేసి Distributor Name ఎంటర్ చేయండి!")
        elif stock_amt <= 0 and total_paid_now <= 0:
            st.warning("దయచేసి Stock Amount లేదా Paid Amount ఎంటర్ చేయండి!")
        else:
            if dist_name not in st.session_state["custom_distributors"]:
                st.session_state["custom_distributors"].append(dist_name)
            with st.spinner("సేవ్ అవుతోంది..."):
                res = call_backend({
                    "action": "add_dist_txn",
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
                    st.success(f"✅ సేవ్ అయింది! {dist_name} తాజా బ్యాలెన్స్: ₹{updated_dist_bal:,.2f}")
                    st.rerun()
                else:
                    st.error(res.get("message"))

    st.divider()
    st.subheader("📋 డిస్ట్రిబ్యూటర్ల వారీగా మొత్తం బ్యాలెన్స్ సారాంశం")
    if df_dist.empty:
        st.info("ఇంకా డిస్ట్రిబ్యూటర్ ఎంట్రీలు నమోదు కాలేదు.")
    else:
        summary_df = df_dist.groupby("distributor_name", as_index=False).agg(
            Stock_Amount=("stock_amount", "sum"),
            Paid_Cash=("paid_cash", "sum"),
            Paid_PhonePe=("paid_phonepe", "sum"),
            Paid_Amount=("total_paid", "sum")
        )
        summary_df["Balance_Amount"] = summary_df["Stock_Amount"] - summary_df["Paid_Amount"]
        
        k1, k2, k3 = st.columns(3)
        k1.metric("మొత్తం Stock Amount", f"₹{summary_df['Stock_Amount'].sum():,.2f}")
        k2.metric("మొత్తం Paid Amount", f"₹{summary_df['Paid_Amount'].sum():,.2f}")
        k3.metric("మొత్తం Balance Amount", f"₹{summary_df['Balance_Amount'].sum():,.2f}")

        st.dataframe(summary_df.rename(columns={
            "distributor_name": "Distributor Name",
            "Stock_Amount": "Stock Amount (₹)",
            "Paid_Cash": "Paid Cash (₹)",
            "Paid_PhonePe": "Paid PhonePe (₹)",
            "Paid_Amount": "Total Paid (₹)",
            "Balance_Amount": "Balance Amount (₹)"
        }), use_container_width=True)

        render_delete_section(
            "Distributor_Ledger", df_dist, "txn_id",
            lambda r: f"{format_ddmmyyyy(r['date'])} | {r['distributor_name']} | Stock: ₹{r['stock_amount']:,.0f} | Paid: ₹{r['total_paid']:,.0f} ({r['txn_id']})"
        )

# =============================================================================
# TAB 5: 5. Expendature (ONLY CASH TRANSACTIONS — NO PHONEPE)
# =============================================================================
elif selected_tab == "5. Expendature":
    st.subheader("💸 5. Expendature (రోజువారీ ఖర్చులు — Only Cash)")
    st.info("ℹ️ గమనిక: ఈ విభాగంలో కేవలం **Cash** ద్వారా చేసిన ఖర్చులు మాత్రమే నమోదు చేయబడతాయి.")

    c1, c2 = st.columns(2)
    with c1:
        exp_date = st.date_input("తేదీ (Date - DD/MM/YYYY)*", value=date.today(), format="DD/MM/YYYY", key="exp_date")
        exp_category = st.selectbox("ఖర్చు రకం (Category)", [
            "టీ / టిఫిన్ / భోజనం",
            "కవర్లు / స్టేషనరీ / ప్రింటింగ్",
            "క్లీనింగ్ / మెయింటెనెన్స్",
            "ఆటో / రవాణా ఖర్చులు",
            "కరెంట్ / ఇంటర్నెట్ బిల్లు",
            "స్టాఫ్ అడ్వాన్స్ / ఇతర ఖర్చులు"
        ])
    with c2:
        exp_staff = st.selectbox("Staff Name", STAFF_NAMES, key="exp_staff")
        exp_cash_amt = amount_input("Cash Expenditure Amount (క్యాష్ ఖర్చు మొత్తం ₹)*", key="exp_cash_amt")

    exp_notes = st.text_input("ఖర్చు వివరాలు (Description)*", placeholder="ఉదా: ఉదయం స్టాఫ్ టీ & టిఫిన్ ఖర్చు", key="exp_notes")

    sel_iso = to_iso_date(exp_date)
    prev_exp_today = float(df_exp[df_exp["date"].astype(str) == sel_iso]["cash_amount"].sum()) if not df_exp.empty else 0.0
    updated_exp_today = prev_exp_today + exp_cash_amt

    e1, e2 = st.columns(2)
    e1.metric("ఈ ఎంట్రీ Cash ఖర్చు", f"₹{exp_cash_amt:,.2f}")
    e2.metric(f"{format_ddmmyyyy(sel_iso)} మొత్తం అప్‌డేట్ ఖర్చు", f"₹{updated_exp_today:,.2f}", delta=f"+₹{exp_cash_amt:,.2f}" if exp_cash_amt > 0 else None)

    if st.button("💾 Cash Expenditure సేవ్ చేయండి", type="primary", use_container_width=True):
        if not exp_date:
            st.warning("దయచేసి తేదీ (Date) తప్పనిసరిగా ఎంచుకోండి!")
        elif exp_cash_amt <= 0:
            st.warning("దయచేసి క్యాష్ ఖర్చు మొత్తం (₹) ఎంటర్ చేయండి.")
        else:
            with st.spinner("ఖర్చు వివరాలు సేవ్ అవుతున్నాయి..."):
                res = call_backend({
                    "action": "add_expenditure",
                    "date": sel_iso,
                    "staff_name": exp_staff,
                    "category": exp_category,
                    "cash_amount": exp_cash_amt,
                    "notes": exp_notes
                })
                if res.get("status") == "success":
                    st.success(f"✅ సేవ్ అయింది! {format_ddmmyyyy(sel_iso)} మొత్తం Cash ఖర్చులు: ₹{updated_exp_today:,.2f}")
                    st.rerun()
                else:
                    st.error(res.get("message"))

    if not df_exp.empty:
        st.markdown("#### 📜 ఇటీవలి Cash ఖర్చుల జాబితా")
        disp_exp = df_exp.sort_values(by="entry_id", ascending=False).copy()
        disp_exp["date"] = disp_exp["date"].apply(format_ddmmyyyy)
        st.dataframe(disp_exp, use_container_width=True)
        render_delete_section(
            "Expenditures", df_exp, "entry_id",
            lambda r: f"{format_ddmmyyyy(r['date'])} | {r['category']} | ₹{r['cash_amount']:,.0f} ({r['entry_id']})"
        )

# =============================================================================
# TAB 6: 6. Owner Handover
# =============================================================================
elif selected_tab == "6. Owner Handover":
    st.subheader("🤝 6. Owner Handover (రోజువారీ క్యాష్ ట్యాలీ & ఓనర్ హ్యాండోవర్)")

    c1, c2 = st.columns(2)
    with c1:
        ho_date = st.date_input("తేదీ (Date - DD/MM/YYYY)*", value=date.today(), format="DD/MM/YYYY", key="ho_date")
    with c2:
        ho_staff = st.selectbox("Staff Name (హ్యాండోవర్ చేస్తున్న వారు)", STAFF_NAMES, key="ho_staff")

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

    st.markdown(f"#### 📊 {sel_ddmmyyyy} తేదీ ఆటోమేటిక్ సారాంశం (Tabs 1 నుండి 5 వరకు)")
    s1, s2, s3, s4 = st.columns(4)
    s1.metric("OP Sale (Cash / PhonePe)", f"₹{op_c:,.0f} / ₹{op_p:,.0f}")
    s2.metric("Dr Fees (Cash / PhonePe)", f"₹{dr_c:,.0f} / ₹{dr_p:,.0f}")
    s3.metric("IP Sale (Cash / PhonePe)", f"₹{ip_c:,.0f} / ₹{ip_p:,.0f}")
    s4.metric("ఖర్చులు + Dist (Cash)", f"₹{total_cash_out:,.0f}")

    st.divider()
    col_l, col_r = st.columns(2)
    with col_l:
        opening_cash = amount_input("Opening Counter Cash (ఉదయం కౌంటర్ క్యాష్ ₹)", key="ho_open", default_val=suggested_open)
        expected_cash = opening_cash + total_cash_in - total_cash_out
        st.info(f"🧮 **కౌంటర్‌లో ఉండాల్సిన క్యాష్ (Expected Cash):** ₹{expected_cash:,.2f}")
        actual_cash = amount_input("Actual Cash in Counter (చేతిలో లెక్కించిన అసలు క్యాష్ ₹)", key="ho_actual", default_val=max(0.0, expected_cash))

    with col_r:
        handover_amt = amount_input("Owner Handover Cash (ఓనర్‌కు ఇస్తున్న క్యాష్ ₹)", key="ho_amt", default_val=max(0.0, actual_cash))
        retained_cash = actual_cash - handover_amt
        st.success(f"🏦 **రేపటి కోసం కౌంటర్‌లో ఉంచే క్యాష్ (Retained Cash):** ₹{retained_cash:,.2f}")
        ho_notes = st.text_input("హ్యాండోవర్ నోట్స్ / రిమార్క్స్", placeholder="ఉదా: ఓనర్ గారికి క్యాష్ అప్పగించబడింది", key="ho_notes")

    cash_diff = actual_cash - expected_cash
    if cash_diff < 0:
        st.error(f"⚠️ క్యాష్ తక్కువగా ఉంది (Shortage): ₹{cash_diff:,.2f}")
    elif cash_diff > 0:
        st.warning(f"ℹ️ క్యాష్ ఎక్కువగా ఉంది (Excess): +₹{cash_diff:,.2f}")
    else:
        st.success("✅ క్యాష్ లెక్క 100% ఖచ్చితంగా సరిపోయింది (Tally Matched)!")

    if st.button("💾 Owner Handover సేవ్ చేయండి", type="primary", use_container_width=True):
        with st.spinner("హ్యాండోవర్ వివరాలు సేవ్ అవుతున్నాయి..."):
            res = call_backend({
                "action": "add_handover",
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
        render_delete_section(
            "Owner_Handovers", df_handover, "entry_id",
            lambda r: f"{format_ddmmyyyy(r['date'])} | Handover: ₹{r['handover_to_owner']:,.0f} | Retained: ₹{r['retained_in_counter']:,.0f} ({r['entry_id']})"
        )

# =============================================================================
# TAB 7: 7. Monthly Report (ALWAYS LIVE & UPDATED ALL TRANSACTIONS)
# =============================================================================
elif selected_tab == "7. Monthly Report":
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
    tot_ip_bal = f_ip["balance_amount"].sum()

    tot_dist_stock = f_dist["stock_amount"].sum()
    tot_dist_c, tot_dist_p = f_dist["paid_cash"].sum(), f_dist["paid_phonepe"].sum()
    tot_dist_bal = tot_dist_stock - (tot_dist_c + tot_dist_p)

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
    ])
    st.dataframe(breakdown_df, use_container_width=True)

    chart_df = pd.DataFrame({
        "విభాగం": ["OP Sale", "Dr Fees", "IP Sale", "Distributor Paid", "Expenditure"],
        "Cash": [tot_op_c, tot_dr_c, tot_ip_c, tot_dist_c, tot_exp_c],
        "PhonePe": [tot_op_p, tot_dr_p, tot_ip_p, tot_dist_p, 0.0]
    })
    fig = px.bar(chart_df, x="విభాగం", y=["Cash", "PhonePe"], barmode="group", title=f"{sel_month} — విభాగాల వారీగా Cash vs PhonePe పోలిక")
    st.plotly_chart(fig, use_container_width=True)

    # -------------------------------------------------------------------------
    # వ్యక్తి / ID వారీగా పూర్తి హిస్టరీ & ట్రాన్సాక్షన్స్ సెర్చ్ (Person / ID History)
    # -------------------------------------------------------------------------
    st.divider()
    st.subheader("🔎 పేరు లేదా ID ద్వారా పూర్తి హిస్టరీ చూడండి (Search History by Name / IP No / Distributor)")

    entity_choices = ["అందరి వివరాలు (Show All)"]
    for _, r in df_ip.iterrows():
        p_lbl = f"IP Patient: {r.get('ip_num','')} — {r.get('patient_name','')}"
        if p_lbl not in entity_choices:
            entity_choices.append(p_lbl)
    for d_nm in sorted(df_dist["distributor_name"].dropna().astype(str).unique().tolist()):
        if d_nm.strip():
            entity_choices.append(f"Distributor: {d_nm.strip()}")
    for s_nm in sorted(list(set(STAFF_NAMES))):
        entity_choices.append(f"Staff: {s_nm}")

    sel_entity = st.selectbox("పేరు లేదా IP నంబర్ ఎంచుకోండి:", entity_choices, key="monthly_entity_search")

    if sel_entity != "అందరి వివరాలు (Show All)":
        if sel_entity.startswith("IP Patient: "):
            raw_part = sel_entity.replace("IP Patient: ", "")
            ip_code = raw_part.split(" — ")[0].strip()
            sub_ip = df_ip[df_ip["ip_num"].astype(str).str.strip() == ip_code].copy()
            s_bill = sub_ip["total_amount"].sum()
            s_paid = sub_ip["total_paid"].sum()
            s_bal = s_bill - s_paid
            c_a, c_b, c_c = st.columns(3)
            c_a.metric("మొత్తం బిల్లు (Total Bill)", f"₹{s_bill:,.2f}")
            c_b.metric("కట్టిన మొత్తం (Total Paid)", f"₹{s_paid:,.2f}")
            c_c.metric("మిగిలిన బ్యాలెన్స్ (Balance)", f"₹{s_bal:,.2f}")
            sub_ip["date"] = sub_ip["date"].apply(format_ddmmyyyy)
            sub_ip["admit_date"] = sub_ip["admit_date"].apply(format_ddmmyyyy)
            st.dataframe(sub_ip, use_container_width=True)

        elif sel_entity.startswith("Distributor: "):
            d_code = sel_entity.replace("Distributor: ", "").strip()
            sub_d = df_dist[df_dist["distributor_name"].astype(str).str.strip() == d_code].copy()
            s_stk = sub_d["stock_amount"].sum()
            s_pd = sub_d["total_paid"].sum()
            s_bl = s_stk - s_pd
            c_a, c_b, c_c = st.columns(3)
            c_a.metric("మొత్తం స్టాక్ (Total Stock)", f"₹{s_stk:,.2f}")
            c_b.metric("కట్టిన మొత్తం (Total Paid)", f"₹{s_pd:,.2f}")
            c_c.metric("మిగిలిన బాకీ (Balance)", f"₹{s_bl:,.2f}")
            sub_d["date"] = sub_d["date"].apply(format_ddmmyyyy)
            st.dataframe(sub_d, use_container_width=True)

        elif sel_entity.startswith("Staff: "):
            st_code = sel_entity.replace("Staff: ", "").strip()
            st.info(f"👤 **{st_code}** నమోదు చేసిన అన్ని లావాదేవీలు:")
            st_rows = []
            for lbl, dfr, c_col, p_col, t_col in [
                ("1. OP Sale", df_op, "cash", "phonepe", "total"),
                ("2. Dr Fees", df_dr, "cash", "phonepe", "total"),
                ("3. IP Sale", df_ip, "cash_paid", "phonepe_paid", "total_paid"),
                ("4. Distributor", df_dist, "paid_cash", "paid_phonepe", "total_paid"),
            ]:
                m_df = dfr[dfr["staff_name"].astype(str).str.strip() == st_code]
                for _, r in m_df.iterrows():
                    st_rows.append({"Date": format_ddmmyyyy(r["date"]), "Tab": lbl, "Cash (₹)": r[c_col], "PhonePe (₹)": r[p_col], "Total (₹)": r[t_col]})
            m_exp = df_exp[df_exp["staff_name"].astype(str).str.strip() == st_code]
            for _, r in m_exp.iterrows():
                st_rows.append({"Date": format_ddmmyyyy(r["date"]), "Tab": "5. Expendature", "Cash (₹)": r["cash_amount"], "PhonePe (₹)": 0.0, "Total (₹)": r["cash_amount"]})
            if st_rows:
                st.dataframe(pd.DataFrame(st_rows), use_container_width=True)
            else:
                st.warning("ఈ స్టాఫ్ పేరుతో ఇంకా ఎంట్రీలు లేవు.")

    # అన్ని లావాదేవీలు ఒకేచోట (Unified Transaction Ledger)
    st.divider()
    st.markdown("### 📑 అన్ని విభాగాల పూర్తి లావాదేవీలు (All Updated Transactions)")
    unified_rows = []
    for _, r in f_op.iterrows():
        unified_rows.append({"Date_Sort": r["date"], "Date": format_ddmmyyyy(r["date"]), "ID": r.get("entry_id",""), "Tab": "1. OP Sale", "Details": r.get("notes", "OP Sale"), "Cash (₹)": r["cash"], "PhonePe (₹)": r["phonepe"], "Total (₹)": r["total"], "Balance (₹)": 0.0, "Staff": r.get("staff_name", "")})
    for _, r in f_dr.iterrows():
        unified_rows.append({"Date_Sort": r["date"], "Date": format_ddmmyyyy(r["date"]), "ID": r.get("entry_id",""), "Tab": "2. Dr Fees", "Details": f"{r.get('doctor_name', '')} {r.get('notes', '')}".strip(), "Cash (₹)": r["cash"], "PhonePe (₹)": r["phonepe"], "Total (₹)": r["total"], "Balance (₹)": 0.0, "Staff": r.get("staff_name", "")})
    for _, r in f_ip.iterrows():
        unified_rows.append({"Date_Sort": r["date"], "Date": format_ddmmyyyy(r["date"]), "ID": r.get("entry_id",""), "Tab": "3. IP Sale", "Details": f"{r.get('patient_name', '')} ({r.get('ip_num', '')} | Room: {r.get('room_num', '')})", "Cash (₹)": r["cash_paid"], "PhonePe (₹)": r["phonepe_paid"], "Total (₹)": r["total_paid"], "Balance (₹)": r["balance_amount"], "Staff": r.get("staff_name", "")})
    for _, r in f_dist.iterrows():
        unified_rows.append({"Date_Sort": r["date"], "Date": format_ddmmyyyy(r["date"]), "ID": r.get("txn_id",""), "Tab": "4. Distributor", "Details": f"{r.get('distributor_name', '')} (Bill: {r.get('bill_no', '')} | Stock: ₹{r['stock_amount']:,.0f})", "Cash (₹)": r["paid_cash"], "PhonePe (₹)": r["paid_phonepe"], "Total (₹)": r["total_paid"], "Balance (₹)": r["balance_amount"], "Staff": r.get("staff_name", "")})
    for _, r in f_exp.iterrows():
        unified_rows.append({"Date_Sort": r["date"], "Date": format_ddmmyyyy(r["date"]), "ID": r.get("entry_id",""), "Tab": "5. Expendature", "Details": f"{r.get('category', '')} - {r.get('notes', '')}", "Cash (₹)": r["cash_amount"], "PhonePe (₹)": 0.0, "Total (₹)": r["cash_amount"], "Balance (₹)": 0.0, "Staff": r.get("staff_name", "")})
    for _, r in f_ho.iterrows():
        unified_rows.append({"Date_Sort": r["date"], "Date": format_ddmmyyyy(r["date"]), "ID": r.get("entry_id",""), "Tab": "6. Owner Handover", "Details": f"Handover: ₹{r['handover_to_owner']:,.0f} | Counter Retained: ₹{r['retained_in_counter']:,.0f}", "Cash (₹)": r["handover_to_owner"], "PhonePe (₹)": 0.0, "Total (₹)": r["handover_to_owner"], "Balance (₹)": 0.0, "Staff": r.get("staff_name", "")})

    if unified_rows:
        df_unified = pd.DataFrame(unified_rows).sort_values(by=["Date_Sort", "ID"], ascending=False).drop(columns=["Date_Sort"])
        st.dataframe(df_unified, use_container_width=True)
        
        csv_data = df_unified.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            label="📥 ఈ నెల రిపోర్ట్ Excel/CSV డౌన్‌లోడ్ చేయండి",
            data=csv_data,
            file_name=f"SLGM_Report_{sel_month}.csv",
            mime="text/csv"
        )
    else:
        st.info("ఎంచుకున్న కాలపరిమితిలో ఇంకా లావాదేవీలు నమోదు కాలేదు.")

    with st.expander("🔍 విభాగాల వారీగా విడివిడి పట్టికలు చూడండి (Detailed Tab-wise Tables)"):
        t1, t2, t3, t4, t5, t6 = st.tabs(["OP Sale", "Dr Fees", "IP Sale", "Distributors", "Expendature", "Handovers"])
        with t1: st.dataframe(f_op, use_container_width=True)
        with t2: st.dataframe(f_dr, use_container_width=True)
        with t3: st.dataframe(f_ip, use_container_width=True)
        with t4: st.dataframe(f_dist, use_container_width=True)
        with t5: st.dataframe(f_exp, use_container_width=True)
        with t6: st.dataframe(f_ho, use_container_width=True)

    # Gemini AI ఆడిట్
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
