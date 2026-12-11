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
# 2. CUSTOM CSS (Single-line Heading, Clean UI, Hide Share/Star/Pencil Icons)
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
    /* Main Menu (3 dots - System, Light, Dark ఉండే మెనూ) కనిపించేలా ఉంచడం */
    #MainMenu {
        visibility: visible !important;
    }

    /* Banner Styling - Heading ఒకే లైన్‌లో వచ్చేలా */
    .top-banner {
        background: linear-gradient(135deg, #0d9488 0%, #115e59 100%);
        padding: 1rem 1.4rem;
        border-radius: 12px;
        color: white;
        margin-bottom: 1rem;
        display: flex;
        align-items: center;
        gap: 16px;
        box-shadow: 0 4px 12px rgba(13, 148, 136, 0.2);
    }
    .banner-title {
        margin: 0;
        color: #ffffff;
        font-size: clamp(1.15rem, 2.2vw, 1.75rem);
        font-weight: 700;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
        line-height: 1.25;
    }
    .banner-subtitle {
        margin: 4px 0 0 0;
        color: #e0f2fe;
        font-size: 0.98rem;
        font-weight: 500;
        letter-spacing: 0.3px;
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
# 3. LOGO & HEADER BANNER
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
    f'style="width:54px;height:54px;object-fit:contain;border-radius:10px;background:#ffffff;padding:4px;flex-shrink:0;" />'
    if logo_src
    else '<div style="width:54px;height:54px;border-radius:10px;background:#ffffff;color:#0f766e;display:flex;align-items:center;justify-content:center;font-size:26px;font-weight:bold;flex-shrink:0;">🏥</div>'
)

st.markdown(f"""
<div class="top-banner">
    {logo_html}
    <div style="min-width:0; flex:1;">
        <div class="banner-title">Sri Lakshmi Gayatri Medicals</div>
        <div class="banner-subtitle">Daily, Monthly Accounts &amp; Expenditure</div>
    </div>
</div>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# 4. SECRETS & BACKEND HELPERS
# -----------------------------------------------------------------------------
APPS_SCRIPT_URL = st.secrets.get("APPS_SCRIPT_URL", "")
GEMINI_KEYS = st.secrets.get("GEMINI_KEYS", [])
STAFF_NAMES = st.secrets.get("STAFF_NAMES", ["Hema Chandra", "Staff 2"])

def call_backend(payload: dict):
    if not APPS_SCRIPT_URL:
        return {"status": "error", "message": "APPS_SCRIPT_URL సెట్ చేయబడలేదు (Streamlit Secrets చెక్ చేయండి)."}
    try:
        resp = requests.post(APPS_SCRIPT_URL, json=payload, timeout=20)
        return resp.json()
    except Exception as e:
        return {"status": "error", "message": f"కనెక్షన్ ఎర్రర్: {str(e)}"}

def ask_gemini_ai(prompt_text: str):
    if not GEMINI_KEYS:
        return "⚠️ Gemini API Keys సెట్ చేయబడలేదు."
    last_err = ""
    for key in GEMINI_KEYS:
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
    return f"⚠️ AI రిపోర్ట్ విఫలమైంది: {last_err}"

def safe_df(data_list, expected_cols):
    if not data_list:
        return pd.DataFrame(columns=expected_cols)
    df = pd.DataFrame(data_list)
    for col in expected_cols:
        if col not in df.columns:
            df[col] = 0.0 if any(k in col for k in ["amount", "cash", "phonepe", "paid", "balance", "closing"]) else ""
    return df

def to_num(df, cols):
    for c in cols:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0.0)
    return df

# -----------------------------------------------------------------------------
# 5. FETCH LIVE DATA FROM GOOGLE SHEETS
# -----------------------------------------------------------------------------
# ప్రతిసారి తాజా డేటా వచ్చేలా (Monthly Report ఎప్పుడూ అప్‌డేట్‌గా ఉండేలా)
all_res = call_backend({"action": "get_all_data"})

if all_res.get("status") == "success":
    df_op = safe_df(all_res.get("op_sales", []), ["date", "staff_name", "cash", "phonepe", "total", "notes"])
    df_dr = safe_df(all_res.get("dr_fees", []), ["date", "staff_name", "doctor_name", "cash", "phonepe", "total", "notes"])
    df_ip = safe_df(all_res.get("ip_sales", []), ["date", "staff_name", "patient_name", "ip_num", "room_num", "admit_date", "discharge_date", "total_amount", "cash_paid", "phonepe_paid", "total_paid", "balance_amount", "notes"])
    df_dist = safe_df(all_res.get("dist_txns", []), ["date", "staff_name", "distributor_name", "bill_no", "txn_type", "stock_amount", "paid_cash", "paid_phonepe", "total_paid", "balance_amount", "notes"])
    df_exp = safe_df(all_res.get("expenditures", []), ["date", "staff_name", "category", "cash_amount", "notes"])
    df_handover = safe_df(all_res.get("handovers", []), ["date", "staff_name", "opening_cash", "total_cash_in", "total_phonepe_in", "total_cash_out", "expected_cash", "actual_cash", "handover_to_owner", "retained_in_counter", "notes"])
else:
    # Fallback: పాత get_daily / get_dist_txns ఉన్నా సపోర్ట్ చేసేలా
    daily_res = call_backend({"action": "get_daily"})
    dist_res = call_backend({"action": "get_dist_txns"})
    df_op = safe_df([], ["date", "staff_name", "cash", "phonepe", "total", "notes"])
    df_dr = safe_df([], ["date", "staff_name", "doctor_name", "cash", "phonepe", "total", "notes"])
    df_ip = safe_df([], ["date", "staff_name", "patient_name", "ip_num", "room_num", "admit_date", "discharge_date", "total_amount", "cash_paid", "phonepe_paid", "total_paid", "balance_amount", "notes"])
    df_dist = safe_df(dist_res.get("txns", []) if dist_res.get("status") == "success" else [], ["date", "staff_name", "distributor_name", "bill_no", "txn_type", "stock_amount", "paid_cash", "paid_phonepe", "total_paid", "balance_amount", "notes"])
    df_exp = safe_df([], ["date", "staff_name", "category", "cash_amount", "notes"])
    df_handover = safe_df(daily_res.get("entries", []) if daily_res.get("status") == "success" else [], ["date", "staff_name", "opening_cash", "total_cash_in", "total_phonepe_in", "total_cash_out", "expected_cash", "actual_cash", "handover_to_owner", "retained_in_counter", "notes"])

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
        op_date = st.date_input("తేదీ (Date)", value=date.today(), key="op_date")
        op_cash = st.number_input("Cash (క్యాష్ వసూళ్లు ₹)", min_value=0.0, value=0.0, step=50.0, key="op_cash")
    with c2:
        op_staff = st.selectbox("Staff Name (ఎంట్రీ చేసిన వారు)", STAFF_NAMES, key="op_staff")
        op_phonepe = st.number_input("PhonePe / UPI (ఆన్‌లైన్ వసూళ్లు ₹)", min_value=0.0, value=0.0, step=50.0, key="op_phonepe")
    
    op_notes = st.text_input("వివరాలు / రిమార్క్స్ (Optional)", placeholder="ఉదా: మార్నింగ్ & ఈవెనింగ్ OP సేల్స్", key="op_notes")
    op_total = op_cash + op_phonepe

    m1, m2, m3 = st.columns(3)
    m1.metric("OP Cash", f"₹{op_cash:,.0f}")
    m2.metric("OP PhonePe", f"₹{op_phonepe:,.0f}")
    m3.metric("మొత్తం OP Sale", f"₹{op_total:,.0f}")

    if st.button("💾 OP Sale సేవ్ చేయండి", type="primary", use_container_width=True):
        if op_total <= 0:
            st.warning("దయచేసి Cash లేదా PhonePe మొత్తం ఎంటర్ చేయండి.")
        else:
            with st.spinner("సేవ్ అవుతోంది..."):
                res = call_backend({
                    "action": "add_op_sale",
                    "date": str(op_date),
                    "staff_name": op_staff,
                    "cash": op_cash,
                    "phonepe": op_phonepe,
                    "total": op_total,
                    "notes": op_notes
                })
                if res.get("status") == "success":
                    st.success(res.get("message", "OP Sale విజయవంతంగా సేవ్ అయింది!"))
                    st.rerun()
                else:
                    st.error(res.get("message"))

    if not df_op.empty:
        st.markdown("#### 📜 ఇటీవలి OP Sale ఎంట్రీలు")
        st.dataframe(df_op.sort_values(by="date", ascending=False), use_container_width=True)

# =============================================================================
# TAB 2: 2. Dr Fees
# =============================================================================
elif selected_tab == "2. Dr Fees":
    st.subheader("🩺 2. Dr Fees (డాక్టర్ కన్సల్టేషన్ ఫీజులు)")
    
    c1, c2 = st.columns(2)
    with c1:
        dr_date = st.date_input("తేదీ (Date)", value=date.today(), key="dr_date")
        dr_name = st.text_input("డాక్టర్ పేరు (Doctor Name - Optional)", placeholder="ఉదా: Dr. రమేష్ గారు", key="dr_name")
        dr_cash = st.number_input("Cash (క్యాష్ వసూళ్లు ₹)", min_value=0.0, value=0.0, step=50.0, key="dr_cash")
    with c2:
        dr_staff = st.selectbox("Staff Name (ఎంట్రీ చేసిన వారు)", STAFF_NAMES, key="dr_staff")
        dr_notes = st.text_input("వివరాలు / OP కౌంట్ (Optional)", placeholder="ఉదా: 25 మంది పేషెంట్లు", key="dr_notes")
        dr_phonepe = st.number_input("PhonePe / UPI (ఆన్‌లైన్ వసూళ్లు ₹)", min_value=0.0, value=0.0, step=50.0, key="dr_phonepe")

    dr_total = dr_cash + dr_phonepe
    m1, m2, m3 = st.columns(3)
    m1.metric("Dr Fees Cash", f"₹{dr_cash:,.0f}")
    m2.metric("Dr Fees PhonePe", f"₹{dr_phonepe:,.0f}")
    m3.metric("మొత్తం Dr Fees", f"₹{dr_total:,.0f}")

    if st.button("💾 Dr Fees సేవ్ చేయండి", type="primary", use_container_width=True):
        if dr_total <= 0:
            st.warning("దయచేసి Cash లేదా PhonePe మొత్తం ఎంటర్ చేయండి.")
        else:
            with st.spinner("సేవ్ అవుతోంది..."):
                res = call_backend({
                    "action": "add_dr_fee",
                    "date": str(dr_date),
                    "staff_name": dr_staff,
                    "doctor_name": dr_name,
                    "cash": dr_cash,
                    "phonepe": dr_phonepe,
                    "total": dr_total,
                    "notes": dr_notes
                })
                if res.get("status") == "success":
                    st.success(res.get("message", "Dr Fees విజయవంతంగా సేవ్ అయింది!"))
                    st.rerun()
                else:
                    st.error(res.get("message"))

    if not df_dr.empty:
        st.markdown("#### 📜 ఇటీవలి Dr Fees ఎంట్రీలు")
        st.dataframe(df_dr.sort_values(by="date", ascending=False), use_container_width=True)

# =============================================================================
# TAB 3: 3. IP Sale
# =============================================================================
elif selected_tab == "3. IP Sale":
    st.subheader("🛏️ 3. IP Sale (ఇన్-పేషెంట్ బిల్లులు & పేమెంట్స్)")
    
    c1, c2, c3 = st.columns(3)
    with c1:
        ip_entry_date = st.date_input("ఎంట్రీ తేదీ (Entry Date)", value=date.today(), key="ip_entry_date")
        patient_name = st.text_input("Patient Name (పేషెంట్ పేరు)*", placeholder="ఉదా: K. వెంకటేశ్వరరావు", key="patient_name")
        ip_num = st.text_input("IP Number (IP నంబర్)*", placeholder="ఉదా: IP-2026-104", key="ip_num")
    with c2:
        ip_staff = st.selectbox("Staff Name (ఎంట్రీ చేసిన వారు)", STAFF_NAMES, key="ip_staff")
        room_num = st.text_input("Room Number (రూమ్ నంబర్)", placeholder="ఉదా: Ward-2 / Room 105", key="room_num")
        admit_date = st.date_input("Admit Date (చేరిన తేదీ)", value=date.today(), key="admit_date")
    with c3:
        has_discharged = st.checkbox("డిశ్చార్జ్ అయ్యారా? (Discharged?)", value=False, key="has_discharged")
        if has_discharged:
            discharge_date = str(st.date_input("Discharge Date (డిశ్చార్జ్ తేదీ)", value=date.today(), key="discharge_date"))
        else:
            discharge_date = "Admitted (ఇంకా హాస్పిటల్‌లో ఉన్నారు)"
        ip_notes = st.text_input("వివరాలు / రిమార్క్స్", placeholder="ఉదా: సర్జరీ మందులు / అడ్వాన్స్", key="ip_notes")

    st.markdown("#### 💳 Payments వివరాలు (Cash & PhonePe)")
    p1, p2, p3 = st.columns(3)
    with p1:
        ip_total_bill = st.number_input("Total Bill Amount (మొత్తం బిల్లు ₹)", min_value=0.0, value=0.0, step=100.0, key="ip_total_bill")
    with p2:
        ip_cash_paid = st.number_input("Paid — Cash (కట్టిన క్యాష్ ₹)", min_value=0.0, value=0.0, step=100.0, key="ip_cash_paid")
    with p3:
        ip_phonepe_paid = st.number_input("Paid — PhonePe (కట్టిన PhonePe ₹)", min_value=0.0, value=0.0, step=100.0, key="ip_phonepe_paid")

    ip_total_paid = ip_cash_paid + ip_phonepe_paid
    ip_balance = ip_total_bill - ip_total_paid

    k1, k2, k3 = st.columns(3)
    k1.metric("మొత్తం బిల్లు (Total Amount)", f"₹{ip_total_bill:,.0f}")
    k2.metric("కట్టిన మొత్తం (Total Amount Paid)", f"₹{ip_total_paid:,.0f}", delta=f"Cash: ₹{ip_cash_paid:,.0f} | PhonePe: ₹{ip_phonepe_paid:,.0f}")
    k3.metric("మిగిలిన బ్యాలెన్స్ (Balance Amount)", f"₹{ip_balance:,.0f}")

    if st.button("💾 IP Sale ఎంట్రీ సేవ్ చేయండి", type="primary", use_container_width=True):
        if not patient_name.strip() or not ip_num.strip():
            st.warning("దయచేసి Patient Name మరియు IP Number తప్పనిసరిగా ఎంటర్ చేయండి!")
        else:
            with st.spinner("IP Sale సేవ్ అవుతోంది..."):
                res = call_backend({
                    "action": "add_ip_sale",
                    "date": str(ip_entry_date),
                    "staff_name": ip_staff,
                    "patient_name": patient_name.strip(),
                    "ip_num": ip_num.strip(),
                    "room_num": room_num.strip(),
                    "admit_date": str(admit_date),
                    "discharge_date": discharge_date,
                    "total_amount": ip_total_bill,
                    "cash_paid": ip_cash_paid,
                    "phonepe_paid": ip_phonepe_paid,
                    "total_paid": ip_total_paid,
                    "balance_amount": ip_balance,
                    "notes": ip_notes
                })
                if res.get("status") == "success":
                    st.success(res.get("message", "IP Sale విజయవంతంగా సేవ్ అయింది!"))
                    st.rerun()
                else:
                    st.error(res.get("message"))

    if not df_ip.empty:
        st.markdown("#### 📋 IP పేషెంట్ల బిల్లు & బ్యాలెన్స్ జాబితా")
        st.dataframe(df_ip.sort_values(by="date", ascending=False), use_container_width=True)

# =============================================================================
# TAB 4: 4. Distributor payments
# =============================================================================
elif selected_tab == "4. Distributor payments":
    st.subheader("🚚 4. Distributor payments (స్టాక్ బిల్లులు & చెల్లింపులు)")

    # Session state లో కొత్తగా యాడ్ చేసిన డిస్ట్రిబ్యూటర్లను కూడా ఉంచడం
    if "custom_distributors" not in st.session_state:
        st.session_state["custom_distributors"] = []

    sheet_dists = sorted(df_dist["distributor_name"].dropna().astype(str).unique().tolist()) if not df_dist.empty else []
    all_dists = sorted(list(set([d for d in (sheet_dists + st.session_state["custom_distributors"]) if d.strip()])))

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

    c1, c2, c3 = st.columns(3)
    with c1:
        d_date = st.date_input("తేదీ (Date)", value=date.today(), key="d_date")
        d_staff = st.selectbox("Staff Name", STAFF_NAMES, key="d_staff")
        dist_options = ["+ కొత్త డిస్ట్రిబ్యూటర్ టైప్ చేయండి"] + all_dists
        selected_dist = st.selectbox("Distributor Name ఎంచుకోండి*", dist_options, index=1 if len(all_dists) > 0 else 0)
        if selected_dist == "+ కొత్త డిస్ట్రిబ్యూటర్ టైప్ చేయండి":
            dist_name = st.text_input("డిస్ట్రిబ్యూటర్ పేరు*", placeholder="ఉదా: APOLLO PHARMA").strip().upper()
        else:
            dist_name = selected_dist

    with c2:
        bill_no = st.text_input("ఇన్‌వాయిస్ / బిల్ నంబర్", placeholder="INV-2045")
        stock_amt = st.number_input("Stock Amount (కొన్న స్టాక్ బిల్లు మొత్తం ₹)", min_value=0.0, value=0.0, step=100.0)
        d_notes = st.text_input("వివరాలు / రిమార్క్స్", placeholder="ఉదా: కొత్త స్టాక్ / పాత బాకీ చెల్లింపు")

    with c3:
        paid_cash = st.number_input("Paid Amount — Cash (క్యాష్ చెల్లింపు ₹)", min_value=0.0, value=0.0, step=100.0)
        paid_phonepe = st.number_input("Paid Amount — PhonePe (ఆన్‌లైన్ చెల్లింపు ₹)", min_value=0.0, value=0.0, step=100.0)
        total_paid_now = paid_cash + paid_phonepe
        bal_now = stock_amt - total_paid_now

    m1, m2, m3 = st.columns(3)
    m1.metric("Stock Amount", f"₹{stock_amt:,.0f}")
    m2.metric("Paid Amount (Cash + PhonePe)", f"₹{total_paid_now:,.0f}")
    m3.metric("ఈ బిల్లు Balance Amount", f"₹{bal_now:,.0f}")

    if st.button("💾 Distributor Payment సేవ్ చేయండి", type="primary", use_container_width=True):
        if not dist_name:
            st.warning("దయచేసి Distributor Name ఎంటర్ చేయండి!")
        else:
            if dist_name not in st.session_state["custom_distributors"]:
                st.session_state["custom_distributors"].append(dist_name)
            with st.spinner("సేవ్ అవుతోంది..."):
                res = call_backend({
                    "action": "add_dist_txn",
                    "date": str(d_date),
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
                    st.success(res.get("message", "డిస్ట్రిబ్యూటర్ ఎంట్రీ సేవ్ అయింది!"))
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
        k1.metric("మొత్తం Stock Amount", f"₹{summary_df['Stock_Amount'].sum():,.0f}")
        k2.metric("మొత్తం Paid Amount", f"₹{summary_df['Paid_Amount'].sum():,.0f}")
        k3.metric("మొత్తం Balance Amount", f"₹{summary_df['Balance_Amount'].sum():,.0f}")

        st.dataframe(summary_df.rename(columns={
            "distributor_name": "Distributor Name",
            "Stock_Amount": "Stock Amount (₹)",
            "Paid_Cash": "Paid Cash (₹)",
            "Paid_PhonePe": "Paid PhonePe (₹)",
            "Paid_Amount": "Total Paid (₹)",
            "Balance_Amount": "Balance Amount (₹)"
        }), use_container_width=True)

        with st.expander("📜 అన్ని డిస్ట్రిబ్యూటర్ లావాదేవీల హిస్టరీ"):
            st.dataframe(df_dist.sort_values(by="date", ascending=False), use_container_width=True)

# =============================================================================
# TAB 5: 5. Expendature (ONLY CASH TRANSACTIONS — NO PHONEPE)
# =============================================================================
elif selected_tab == "5. Expendature":
    st.subheader("💸 5. Expendature (రోజువారీ ఖర్చులు — Only Cash)")
    st.info("ℹ️ గమనిక: ఈ విభాగంలో కేవలం **Cash** ద్వారా చేసిన ఖర్చులు మాత్రమే నమోదు చేయబడతాయి.")

    c1, c2 = st.columns(2)
    with c1:
        exp_date = st.date_input("తేదీ (Date)", value=date.today(), key="exp_date")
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
        exp_cash_amt = st.number_input("Cash Expenditure Amount (క్యాష్ ఖర్చు మొత్తం ₹)*", min_value=0.0, value=0.0, step=10.0)

    exp_notes = st.text_input("ఖర్చు వివరాలు (Description)*", placeholder="ఉదా: ఉదయం స్టాఫ్ టీ & టిఫిన్ ఖర్చు")

    if st.button("💾 Cash Expenditure సేవ్ చేయండి", type="primary", use_container_width=True):
        if exp_cash_amt <= 0:
            st.warning("దయచేసి క్యాష్ ఖర్చు మొత్తం (₹) ఎంటర్ చేయండి.")
        else:
            with st.spinner("ఖర్చు వివరాలు సేవ్ అవుతున్నాయి..."):
                res = call_backend({
                    "action": "add_expenditure",
                    "date": str(exp_date),
                    "staff_name": exp_staff,
                    "category": exp_category,
                    "cash_amount": exp_cash_amt,
                    "notes": exp_notes
                })
                if res.get("status") == "success":
                    st.success(res.get("message", "Cash ఖర్చు విజయవంతంగా సేవ్ అయింది!"))
                    st.rerun()
                else:
                    st.error(res.get("message"))

    if not df_exp.empty:
        st.markdown("#### 📜 ఇటీవలి Cash ఖర్చుల జాబితా")
        st.dataframe(df_exp.sort_values(by="date", ascending=False), use_container_width=True)

# =============================================================================
# TAB 6: 6. Owner Handover
# =============================================================================
elif selected_tab == "6. Owner Handover":
    st.subheader("🤝 6. Owner Handover (రోజువారీ క్యాష్ ట్యాలీ & ఓనర్ హ్యాండోవర్)")

    c1, c2 = st.columns(2)
    with c1:
        ho_date = st.date_input("తేదీ (Date)", value=date.today(), key="ho_date")
    with c2:
        ho_staff = st.selectbox("Staff Name (హ్యాండోవర్ చేస్తున్న వారు)", STAFF_NAMES, key="ho_staff")

    sel_d_str = str(ho_date)

    # గత రోజు మిగిలిన కౌంటర్ క్యాష్ (Retained Cash) నుండి Opening Cash సూచన
    suggested_open = 0.0
    if not df_handover.empty and "retained_in_counter" in df_handover.columns:
        prev_rows = df_handover[df_handover["date"].astype(str) < sel_d_str].sort_values(by="date", ascending=False)
        if not prev_rows.empty:
            suggested_open = float(prev_rows.iloc[0]["retained_in_counter"])

    # ఆ రోజు ఎంటర్ చేసిన OP, Dr Fees, IP, Distributor, Expenditure ఆటోమేటిక్‌గా లెక్కించడం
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

    st.markdown(f"#### 📊 {sel_d_str} తేదీ ఆటోమేటిక్ సారాంశం (Tabs 1 నుండి 5 వరకు)")
    s1, s2, s3, s4 = st.columns(4)
    s1.metric("OP Sale (Cash / PhonePe)", f"₹{op_c:,.0f} / ₹{op_p:,.0f}")
    s2.metric("Dr Fees (Cash / PhonePe)", f"₹{dr_c:,.0f} / ₹{dr_p:,.0f}")
    s3.metric("IP Sale (Cash / PhonePe)", f"₹{ip_c:,.0f} / ₹{ip_p:,.0f}")
    s4.metric("ఖర్చులు + Dist (Cash)", f"₹{total_cash_out:,.0f}")

    st.divider()
    col_l, col_r = st.columns(2)
    with col_l:
        opening_cash = st.number_input("Opening Counter Cash (ఉదయం కౌంటర్ క్యాష్ ₹)", min_value=0.0, value=suggested_open, step=100.0)
        expected_cash = opening_cash + total_cash_in - total_cash_out
        st.info(f"🧮 **కౌంటర్‌లో ఉండాల్సిన క్యాష్ (Expected Cash):** ₹{expected_cash:,.0f}")
        actual_cash = st.number_input("Actual Cash in Counter (చేతిలో లెక్కించిన అసలు క్యాష్ ₹)", min_value=0.0, value=float(max(0.0, expected_cash)), step=10.0)

    with col_r:
        handover_amt = st.number_input("Owner Handover Cash (ఓనర్‌కు ఇస్తున్న క్యాష్ ₹)", min_value=0.0, value=float(max(0.0, actual_cash)), step=100.0)
        retained_cash = actual_cash - handover_amt
        st.success(f"🏦 **రేపటి కోసం కౌంటర్‌లో ఉంచే క్యాష్ (Retained Cash):** ₹{retained_cash:,.0f}")
        ho_notes = st.text_input("హ్యాండోవర్ నోట్స్ / రిమార్క్స్", placeholder="ఉదా: ఓనర్ గారికి క్యాష్ అప్పగించబడింది")

    cash_diff = actual_cash - expected_cash
    if cash_diff < 0:
        st.error(f"⚠️ క్యాష్ తక్కువగా ఉంది (Shortage): ₹{cash_diff:,.0f}")
    elif cash_diff > 0:
        st.warning(f"ℹ️ క్యాష్ ఎక్కువగా ఉంది (Excess): +₹{cash_diff:,.0f}")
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
    wa_msg = f"""🏥 *SRI LAKSHMI GAYATRI MEDICALS ({sel_d_str})*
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

    # అన్ని ట్యాబ్‌ల నుండి తేదీలను సేకరించి తాజా నెలల జాబితా తయారు చేయడం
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

    # మొత్తం లెక్కలు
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

    # విభాగాల వారీగా Breakdown Table
    breakdown_df = pd.DataFrame([
        {"విభాగం (Category)": "1. OP Sale", "Cash (₹)": tot_op_c, "PhonePe (₹)": tot_op_p, "మొత్తం (Total ₹)": tot_op_c + tot_op_p, "బ్యాలెన్స్ (Balance ₹)": 0.0},
        {"విభాగం (Category)": "2. Dr Fees", "Cash (₹)": tot_dr_c, "PhonePe (₹)": tot_dr_p, "మొత్తం (Total ₹)": tot_dr_c + tot_dr_p, "బ్యాలెన్స్ (Balance ₹)": 0.0},
        {"విభాగం (Category)": "3. IP Sale (Collections)", "Cash (₹)": tot_ip_c, "PhonePe (₹)": tot_ip_p, "మొత్తం (Total ₹)": tot_ip_c + tot_ip_p, "బ్యాలెన్స్ (Balance ₹)": tot_ip_bal},
        {"విభాగం (Category)": "4. Distributor Payments", "Cash (₹)": tot_dist_c, "PhonePe (₹)": tot_dist_p, "మొత్తం (Total ₹)": tot_dist_c + tot_dist_p, "బ్యాలెన్స్ (Balance ₹)": tot_dist_bal},
        {"విభాగం (Category)": "5. Expenditure (Only Cash)", "Cash (₹)": tot_exp_c, "PhonePe (₹)": 0.0, "మొత్తం (Total ₹)": tot_exp_c, "బ్యాలెన్స్ (Balance ₹)": 0.0},
    ])
    st.dataframe(breakdown_df, use_container_width=True)

    # Visual Chart
    chart_df = pd.DataFrame({
        "విభాగం": ["OP Sale", "Dr Fees", "IP Sale", "Distributor Paid", "Expenditure"],
        "Cash": [tot_op_c, tot_dr_c, tot_ip_c, tot_dist_c, tot_exp_c],
        "PhonePe": [tot_op_p, tot_dr_p, tot_ip_p, tot_dist_p, 0.0]
    })
    fig = px.bar(chart_df, x="విభాగం", y=["Cash", "PhonePe"], barmode="group", title=f"{sel_month} — విభాగాల వారీగా Cash vs PhonePe పోలిక")
    st.plotly_chart(fig, use_container_width=True)

    # అన్ని లావాదేవీలు ఒకేచోట (Unified Transaction Ledger)
    st.markdown("### 📑 అన్ని విభాగాల పూర్తి లావాదేవీలు (All Updated Transactions)")
    unified_rows = []
    for _, r in f_op.iterrows():
        unified_rows.append({"Date": r["date"], "Tab": "1. OP Sale", "Details": r.get("notes", "OP Sale"), "Cash (₹)": r["cash"], "PhonePe (₹)": r["phonepe"], "Total (₹)": r["total"], "Balance (₹)": 0.0, "Staff": r.get("staff_name", "")})
    for _, r in f_dr.iterrows():
        unified_rows.append({"Date": r["date"], "Tab": "2. Dr Fees", "Details": f"{r.get('doctor_name', '')} {r.get('notes', '')}".strip(), "Cash (₹)": r["cash"], "PhonePe (₹)": r["phonepe"], "Total (₹)": r["total"], "Balance (₹)": 0.0, "Staff": r.get("staff_name", "")})
    for _, r in f_ip.iterrows():
        unified_rows.append({"Date": r["date"], "Tab": "3. IP Sale", "Details": f"{r.get('patient_name', '')} ({r.get('ip_num', '')} | Room: {r.get('room_num', '')})", "Cash (₹)": r["cash_paid"], "PhonePe (₹)": r["phonepe_paid"], "Total (₹)": r["total_paid"], "Balance (₹)": r["balance_amount"], "Staff": r.get("staff_name", "")})
    for _, r in f_dist.iterrows():
        unified_rows.append({"Date": r["date"], "Tab": "4. Distributor", "Details": f"{r.get('distributor_name', '')} (Bill: {r.get('bill_no', '')} | Stock: ₹{r['stock_amount']:,.0f})", "Cash (₹)": r["paid_cash"], "PhonePe (₹)": r["paid_phonepe"], "Total (₹)": r["total_paid"], "Balance (₹)": r["balance_amount"], "Staff": r.get("staff_name", "")})
    for _, r in f_exp.iterrows():
        unified_rows.append({"Date": r["date"], "Tab": "5. Expendature", "Details": f"{r.get('category', '')} - {r.get('notes', '')}", "Cash (₹)": r["cash_amount"], "PhonePe (₹)": 0.0, "Total (₹)": r["cash_amount"], "Balance (₹)": 0.0, "Staff": r.get("staff_name", "")})
    for _, r in f_ho.iterrows():
        unified_rows.append({"Date": r["date"], "Tab": "6. Owner Handover", "Details": f"Handover: ₹{r['handover_to_owner']:,.0f} | Counter Retained: ₹{r['retained_in_counter']:,.0f}", "Cash (₹)": r["handover_to_owner"], "PhonePe (₹)": 0.0, "Total (₹)": r["handover_to_owner"], "Balance (₹)": 0.0, "Staff": r.get("staff_name", "")})

    if unified_rows:
        df_unified = pd.DataFrame(unified_rows).sort_values(by="Date", ascending=False)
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

    # విడివిడి టేబుల్స్ చూడటానికి Expanders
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
