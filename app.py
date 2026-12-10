import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import base64
import os
from datetime import date
from google import genai

st.set_page_config(
    page_title="Sri Lakshmi Gayatri Medicals — Daily Handover & Ledger",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="collapsed"
)

if "theme_mode" not in st.session_state:
    st.session_state.theme_mode = "Light"

if "last_whatsapp_summary" not in st.session_state:
    st.session_state.last_whatsapp_summary = ""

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
    f'style="width:46px;height:46px;object-fit:contain;border-radius:10px;background:#ffffff;padding:3px;" />'
    if logo_src
    else '<div style="width:46px;height:46px;border-radius:10px;background:#ffffff;color:#0f766e;display:flex;align-items:center;justify-content:center;font-size:24px;font-weight:bold;">🏥</div>'
)

# Top bar: Light / Dark option at the top
top_l, top_r = st.columns([8, 2])
with top_r:
    selected_theme = st.radio(
        "Theme",
        ["☀️ Light", "🌙 Dark"],
        index=0 if st.session_state.theme_mode == "Light" else 1,
        horizontal=True,
        label_visibility="collapsed"
    )
    st.session_state.theme_mode = "Dark" if "Dark" in selected_theme else "Light"

is_dark = st.session_state.theme_mode == "Dark"

bg_color = "#0f172a" if is_dark else "#f8fafc"
text_color = "#f1f5f9" if is_dark else "#0f172a"
sub_color = "#cbd5e1" if is_dark else "#e2e8f0"
card_bg = "#1e293b" if is_dark else "#ffffff"
banner_bg = "linear-gradient(135deg, #115e59 0%, #042f2e 100%)" if is_dark else "linear-gradient(135deg, #0d9488 0%, #115e59 100%)"
border_color = "#5eead4" if is_dark else "#99f6e4"
plotly_template = "plotly_dark" if is_dark else "plotly_white"

st.markdown(f"""
<style>
    /* Hide Streamlit top toolbar (Share, Star, Pencil, GitHub, 3-dots) */
    [data-testid="stToolbar"],
    [data-testid="stDecoration"],
    [data-testid="stStatusWidget"],
    #MainMenu {{
        display: none !important;
        visibility: hidden !important;
    }}
    header[data-testid="stHeader"] {{
        background: transparent !important;
        height: 0px !important;
    }}
    .block-container {{
        padding-top: 1rem !important;
    }}

    .stApp {{
        background-color: {bg_color};
        color: {text_color};
    }}
    .top-banner {{
        background: {banner_bg};
        padding: 0.9rem 1.25rem;
        border-radius: 14px;
        border: 2px solid {border_color};
        color: #ffffff;
        margin-bottom: 1rem;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        text-align: center;
        gap: 6px;
    }}
    .banner-row {{
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 10px;
        max-width: 100%;
    }}
    .top-banner-title {{
        margin: 0;
        color: #ffffff;
        font-size: clamp(1.05rem, 2.2vw, 1.65rem);
        font-weight: 800;
        line-height: 1.2;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }}
    .top-banner-sub {{
        margin: 0;
        color: {sub_color};
        font-size: 0.88rem;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }}
    div[role="radiogroup"] {{
        flex-wrap: wrap;
        gap: 8px;
    }}
    .stButton>button {{
        border-radius: 8px;
        font-weight: 600;
    }}
    [data-testid="stMetric"] {{
        background-color: {card_bg};
        border: 1px solid rgba(148, 163, 184, 0.25);
        padding: 10px 14px;
        border-radius: 10px;
    }}
</style>
""", unsafe_allow_html=True)

APPS_SCRIPT_URL = st.secrets.get("APPS_SCRIPT_URL", "")
GEMINI_KEYS = st.secrets.get("GEMINI_KEYS", [])
STAFF_NAMES = st.secrets.get("STAFF_NAMES", ["Hema Chandra", "Staff 2"])
SECRET_DISTRIBUTORS = st.secrets.get("DISTRIBUTOR_NAMES", [])

@st.cache_data(ttl=30, show_spinner=False)
def fetch_backend_data(url: str, action: str):
    if not url:
        return {"status": "error", "message": "APPS_SCRIPT_URL సెట్ చేయబడలేదు (Streamlit Secrets చెక్ చేయండి)."}
    try:
        resp = requests.post(url, json={"action": action}, timeout=20)
        return resp.json()
    except Exception as e:
        return {"status": "error", "message": f"కనెక్షన్ ఎర్రర్: {str(e)}"}

