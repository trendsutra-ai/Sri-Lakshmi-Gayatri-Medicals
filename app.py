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
st.set_page_config(
    page_title="Sri Lakshmi Gayatri Medicals — Accounts & Expenditure",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# -----------------------------------------------------------------------------
# 2. CUSTOM CSS (Top-Aligned Larger Heading, Clean UI, Hide Share/Star/Pencil)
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
        padding-top: 2.75rem !important;
        padding-bottom: 2rem !important;
    }

    /* Banner Styling - హెడ్డింగ్ పెద్దదిగా, పైకి జరిపి, ఏ స్క్రీన్‌లోనూ కట్ అవ్వకుండా */
    .top-banner {
        background: linear-gradient(135deg, #0d9488 0%, #115e59 100%);
        padding: 1.25rem 1.75rem;
        border-radius: 14px;
        color: white;
        margin-top: 0rem;
        margin-bottom: 0.95rem;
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
        font-size: clamp(1.6rem, 3.2vw, 2.75rem);
        font-weight: 800;
        white-space: normal;
        word-break: break-word;
        line-height: 1.2;
        letter-spacing: 0.4px;
    }
    .banner-subtitle {
        margin: 6px 0 0 0;
        color: #e0f2fe;
        font-size: clamp(1.0rem, 1.55vw, 1.25rem);
        font-weight: 600;
        letter-spacing: 0.4px;
    }

    /* Smaller & cleaner Telugu text sizing across UI */
    html, body, [class*="st-"], .stMarkdown, .stMarkdown p, .stMarkdown li,
    label, .stTextInput label, .stSelectbox label, .stDateInput label, .stRadio label,
    .stCheckbox label, .stAlert, .stCaption, [data-testid="stCaptionContainer"] {
        font-size: 0.84rem !important;
        line-height: 1.38 !important;
    }
    h1, .stMarkdown h1 {
        font-size: 1.35rem !important;
    }
    h2, .stMarkdown h2 {
        font-size: 1.15rem !important;
    }
    h3, .stMarkdown h3, [data-testid="stSubheader"] {
        font-size: 1.02rem !important;
        font-weight: 700 !important;
    }
    h4, .stMarkdown h4 {
        font-size: 0.92rem !important;
        font-weight: 700 !important;
    }
    [data-testid="stMetricLabel"] {
        font-size: 0.78rem !important;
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
        padding: 5px 10px !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
        font-size: 0.82rem !important;
    }

    /* Placeholder (0.00 watermark) స్పష్టంగా కనిపించేలా */
    input::placeholder {
        opacity: 0.45 !important;
        font-style: italic;
    }

    /* Buttons & Metrics */
    .stButton>button, .stDownloadButton>button {
        border-radius: 8px;
        font-weight: 600;
        padding: 0.45rem 0.9rem;
        font-size: 0.84rem !important;
    }
    [data-testid="stMetricValue"] {
        font-size: 1.35rem !important;
        font-weight: 700 !important;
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

def reset_form_keys(keys_to_clear):
    for k in keys_to_clear:
        if k in st.session_state:
            del st.session_state[k]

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

def render_report_downloads(prefix_key, filename_base, df, summary_rows=None):
    """CSV మరియు వీలైతే Excel (.xlsx) డౌన్‌లోడ్ బటన్లు చూపిస్తుంది."""
    csv_bytes = df.drop(columns=[c for c in ["_dt", "Date_Sort"] if c in df.columns]).to_csv(index=False).encode("utf-8-sig") if (df is not None and not df.empty) else "No records found\n".encode("utf-8-sig")
    xlsx_bytes = build_excel_bytes({filename_base[:28]: df}, summary_rows=summary_rows)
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
            if "balance_amount" in m_disp.columns:
                m_disp["balance_amount"] = pd.to_numeric(m_disp["balance_amount"], errors="coerce").fillna(0.0).clip(lower=0.0)
            st.dataframe(m_disp, use_container_width=True)
        else:
            st.caption(f"{sel_ym} నెలకు రికార్డులు లేవు.")
        m_rows = _summary_rows(m_sub, f"Monthly ({sel_ym})")
        _show_metrics(m_rows)
        render_report_downloads(f"{tab_key}_m_{sel_ym}", f"{tab_key}_Monthly_{sel_ym}", m_sub, m_rows)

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
        op_date = st.date_input("తేదీ (Date - DD/MM/YYYY)*", value=date.today(), format="DD/MM/YYYY", key="op_date", on_change=reset_form_keys, args=(["op_cash", "op_phonepe", "op_notes"],))
        op_cash = amount_input("Cash (క్యాష్ వసూళ్లు ₹)", key="op_cash")
    with c2:
        op_staff = st.selectbox("Staff Name (ఎంట్రీ చేసిన వారు)", STAFF_NAMES, key="op_staff")
        op_phonepe = amount_input("PhonePe / UPI (ఆన్‌లైన్ వసూళ్లు ₹)", key="op_phonepe")
    
    op_notes = st.text_input("వివరాలు / రిమార్క్స్ (Optional)", placeholder="ఉదా: మార్నింగ్ & ఈవెనింగ్ OP సేల్స్", key="op_notes")
    op_total = op_cash + op_phonepe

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
    render_tab_daily_monthly_reports("op", "1. OP Sale", df_op, op_date, mode="cash_upi")

# =============================================================================
# TAB 2: 2. Dr Fees
# =============================================================================
elif selected_tab == "2. Dr Fees":
    st.subheader("🩺 2. Dr Fees (డాక్టర్ కన్సల్టేషన్ ఫీజులు)")
    
    c1, c2 = st.columns(2)
    with c1:
        dr_date = st.date_input("తేదీ (Date - DD/MM/YYYY)*", value=date.today(), format="DD/MM/YYYY", key="dr_date", on_change=reset_form_keys, args=(["dr_name", "dr_notes", "dr_cash", "dr_phonepe"],))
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
    render_tab_daily_monthly_reports("dr", "2. Dr Fees", df_dr, dr_date, mode="cash_upi")

# =============================================================================
# TAB 3: 3. IP Sale (PATIENT DROPDOWN + FULL IP HISTORY SHIFTED HERE)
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
        ip_entry_date = st.date_input("పేమెంట్ / ఎంట్రీ తేదీ (Date - DD/MM/YYYY)*", value=date.today(), format="DD/MM/YYYY", key="ip_entry_date", on_change=reset_form_keys, args=(["ip_notes", "ip_total_bill", "ip_cash_paid", "ip_phonepe_paid"],))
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
    ip_balance = max(0.0, ip_total_bill - ip_total_paid)
    new_overall_pat_bal = max(0.0, prev_pat_bal + ip_balance)

    if ip_total_paid > ip_total_bill and ip_total_bill > 0:
        st.caption("ℹ️ కట్టిన మొత్తం బిల్లు కంటే ఎక్కువగా ఉన్నప్పటికీ బ్యాలెన్స్ ₹0.00 గా చూపబడుతోంది.")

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
        elif False:
            pass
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
        st.markdown("#### 📋 అన్ని IP పేషెంట్ల బిల్లు & బ్యాలెన్స్ హిస్టరీ")
        disp_ip = df_ip.sort_values(by="entry_id", ascending=False).copy()
        disp_ip["date"] = disp_ip["date"].apply(format_ddmmyyyy)
        disp_ip["admit_date"] = disp_ip["admit_date"].apply(format_ddmmyyyy)
        disp_ip["discharge_date"] = disp_ip["discharge_date"].apply(format_ddmmyyyy)
        disp_ip["balance_amount"] = disp_ip["balance_amount"].apply(lambda x: max(0.0, float(x)))
        st.dataframe(disp_ip, use_container_width=True)
        render_delete_section(
            "IP_Sales", df_ip, "entry_id",
            lambda r: f"{format_ddmmyyyy(r['date'])} | {r['patient_name']} ({r['ip_num']}) | Paid: ₹{r['total_paid']:,.0f} ({r['entry_id']})"
        )
    render_tab_daily_monthly_reports("ip", "3. IP Sale", df_ip, ip_entry_date, mode="ip")

# =============================================================================
# TAB 4: 4. Distributor payments (FULL DISTRIBUTOR HISTORY SHIFTED HERE)
# =============================================================================
elif selected_tab == "4. Distributor payments":
    st.subheader("🚚 4. Distributor payments (స్టాక్ బిల్లులు, హిస్టరీ & చెల్లింపులు)")

    if "custom_distributors" not in st.session_state:
        st.session_state["custom_distributors"] = []

    sheet_dists = sorted(df_dist["distributor_name"].dropna().astype(str).unique().tolist()) if not df_dist.empty else []
    all_dists = sorted(list(set([d.strip().upper() for d in (sheet_dists + st.session_state["custom_distributors"]) if d.strip()])))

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

    prev_dist_stock = 0.0
    prev_dist_paid = 0.0
    prev_dist_bal = 0.0
    if dist_name and not df_dist.empty:
        d_hist = df_dist[df_dist["distributor_name"].astype(str).str.upper() == dist_name].sort_values(by="txn_id", ascending=False).copy()
        if not d_hist.empty:
            prev_dist_stock = float(d_hist["stock_amount"].sum())
            prev_dist_paid = float(d_hist["total_paid"].sum())
            prev_dist_bal = max(0.0, prev_dist_stock - prev_dist_paid)

            st.markdown(f"#### 📂 **{dist_name}** — పూర్తి ఖాతా & లావాదేవీల హిస్టరీ")
            dh1, dh2, dh3 = st.columns(3)
            dh1.metric("ఇప్పటివరకు మొత్తం స్టాక్", f"₹{prev_dist_stock:,.2f}")
            dh2.metric("ఇప్పటివరకు కట్టినది", f"₹{prev_dist_paid:,.2f}")
            dh3.metric("ఇప్పటివరకు మిగిలిన బాకీ", f"₹{prev_dist_bal:,.2f}")

            disp_d_hist = d_hist.copy()
            disp_d_hist["date"] = disp_d_hist["date"].apply(format_ddmmyyyy)
            disp_d_hist["balance_amount"] = disp_d_hist["balance_amount"].apply(lambda x: max(0.0, float(x)))
            st.dataframe(disp_d_hist, use_container_width=True)
            st.divider()

    c1, c2, c3 = st.columns(3)
    with c1:
        d_date = st.date_input("పేమెంట్ / బిల్లు తేదీ (Date - DD/MM/YYYY)*", value=date.today(), format="DD/MM/YYYY", key="d_date", on_change=reset_form_keys, args=(["d_bill", "d_stock", "d_notes", "d_cash", "d_phonepe"],))
        d_staff = st.selectbox("Staff Name", STAFF_NAMES, key="d_staff")
    with c2:
        bill_no = st.text_input("ఇన్‌వాయిస్ / బిల్ నంబర్", placeholder="INV-2045", key="d_bill")
        stock_amt = amount_input("Stock Amount (కొన్న స్టాక్ బిల్లు మొత్తం ₹)", key="d_stock")
        d_notes = st.text_input("వివరాలు / రిమార్క్స్", placeholder="ఉదా: కొత్త స్టాక్ / పాత బాకీ చెల్లింపు", key="d_notes")
    with c3:
        paid_cash = amount_input("Paid Amount — Cash (క్యాష్ చెల్లింపు ₹)", key="d_cash")
        paid_phonepe = amount_input("Paid Amount — PhonePe (ఆన్‌లైన్ చెల్లింపు ₹)", key="d_phonepe")

    total_paid_now = paid_cash + paid_phonepe
    bal_now = max(0.0, stock_amt - total_paid_now)
    updated_dist_bal = max(0.0, prev_dist_bal + bal_now)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Stock Amount", f"₹{stock_amt:,.2f}")
    m2.metric("Paid Amount (Cash + UPI)", f"₹{total_paid_now:,.2f}")
    m3.metric("ఈ బిల్లు బ్యాలెన్స్", f"₹{bal_now:,.2f}")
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
    st.subheader("📋 డిస్ట్రిబ్యూటర్ల వారీగా మొత్తం బ్యాలెన్స్ సారాంశం & అన్ని ట్రాన్సాక్షన్స్")
    if df_dist.empty:
        st.info("ఇంకా డిస్ట్రిబ్యూటర్ ఎంట్రీలు నమోదు కాలేదు.")
    else:
        summary_df = df_dist.groupby("distributor_name", as_index=False).agg(
            Stock_Amount=("stock_amount", "sum"),
            Paid_Cash=("paid_cash", "sum"),
            Paid_PhonePe=("paid_phonepe", "sum"),
            Paid_Amount=("total_paid", "sum")
        )
        summary_df["Balance_Amount"] = (summary_df["Stock_Amount"] - summary_df["Paid_Amount"]).clip(lower=0.0)
        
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

        st.markdown("#### 📜 అన్ని డిస్ట్రిబ్యూటర్ లావాదేవీల హిస్టరీ")
        all_d_disp = df_dist.sort_values(by="txn_id", ascending=False).copy()
        all_d_disp["date"] = all_d_disp["date"].apply(format_ddmmyyyy)
        all_d_disp["balance_amount"] = all_d_disp["balance_amount"].apply(lambda x: max(0.0, float(x)))
        st.dataframe(all_d_disp, use_container_width=True)

        render_delete_section(
            "Distributor_Ledger", df_dist, "txn_id",
            lambda r: f"{format_ddmmyyyy(r['date'])} | {r['distributor_name']} | Stock: ₹{r['stock_amount']:,.0f} | Paid: ₹{r['total_paid']:,.0f} ({r['txn_id']})"
        )
    render_tab_daily_monthly_reports("dist", "4. Distributor Payments", df_dist, d_date, mode="dist")

# =============================================================================
# TAB 5: 5. Expendature (ONLY CASH TRANSACTIONS — NO PHONEPE)
# =============================================================================
elif selected_tab == "5. Expendature":
    st.subheader("💸 5. Expendature (రోజువారీ ఖర్చులు — Only Cash)")
    st.info("ℹ️ గమనిక: ఈ విభాగంలో కేవలం **Cash** ద్వారా చేసిన ఖర్చులు మాత్రమే నమోదు చేయబడతాయి.")

    c1, c2 = st.columns(2)
    with c1:
        exp_date = st.date_input("తేదీ (Date - DD/MM/YYYY)*", value=date.today(), format="DD/MM/YYYY", key="exp_date", on_change=reset_form_keys, args=(["exp_cash_amt", "exp_notes"],))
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
                    st.error(res.get