def call_backend(payload: dict):
    if not APPS_SCRIPT_URL:
        return {"status": "error", "message": "APPS_SCRIPT_URL సెట్ చేయబడలేదు (Streamlit Secrets చెక్ చేయండి)."}
    try:
        resp = requests.post(APPS_SCRIPT_URL, json=payload, timeout=20)
        data = resp.json()
        if payload.get("action") in ["save_daily", "add_dist_txn"] and data.get("status") == "success":
            fetch_backend_data.clear()
        return data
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

st.markdown(f"""
<div class="top-banner">
    <div class="banner-row">
        {logo_html}
        <h1 class="top-banner-title">Sri Lakshmi Gayatri Medicals — డైలీ అకౌంట్స్ & డిస్ట్రిబ్యూటర్ లెడ్జర్</h1>
    </div>
    <p class="top-banner-sub">Collections (Cash & PhonePe) | ఖర్చులు | Distributor Stock & Balance | Owner Handover</p>
</div>
""", unsafe_allow_html=True)

daily_res = fetch_backend_data(APPS_SCRIPT_URL, "get_daily")
dist_res = fetch_backend_data(APPS_SCRIPT_URL, "get_dist_txns")

df_daily = pd.DataFrame(daily_res.get("entries", [])) if daily_res.get("status") == "success" else pd.DataFrame()
df_dist = pd.DataFrame(dist_res.get("txns", [])) if dist_res.get("status") == "success" else pd.DataFrame()

page = st.radio(
    "విభాగాన్ని ఎంచుకోండి:",
    [
        "📝 1. డైలీ లెక్కలు & Owner Handover",
        "🚚 2. Distributor స్టాక్ & బ్యాలెన్స్ ఖాతా",
        "📊 3. నెలవారీ రిపోర్ట్స్ & AI ఆడిట్"
    ],
    key="active_page",
    horizontal=True
)

st.divider()

if page == "📝 1. డైలీ లెక్కలు & Owner Handover":
    st.subheader("📝 రోజువారీ వసూళ్లు, ఖర్చులు & కౌంటర్ క్యాష్")

    suggested_opening = 0.0
    if not df_daily.empty and "actual_closing_cash" in df_daily.columns:
        df_sorted = df_daily.sort_values(by="date", ascending=False)
        suggested_opening = float(df_sorted.iloc[0]["actual_closing_cash"])

    if "opening_cash" not in st.session_state:
        st.session_state.opening_cash = suggested_opening

    c_top1, c_top2 = st.columns(2)
    with c_top1:
        entry_date = st.date_input("తేదీ (Date)", value=date.today(), key="daily_entry_date")
    with c_top2:
        staff_name = st.selectbox("ఎవరు ఎంట్రీ చేస్తున్నారు? (Staff Name)", STAFF_NAMES, key="daily_staff_name")

    auto_dist_cash = 0.0
    auto_dist_phonepe = 0.0
    if not df_dist.empty and "date" in df_dist.columns:
        today_dist = df_dist[df_dist["date"].astype(str) == str(entry_date)]
        if not today_dist.empty:
            auto_dist_cash = float(today_dist.get("paid_cash", pd.Series(dtype=float)).sum())
            auto_dist_phonepe = float(today_dist.get("paid_phonepe", pd.Series(dtype=float)).sum())

    col1, col2 = st.columns(2, gap="large")

    with col1:
        st.markdown("#### 💵 1. కౌంటర్ & Collections (OP / IP / Dr Fees / Medicines)")
        opening_cash = st.number_input("Opening Counter Cash (ఉదయం కౌంటర్ క్యాష్ ₹)", min_value=0.0, step=100.0, key="opening_cash")
        coll_cash = st.number_input("Collections — Cash (మొత్తం క్యాష్ వసూళ్లు ₹)", min_value=0.0, value=0.0, step=50.0, key="coll_cash")
        coll_phonepe = st.number_input("Collections — PhonePe (మొత్తం PhonePe వసూళ్లు ₹)", min_value=0.0, value=0.0, step=50.0, key="coll_phonepe")
        coll_note = st.text_input("Collections వివరాలు (ఐచ్ఛికం - ఉదా: OP: 4000, IP: 6000, Dr Fee: 2000)", key="coll_note")

    with col2:
        st.markdown("#### 💸 2. ఖర్చులు & డిస్ట్రిబ్యూటర్ పేమెంట్స్")
        exp_cash = st.number_input("Expenditure — Cash (క్యాష్ ఖర్చులు ₹)", min_value=0.0, value=0.0, step=20.0, key="exp_cash")
        exp_phonepe = st.number_input("Expenditure — PhonePe (ఆన్‌లైన్ ఖర్చులు ₹)", min_value=0.0, value=0.0, step=20.0, key="exp_phonepe")
        exp_note = st.text_input("ఖర్చుల వివరాలు (ఉదా: టీ/టిఫిన్, కవర్లు, కరెంట్ బిల్లు)", key="exp_note")

        st.markdown("---")
        st.caption("ఈ రోజు డిస్ట్రిబ్యూటర్లకు చెల్లించిన మొత్తం (Tab 2 లో ఎంటర్ చేస్తే ఆటోమేటిక్‌గా వస్తుంది):")
        d_c1, d_c2 = st.columns(2)
        with d_c1:
            dist_cash_today = st.number_input("Distributor Paid — Cash (₹)", min_value=0.0, value=auto_dist_cash, step=100.0, key="dist_cash_today")
        with d_c2:
            dist_phonepe_today = st.number_input("Distributor Paid — PhonePe (₹)", min_value=0.0, value=auto_dist_phonepe, step=100.0, key="dist_phonepe_today")

    expected_closing = opening_cash + coll_cash - (exp_cash + dist_cash_today)
    total_collection = coll_cash + coll_phonepe

    st.markdown("---")
    m1, m2, m3 = st.columns(3)
    m1.metric("మొత్తం Collections (Cash + PhonePe)", f"₹{total_collection:,.0f}")
    m2.metric("కౌంటర్‌లో ఉండాల్సిన క్యాష్ (Expected Cash)", f"₹{expected_closing:,.0f}")
    m3.metric("మొత్తం ఖర్చులు + డిస్ట్రిబ్యూటర్ (Cash)", f"₹{(exp_cash + dist_cash_today):,.0f}")

    diff_check = st.checkbox("కౌంటర్‌లో లెక్కించిన అసలు క్యాష్ (Actual Cash) వేరుగా ఉందా?", key="diff_check")
    if diff_check:
        actual_closing = st.number_input("Actual Closing Counter Cash (చేతిలో ఉన్న అసలు క్యాష్ ₹)", min_value=0.0, value=float(max(0.0, expected_closing)), step=10.0, key="actual_closing_input")
        diff = actual_closing - expected_closing
        if diff < 0:
            st.error(f"⚠️ క్యాష్ తక్కువగా ఉంది (Shortage): ₹{diff:,.2f}")
        elif diff > 0:
            st.warning(f"ℹ️ క్యాష్ ఎక్కువగా ఉంది (Excess): +₹{diff:,.2f}")
    else:
        actual_closing = expected_closing

    whatsapp_text = f"""🏥 *SRI LAKSHMI GAYATRI MEDICALS ({entry_date})*
👤 Staff: {staff_name}
----------------------------------
💰 *Opening Cash:* ₹{opening_cash:,.0f}

📥 *COLLECTIONS (OP/IP/Dr/Med):*
• Cash: ₹{coll_cash:,.0f}
• PhonePe: ₹{coll_phonepe:,.0f}
• *Total Collection:* ₹{total_collection:,.0f}
{f"• Note: {coll_note}" if coll_note else ""}

💸 *EXPENDITURE:*
• Cash Exp: ₹{exp_cash:,.0f}
• PhonePe Exp: ₹{exp_phonepe:,.0f}
{f"• Note: {exp_note}" if exp_note else ""}

🚚 *DISTRIBUTOR PAYMENTS:*
• Paid by Cash: ₹{dist_cash_today:,.0f}
• Paid by PhonePe: ₹{dist_phonepe_today:,.0f}
----------------------------------
🧮 *Expected Counter Cash:* ₹{expected_closing:,.0f}
✅ *Actual Cash in Hand:* ₹{actual_closing:,.0f}
{f"⚠️ *Cash Difference:* ₹{actual_closing - expected_closing:,.0f}" if actual_closing != expected_closing else "✨ *Cash Tally: 100% Matched*"}
"""
    st.session_state.last_whatsapp_summary = whatsapp_text

    if st.button("💾 డైలీ లెక్కలు సేవ్ చేయండి (Save Daily Accounts)", type="primary", use_container_width=True):
        with st.spinner("Google Sheets లో సేవ్ అవుతోంది..."):
            res = call_backend({
                "action": "save_daily",
                "date": str(entry_date),
                "staff_name": staff_name,
                "opening_cash": opening_cash,
                "coll_cash": coll_cash,
                "coll_phonepe": coll_phonepe,
                "coll_note": coll_note,
                "exp_cash": exp_cash,
                "exp_phonepe": exp_phonepe,
                "exp_note": exp_note,
                "dist_cash_today": dist_cash_today,
                "dist_phonepe_today": dist_phonepe_today,
                "actual_closing": actual_closing
            })
            if res.get("status") == "success":
                st.success(res.get("message"))
                st.balloons()
            else:
                st.error(res.get("message"))

    st.markdown("### 📲 ఓనర్‌కు పంపడానికి WhatsApp సారాంశం (Copy & Send)")
    st.code(st.session_state.last_whatsapp_summary, language="text")

elif page == "🚚 2. Distributor స్టాక్ & బ్యాలెన్స్ ఖాతా":
    st.subheader("🚚 డిస్ట్రిబ్యూటర్ స్టాక్ బిల్లులు & పేమెంట్స్ లెడ్జర్")
    st.caption("ఏ డిస్ట్రిబ్యూటర్ నుండి ఎంత స్టాక్ వచ్చింది, ఎంత కట్టాము (Cash / PhonePe), ఇంకా ఎంత బ్యాలెన్స్ బాకీ ఉందో ఇక్కడ స్పష్టంగా ఉంటుంది.")

    sheet_dists = df_dist["distributor_name"].dropna().astype(str).unique().tolist() if (not df_dist.empty and "distributor_name" in df_dist.columns) else []
    secret_dists = [str(d).strip().upper() for d in SECRET_DISTRIBUTORS] if isinstance(SECRET_DISTRIBUTORS, list) else []
    existing_dists = sorted(list(set(secret_dists + [str(d).strip().upper() for d in sheet_dists])))

    with st.expander("➕ కొత్త స్టాక్ బిల్లు / డిస్ట్రిబ్యూటర్ పేమెంట్ ఎంట్రీ చేయండి", expanded=True):
        c1, c2, c3 = st.columns(3)
        with c1:
            d_date = st.date_input("తేదీ (Date)", value=date.today(), key="d_date")
            d_staff = st.selectbox("ఎంట్రీ చేసిన వారు", STAFF_NAMES, key="d_staff")
            dist_choice = st.selectbox(
                "డిస్ట్రిబ్యూటర్ ఎంచుకోండి (లేదా కొత్త పేరు టైప్ చేయండి)",
                ["+ కొత్త డిస్ట్రిబ్యూటర్"] + existing_dists,
                key="dist_choice"
            )
            if dist_choice == "+ కొత్త డిస్ట్రిబ్యూటర్":
                dist_name = st.text_input("కొత్త డిస్ట్రిబ్యూటర్ పేరు*", placeholder="ఉదా: SRI BALAJI PHARMA", key="new_dist_name").upper().strip()
            else:
                dist_name = dist_choice
        with c2:
            bill_no = st.text_input("ఇన్‌వాయిస్ / బిల్ నంబర్", placeholder="INV-1045", key="dist_bill_no")
            txn_type = st.selectbox("లావాదేవీ రకం (Transaction Type)", [
                "Stock + Payment (కొత్త స్టాక్ & పేమెంట్)",
                "Only Stock Bill (కొత్త స్టాక్ మాత్రమే - అప్పు)",
                "Only Old Balance Payment (పాత బాకీ చెల్లింపు)"
            ], key="dist_txn_type")
            stock_amt = st.number_input("స్టాక్ బిల్లు మొత్తం (Stock Bill Amount ₹)", min_value=0.0, value=0.0, step=100.0, key="dist_stock_amt")
        with c3:
            paid_cash = st.number_input("కట్టిన మొత్తం — Cash (₹)", min_value=0.0, value=0.0, step=100.0, key="dist_paid_cash")
            paid_phonepe = st.number_input("కట్టిన మొత్తం — PhonePe/UPI (₹)", min_value=0.0, value=0.0, step=100.0, key="dist_paid_phonepe")
            d_notes = st.text_input("వివరాలు / రిమార్క్స్", placeholder="ఉదా: పాత బిల్లు క్లియర్", key="dist_notes")

        if st.button("💾 డిస్ట్రిబ్యూటర్ ఎంట్రీ సేవ్ చేయండి", type="primary", key="save_dist_btn"):
            if not dist_name:
                st.warning("దయచేసి డిస్ట్రిబ్యూటర్ పేరు ఎంటర్ చేయండి!")
            else:
                with st.spinner("సేవ్ అవుతోంది..."):
                    res = call_backend({
                        "action": "add_dist_txn",
                        "date": str(d_date),
                        "staff_name": d_staff,
                        "distributor_name": dist_name,
                        "bill_no": bill_no,
                        "txn_type": txn_type,
                        "stock_amount": stock_amt,
                        "paid_cash": paid_cash,
                        "paid_phonepe": paid_phonepe,
                        "notes": d_notes
                    })
                    if res.get("status") == "success":
                        st.success(res.get("message"))
                        st.rerun()
                    else:
                        st.error(res.get("message"))

    st.divider()
    st.subheader("📋 డిస్ట్రిబ్యూటర్ల వారీగా బ్యాలెన్స్ సారాంశం (Stock vs Paid vs Balance)")

    if df_dist.empty:
        st.info("ఇంకా డిస్ట్రిబ్యూటర్ వివరాలు నమోదు కాలేదు. పైన ఫారమ్ ద్వారా మొదటి బిల్లు ఎంటర్ చేయండి.")
    else:
        summary_df = df_dist.groupby("distributor_name", as_index=False).agg(
            Total_Stock_Amount=("stock_amount", "sum"),
            Paid_Cash=("paid_cash", "sum"),
            Paid_PhonePe=("paid_phonepe", "sum"),
            Total_Paid=("total_paid", "sum")
        )
        summary_df["Pending_Balance"] = summary_df["Total_Stock_Amount"] - summary_df["Total_Paid"]

        tot_stock = summary_df["Total_Stock_Amount"].sum()
        tot_paid = summary_df["Total_Paid"].sum()
        tot_bal = summary_df["Pending_Balance"].sum()

        k1, k2, k3 = st.columns(3)
        k1.metric("మొత్తం కొన్న స్టాక్ (Total Stock)", f"₹{tot_stock:,.0f}")
        k2.metric("మొత్తం కట్టినది (Total Paid)", f"₹{tot_paid:,.0f}")
        k3.metric("ఇంకా కట్టాల్సిన బ్యాలెన్స్ (Total Balance)", f"₹{tot_bal:,.0f}")

        display_summary = summary_df.rename(columns={
            "distributor_name": "డిస్ట్రిబ్యూటర్ పేరు",
            "Total_Stock_Amount": "మొత్తం స్టాక్ (₹)",
            "Paid_Cash": "కట్టిన Cash (₹)",
            "Paid_PhonePe": "కట్టిన PhonePe (₹)",
            "Total_Paid": "మొత్తం కట్టినది (₹)",
            "Pending_Balance": "మిగిలిన బ్యాలెన్స్ (₹)"
        })
        st.dataframe(display_summary, use_container_width=True)

        with st.expander("📜 అన్ని డిస్ట్రిబ్యూటర్ బిల్లులు & పేమెంట్స్ హిస్టరీ చూడండి"):
            st.dataframe(df_dist.sort_values(by="date", ascending=False), use_container_width=True)

elif page == "📊 3. నెలవారీ రిపోర్ట్స్ & AI ఆడిట్":
    st.subheader("📊 నెలవారీ రిపోర్ట్స్ & Gemini AI ఆడిట్")

    if df_daily.empty:
        st.info("రిపోర్ట్స్ చూడటానికి ముందుగా 'డైలీ లెక్కలు' ట్యాబ్‌లో ఎంట్రీ చేయండి.")
    else:
        df_daily = df_daily.copy()
        df_daily["date_dt"] = pd.to_datetime(df_daily["date"])
        df_daily["Month"] = df_daily["date_dt"].dt.strftime("%Y-%m")
        months = sorted(df_daily["Month"].unique(), reverse=True)

        sel_month = st.selectbox("నెల ఎంచుకోండి (Select Month):", months, key="report_sel_month")
        df_m = df_daily[df_daily["Month"] == sel_month].sort_values("date")

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("మొత్తం Collections", f"₹{df_m['total_collection'].sum():,.0f}")
        c2.metric("Cash vs PhonePe", f"₹{df_m['coll_cash'].sum():,.0f} / ₹{df_m['coll_phonepe'].sum():,.0f}")
        c3.metric("మొత్తం ఖర్చులు", f"₹{(df_m['exp_cash'].sum() + df_m['exp_phonepe'].sum()):,.0f}")
        c4.metric("డిస్ట్రిబ్యూటర్ పేమెంట్స్", f"₹{(df_m['dist_cash_today'].sum() + df_m['dist_phonepe_today'].sum()):,.0f}")

        fig = px.bar(
            df_m,
            x="date",
            y=["coll_cash", "coll_phonepe"],
            title=f"{sel_month} — రోజువారీ Cash vs PhonePe Collections",
            labels={"value": "మొత్తం (₹)", "date": "తేదీ", "variable": "రకం"},
            template=plotly_template
        )
        st.plotly_chart(fig, use_container_width=True)

        st.dataframe(df_m.drop(columns=["date_dt", "Month"]), use_container_width=True)

        st.divider()
        st.subheader("🤖 Gemini AI అకౌంటెంట్ ఆడిట్ (ఓనర్ రిపోర్ట్)")
        if st.button("✨ AI ఆడిట్ రిపోర్ట్ తయారు చేయండి", type="primary", key="generate_ai_audit_btn"):
            with st.spinner("Gemini AI లెక్కలను పరిశీలిస్తోంది..."):
                daily_records = df_m.drop(columns=["date_dt", "Month"]).to_dict(orient="records")
                dist_summary = []
                if not df_dist.empty:
                    s_df = df_dist.groupby("distributor_name", as_index=False).agg(
                        Stock=("stock_amount", "sum"),
                        Paid=("total_paid", "sum")
                    )
                    s_df["Balance"] = s_df["Stock"] - s_df["Paid"]
                    dist_summary = s_df.to_dict(orient="records")

                prompt = f"""
                నీవు ఒక హాస్పిటల్ ఫార్మసీ అకౌంటెంట్ ఆడిటర్‌వి. క్రింది డేటా ఆధారంగా ఫార్మసీ ఓనర్‌కు సులభమైన **తెలుగులో** స్పష్టమైన ఆడిట్ రిపోర్ట్ ఇవ్వండి:

                1. {sel_month} నెల రోజువారీ అకౌంట్స్:
                {daily_records}

                2. డిస్ట్రిబ్యూటర్ల స్టాక్ & బ్యాలెన్స్ వివరాలు:
                {dist_summary}

                రిపోర్ట్‌లో తప్పనిసరిగా ఉండాల్సిన అంశాలు:
                - **మొత్తం Collections సారాంశం:** Cash ద్వారా ఎంత, PhonePe ద్వారా ఎంత వచ్చింది?
                - **కౌంటర్ క్యాష్ ఆడిట్:** ఏ రోజుల్లోనైనా Expected Cash మరియు Actual Cash మధ్య తేడా వచ్చిందా? (తేడా లేకపోతే 100% ట్యాలీ అయిందని చెప్పండి).
                - **ఖర్చులు & డిస్ట్రిబ్యూటర్ పేమెంట్స్:** ఏ డిస్ట్రిబ్యూటర్‌కు ఎంత స్టాక్ వచ్చింది, ఎంత కట్టారు, ఇంకా ఎంత బ్యాలెన్స్ కట్టాల్సి ఉంది?
                - **ఓనర్‌కు 3 ముఖ్య సూచనలు:** క్యాష్ ఫ్లో మరియు స్టాక్ పేమెంట్స్ మెరుగుపరుచుకోవడానికి సలహాలు.
                """
                st.session_state.ai_audit_report = ask_gemini_ai(prompt)

        if "ai_audit_report" in st.session_state and st.session_state.ai_audit_report:
            st.markdown(st.session_state.ai_audit_report)
