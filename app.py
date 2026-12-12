import os
import io
import base64
import urllib.parse
from datetime import date, datetime
import pandas as pd
import requests
import streamlit as st
from PIL import Image
from google import genai

# =============================================================================
# 1. PAGE CONFIGURATION & FAVICON
# =============================================================================
favicon_img = Image.open("logo.png") if os.path.exists("logo.png") else "🏥"

st.set_page_config(
    page_title="Sri Lakshmi Gayatri Medicals — Accounts & Expenditure",
    page_icon=favicon_img,
    layout="wide",
    initial_sidebar_state="collapsed",
)

# =============================================================================
# 2. CUSTOM CSS STYLING
# =============================================================================
st.markdown(
    """
<style>
    [data-testid="stToolbarActions"],
    [data-testid="stDecoration"],
    .stDeployButton,
    button[kind="header"] {
        display: none !important;
    }
    #MainMenu {
        visibility: visible !important;
    }
    header[data-testid="stHeader"] {
        background: transparent !important;
    }
    .block-container {
        padding-top: 2.2rem !important;
        padding-bottom: 2.5rem !important;
    }

    /* Top Banner with Transparent Round Logo */
    .top-banner {
        background: linear-gradient(135deg, #0d9488 0%, #115e59 100%);
        padding: 1.15rem 1.7rem;
        border-radius: 14px;
        color: white;
        margin-top: 0rem;
        margin-bottom: 1rem;
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: center;
        gap: 20px;
        box-shadow: 0 4px 14px rgba(13, 148, 136, 0.24);
        text-align: center;
        overflow: visible;
    }
    .banner-text-box {
        display: flex;
        flex-direction: column;
        align-items: flex-start;
        justify-content: center;
        min-width: 0;
        max-width: 100%;
        text-align: left;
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
        margin: 4px 0 0 0;
        color: #ccfbf1;
        font-size: clamp(0.95rem, 1.45vw, 1.15rem);
        font-weight: 500;
        letter-spacing: 0.4px;
        opacity: 0.94;
    }

    /* Centered Department Selector Label & 7-Tab Radio Pills */
    [data-testid="stRadio"] > label {
        display: block !important;
        width: 100% !important;
        text-align: center !important;
        font-size: 1.08rem !important;
        font-weight: 700 !important;
        margin-bottom: 6px !important;
    }
    div[role="radiogroup"] {
        flex-wrap: wrap;
        justify-content: center !important;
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

    .summary-card {
        background: rgba(13, 148, 136, 0.05);
        border: 1px solid rgba(13, 148, 136, 0.22);
        border-radius: 12px;
        padding: 1rem 1.2rem;
        margin-top: 0.6rem;
        margin-bottom: 0.8rem;
    }

    input::placeholder {
        opacity: 0.45 !important;
        font-style: italic;
    }
    .stButton>button, .stDownloadButton>button {
        border-radius: 8px;
        font-weight: 600;
        padding: 0.5rem 1rem;
    }
    [data-testid="stMetricValue"] {
        font-size: 1.45rem !important;
        font-weight: 700 !important;
    }
</style>
""",
    unsafe_allow_html=True,
)

# =============================================================================
# 3. HEADER BANNER RENDER
# =============================================================================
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
    f'style="width:96px;height:96px;border-radius:50%;object-fit:contain;background:transparent;padding:0;flex-shrink:0;" />'
    if logo_src
    else '<div style="width:96px;height:96px;border-radius:50%;background:rgba(255,255,255,0.18);color:#ffffff;display:flex;align-items:center;justify-content:center;font-size:36px;font-weight:bold;flex-shrink:0;">🏥</div>'
)

st.markdown(
    f"""
<div class="top-banner">
    {logo_html}
    <div class="banner-text-box">
        <div class="banner-title">Sri Lakshmi Gayatri Medicals</div>
        <div class="banner-subtitle">Daily, Monthly Accounts &amp; Expenditure</div>
    </div>
</div>
""",
    unsafe_allow_html=True,
)

# =============================================================================
# 4. CONSTANTS & UTILITY FUNCTIONS
# =============================================================================
GAS_URL = st.secrets.get("GAS_URL", os.environ.get("GAS_URL", ""))
STAFF_LIST = ["Hemachandra", "Ramesh", "Suresh", "Kavitha", "Other"]
EXPENSE_CATEGORIES = [
    "Electricity / Power Bill",
    "Staff Tea / Snacks",
    "Cleaning / Maintenance",
    "Stationery / Printing",
    "Transport / Delivery",
    "Miscellaneous",
]
MONTHS_LIST = [
    "01 - January",
    "02 - February",
    "03 - March",
    "04 - April",
    "05 - May",
    "06 - June",
    "07 - July",
    "08 - August",
    "09 - September",
    "10 - October",
    "11 - November",
    "12 - December",
]


def to_num(val):
    try:
        if val is None or val == "":
            return 0.0
        s = str(val).replace("₹", "").replace(",", "").strip()
        return float(s) if s else 0.0
    except Exception:
        return 0.0


def fmt_ddmmyyyy(d):
    if isinstance(d, (date, datetime)):
        return d.strftime("%d/%m/%Y")
    return str(d).strip()


def parse_dt(val):
    if val is None:
        return pd.NaT
    s = str(val).strip()
    if not s:
        return pd.NaT
    for fmt in ("%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y", "%m/%d/%Y"):
        try:
            return pd.to_datetime(datetime.strptime(s[:10], fmt))
        except Exception:
            continue
    return pd.to_datetime(s, errors="coerce")


def filter_by_date_str(df, target_date_str, date_col="date"):
    if df is None or df.empty or date_col not in df.columns:
        return pd.DataFrame()
    return df[df[date_col].astype(str).str.strip() == str(target_date_str).strip()].copy()


def filter_by_month_year(df, month_idx, year_val, date_col="date"):
    if df is None or df.empty or date_col not in df.columns:
        return pd.DataFrame()
    tmp = df.copy()
    tmp["_dt"] = tmp[date_col].apply(parse_dt)
    tmp = tmp.dropna(subset=["_dt"])
    return tmp[(tmp["_dt"].dt.month == int(month_idx)) & (tmp["_dt"].dt.year == int(year_val))].copy()


def post_action(payload):
    if not GAS_URL:
        st.warning("GAS_URL సెట్ చేయలేదు. st.secrets['GAS_URL'] లో మీ Google Apps Script Web App URL ఇవ్వండి.")
        return False, {}
    try:
        resp = requests.post(GAS_URL, json=payload, timeout=25)
        data = resp.json() if resp.text else {}
        if resp.status_code == 200 and data.get("status", "ok") != "error":
            return True, data
        return False, data
    except Exception as e:
        st.error(f"Server Error: {e}")
        return False, {}


@st.cache_data(ttl=15, show_spinner=False)
def load_all_sheets():
    empty_bundle = {
        "op": pd.DataFrame(),
        "dr": pd.DataFrame(),
        "ip": pd.DataFrame(),
        "dist": pd.DataFrame(),
        "exp": pd.DataFrame(),
        "handover": pd.DataFrame(),
    }
    if not GAS_URL:
        return empty_bundle
    try:
        resp = requests.get(GAS_URL, params={"action": "get_all"}, timeout=25)
        raw = resp.json() if resp.text else {}
        bundle = {}
        for k in empty_bundle.keys():
            rows = raw.get(k, [])
            bundle[k] = pd.DataFrame(rows) if isinstance(rows, list) else pd.DataFrame()
        return bundle
    except Exception:
        return empty_bundle


def refresh_data():
    load_all_sheets.clear()
    st.rerun()


def reset_form_keys(keys_dict):
    """ఫామ్ ఇన్‌పుట్ ఫీల్డ్‌లను తిరిగి డిఫాల్ట్ (0.0 / ఖాళీ) విలువలకు రీసెట్ చేస్తుంది."""
    for k, v in keys_dict.items():
        st.session_state[k] = v


def build_excel_bytes(sheets_dict, summary_rows=None):
    """ఒకటి లేదా అంతకంటే ఎక్కువ డేటా టేబుళ్లను శుభ్రమైన Excel (.xlsx) ఫైల్ బైట్స్‌గా తయారు చేస్తుంది."""
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        if summary_rows:
            pd.DataFrame(summary_rows).to_excel(writer, sheet_name="Summary", index=False)
        for sname, df in sheets_dict.items():
            clean_name = str(sname)[:31]
            if df is None or df.empty:
                pd.DataFrame([{"Info": "No records found"}]).to_excel(writer, sheet_name=clean_name, index=False)
            else:
                drop_cols = [c for c in ["_dt"] if c in df.columns]
                df.drop(columns=drop_cols).to_excel(writer, sheet_name=clean_name, index=False)
    output.seek(0)
    return output.getvalue()


def build_csv_bytes(df):
    if df is None or df.empty:
        return "No records found
".encode("utf-8-sig")
    drop_cols = [c for c in ["_dt"] if c in df.columns]
    return df.drop(columns=drop_cols).to_csv(index=False).encode("utf-8-sig")


def render_download_buttons(prefix_key, filename_base, df, summary_rows=None):
    """ప్రతి ట్యాబ్ రిపోర్ట్ కింద Excel (.xlsx) మరియు CSV డౌన్‌లోడ్ బటన్లు చూపిస్తుంది."""
    d1, d2 = st.columns(2)
    xlsx_data = build_excel_bytes({filename_base[:28]: df}, summary_rows=summary_rows)
    csv_data = build_csv_bytes(df)
    d1.download_button(
        label=f"📥 Download Excel ({filename_base}.xlsx)",
        data=xlsx_data,
        file_name=f"{filename_base}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True,
        key=f"dl_xlsx_{prefix_key}",
    )
    d2.download_button(
        label=f"📄 Download CSV ({filename_base}.csv)",
        data=csv_data,
        file_name=f"{filename_base}.csv",
        mime="text/csv",
        use_container_width=True,
        key=f"dl_csv_{prefix_key}",
    )


def render_delete_expander(sheet_key, df, id_col="entry_id", title="🗑️ తప్పు ఎంట్రీని తొలగించండి (Delete Wrong Entry)"):
    if df is None or df.empty or id_col not in df.columns:
        return
    ids = [str(x) for x in df[id_col].dropna().astype(str).tolist() if str(x).strip()]
    if not ids:
        return
    with st.expander(title):
        sel_id = st.selectbox("తొలగించాల్సిన Entry ID ఎంచుకోండి", ids, key=f"del_sel_{sheet_key}")
        if st.button("ఎంట్రీని శాశ్వతంగా తొలగించు", key=f"del_btn_{sheet_key}", type="secondary"):
            ok, _ = post_action({"action": "delete", "sheet": sheet_key, "entry_id": sel_id})
            if ok:
                st.success(f"Entry {sel_id} తొలగించబడింది.")
                refresh_data()


def render_tab_daily_and_monthly_reports(tab_key, tab_label, full_df, selected_date_str, mode="cash_upi"):
    """
    అన్ని ట్యాబ్‌లలో (1 to 6) విడివిడిగా:
      - Daily Report (తేదీ ఆధారంగా) + Grand Total / Balance + Excel & CSV Download
      - Monthly Report (నెల & సంవత్సరం ఆధారంగా) + Grand Total / Balance + Excel & CSV Download
    అందిస్తుంది.
    """
    st.markdown("---")
    st.markdown(f"### 📑 {tab_label} — Daily & Monthly Reports (అధికారిక టోటల్స్ & డౌన్‌లోడ్)")

    rep_mode = st.radio(
        "రిపోర్ట్ రకం ఎంచుకోండి",
        ["📅 Daily Report", "📆 Monthly Report", "📊 Daily & Monthly (రెండూ)"],
        horizontal=True,
        key=f"rep_mode_{tab_key}",
    )

    def _sum_col(df, col):
        if df is None or df.empty or col not in df.columns:
            return 0.0
        return df[col].apply(to_num).sum()

    def _compute_summary(sub_df, period_title):
        if sub_df is None or sub_df.empty:
            if mode == "cash_upi":
                return [
                    {"Period": period_title, "Metric": "Cash Total", "Amount (₹)": 0.0},
                    {"Period": period_title, "Metric": "PhonePe Total", "Amount (₹)": 0.0},
                    {"Period": period_title, "Metric": "Grand Total", "Amount (₹)": 0.0},
                ]
            elif mode in ("ip", "dist"):
                return [
                    {"Period": period_title, "Metric": "Grand Total Bills", "Amount (₹)": 0.0},
                    {"Period": period_title, "Metric": "Grand Total Paid", "Amount (₹)": 0.0},
                    {"Period": period_title, "Metric": "Total Cash", "Amount (₹)": 0.0},
                    {"Period": period_title, "Metric": "Total PhonePe", "Amount (₹)": 0.0},
                    {"Period": period_title, "Metric": "Balance", "Amount (₹)": 0.0},
                ]
            elif mode == "exp":
                return [
                    {"Period": period_title, "Metric": "Grand Total Expenditure", "Amount (₹)": 0.0},
                    {"Period": period_title, "Metric": "Entries Count", "Amount (₹)": 0},
                ]
            else:
                return [
                    {"Period": period_title, "Metric": "Grand Total Handover Cash", "Amount (₹)": 0.0},
                    {"Period": period_title, "Metric": "Total Counter Cash", "Amount (₹)": 0.0},
                ]

        if mode == "cash_upi":
            c_s = _sum_col(sub_df, "cash")
            u_s = _sum_col(sub_df, "phonepe")
            g_s = _sum_col(sub_df, "total") if "total" in sub_df.columns else (c_s + u_s)
            return [
                {"Period": period_title, "Metric": "Cash Total", "Amount (₹)": round(c_s, 2)},
                {"Period": period_title, "Metric": "PhonePe Total", "Amount (₹)": round(u_s, 2)},
                {"Period": period_title, "Metric": "Grand Total", "Amount (₹)": round(g_s, 2)},
            ]
        elif mode in ("ip", "dist"):
            bill_col = "total_amount" if "total_amount" in sub_df.columns else "bill_amount"
            b_s = _sum_col(sub_df, bill_col)
            cp_s = _sum_col(sub_df, "cash_paid")
            up_s = _sum_col(sub_df, "phonepe_paid")
            p_s = _sum_col(sub_df, "total_paid") if "total_paid" in sub_df.columns else (cp_s + up_s)
            bal_s = max(0.0, b_s - p_s)
            return [
                {"Period": period_title, "Metric": "Grand Total Bills", "Amount (₹)": round(b_s, 2)},
                {"Period": period_title, "Metric": "Grand Total Paid", "Amount (₹)": round(p_s, 2)},
                {"Period": period_title, "Metric": "Total Cash", "Amount (₹)": round(cp_s, 2)},
                {"Period": period_title, "Metric": "Total PhonePe", "Amount (₹)": round(up_s, 2)},
                {"Period": period_title, "Metric": "Balance", "Amount (₹)": round(bal_s, 2)},
            ]
        elif mode == "exp":
            a_s = _sum_col(sub_df, "amount")
            return [
                {"Period": period_title, "Metric": "Grand Total Expenditure", "Amount (₹)": round(a_s, 2)},
                {"Period": period_title, "Metric": "Entries Count", "Amount (₹)": len(sub_df)},
            ]
        else:
            ho_s = _sum_col(sub_df, "handover_cash")
            cnt_s = _sum_col(sub_df, "counter_cash")
            cin_s = _sum_col(sub_df, "cash_in")
            pin_s = _sum_col(sub_df, "phonepe_in")
            return [
                {"Period": period_title, "Metric": "Total Cash In", "Amount (₹)": round(cin_s, 2)},
                {"Period": period_title, "Metric": "Total PhonePe In", "Amount (₹)": round(pin_s, 2)},
                {"Period": period_title, "Metric": "Grand Total Handover Cash", "Amount (₹)": round(ho_s, 2)},
                {"Period": period_title, "Metric": "Total Counter Cash", "Amount (₹)": round(cnt_s, 2)},
            ]

    def _render_metrics_ui(summary_list, label_prefix):
        vals = {item["Metric"]: item["Amount (₹)"] for item in summary_list}
        if mode == "cash_upi":
            c1, c2, c3 = st.columns(3)
            c1.metric(f"{label_prefix} Cash Total", f"₹{vals['Cash Total']:,.2f}")
            c2.metric(f"{label_prefix} PhonePe Total", f"₹{vals['PhonePe Total']:,.2f}")
            c3.metric(f"{label_prefix} Grand Total", f"₹{vals['Grand Total']:,.2f}")
        elif mode in ("ip", "dist"):
            c1, c2, c3, c4 = st.columns(4)
            c1.metric(f"{label_prefix} Grand Total Bills", f"₹{vals['Grand Total Bills']:,.2f}")
            c2.metric(
                f"{label_prefix} Grand Total Paid",
                f"₹{vals['Grand Total Paid']:,.2f}",
                delta=f"Cash: ₹{vals['Total Cash']:,.0f} | UPI: ₹{vals['Total PhonePe']:,.0f}",
            )
            c3.metric(f"{label_prefix} Total Cash", f"₹{vals['Total Cash']:,.2f}")
            c4.metric(f"{label_prefix} Balance", f"₹{vals['Balance']:,.2f}")
        elif mode == "exp":
            c1, c2 = st.columns(2)
            c1.metric(f"{label_prefix} Grand Total Expenditure", f"₹{vals['Grand Total Expenditure']:,.2f}")
            c2.metric(f"{label_prefix} Entries Count", f"{int(vals['Entries Count'])}")
        else:
            c1, c2, c3, c4 = st.columns(4)
            c1.metric(f"{label_prefix} Total Cash In", f"₹{vals['Total Cash In']:,.2f}")
            c2.metric(f"{label_prefix} Total PhonePe In", f"₹{vals['Total PhonePe In']:,.2f}")
            c3.metric(f"{label_prefix} Grand Total Handover", f"₹{vals['Grand Total Handover Cash']:,.2f}")
            c4.metric(f"{label_prefix} Counter Cash", f"₹{vals['Total Counter Cash']:,.2f}")

    show_daily = rep_mode in ("📅 Daily Report", "📊 Daily & Monthly (రెండూ)")
    show_monthly = rep_mode in ("📆 Monthly Report", "📊 Daily & Monthly (రెండూ)")

    if show_daily:
        daily_df = filter_by_date_str(full_df, selected_date_str, "date")
        if not daily_df.empty and "balance_amount" in daily_df.columns:
            daily_df["balance_amount"] = daily_df["balance_amount"].apply(lambda x: max(0.0, to_num(x)))
        st.markdown(f"#### 📅 Daily Report — తేదీ: `{selected_date_str}`")
        if not daily_df.empty:
            st.dataframe(daily_df, use_container_width=True, hide_index=True)
        else:
            st.info(f"{selected_date_str} తేదీకి ఎంట్రీలు లేవు.")
        d_summary = _compute_summary(daily_df, f"Daily ({selected_date_str})")
        _render_metrics_ui(d_summary, f"Daily ({selected_date_str})")
        safe_date_fn = selected_date_str.replace("/", "-")
        render_download_buttons(
            f"{tab_key}_daily_{safe_date_fn}",
            f"{tab_key}_Daily_Report_{safe_date_fn}",
            daily_df,
            summary_rows=d_summary,
        )

    if show_monthly:
        today_obj = date.today()
        m_col1, m_col2 = st.columns(2)
        sel_month_label = m_col1.selectbox(
            "నెల (Month) ఎంచుకోండి",
            MONTHS_LIST,
            index=today_obj.month - 1,
            key=f"rep_month_{tab_key}",
        )
        sel_year = m_col2.number_input(
            "సంవత్సరం (Year)",
            min_value=2020,
            max_value=2035,
            value=today_obj.year,
            step=1,
            key=f"rep_year_{tab_key}",
        )
        sel_month_num = int(sel_month_label.split(" - ")[0])
        monthly_df = filter_by_month_year(full_df, sel_month_num, int(sel_year), "date")
        if not monthly_df.empty and "balance_amount" in monthly_df.columns:
            monthly_df["balance_amount"] = monthly_df["balance_amount"].apply(lambda x: max(0.0, to_num(x)))
        month_tag = f"{sel_month_label.split(' - ')[1]}_{int(sel_year)}"
        month_title = f"{sel_month_label.split(' - ')[1]} {int(sel_year)}"
        st.markdown(f"#### 📆 Monthly Report — `{month_title}`")
        if not monthly_df.empty:
            drop_cols = [c for c in ["_dt"] if c in monthly_df.columns]
            st.dataframe(monthly_df.drop(columns=drop_cols), use_container_width=True, hide_index=True)
        else:
            st.info(f"{month_title} కు సంబంధించిన ఎంట్రీలు లేవు.")
        m_summary = _compute_summary(monthly_df, f"Monthly ({month_title})")
        _render_metrics_ui(m_summary, f"Monthly ({month_title})")
        render_download_buttons(
            f"{tab_key}_monthly_{month_tag}",
            f"{tab_key}_Monthly_Report_{month_tag}",
            monthly_df,
            summary_rows=m_summary,
        )


data_bundle = load_all_sheets()
op_df = data_bundle["op"]
dr_df = data_bundle["dr"]
ip_df = data_bundle["ip"]
dist_df = data_bundle["dist"]
exp_df = data_bundle["exp"]
ho_df = data_bundle["handover"]

# =============================================================================
# 5. DEPARTMENT SELECTOR (7 TABS)
# =============================================================================
TABS = [
    "1. OP Sale",
    "2. Dr Fees",
    "3. IP Sale",
    "4. Distributor payments",
    "5. Expendature",
    "6. Owner Handover",
    "7. Monthly Report",
]

selected_tab = st.radio("విభాగాన్ని ఎంచుకోండి :", TABS, horizontal=True, key="dept_radio")
st.divider()

# =============================================================================
# TAB 1: 1. OP SALE
# =============================================================================
if selected_tab == "1. OP Sale":
    st.markdown("## 💊 1. OP Sale (ఔట్ పేషెంట్ మందుల అమ్మకాలు)")

    c1, c2 = st.columns(2)
    op_date = c1.date_input("తేదీ (Date - DD/MM/YYYY)*", value=date.today(), format="DD/MM/YYYY", key="op_date")
    op_date_str = fmt_ddmmyyyy(op_date)
    op_staff = c2.selectbox("Staff Name (ఎంట్రీ చేసిన వారు)", STAFF_LIST, key="op_staff")

    c3, c4 = st.columns(2)
    op_cash = c3.number_input("Cash (క్యాష్ వసూళ్లు ₹)", min_value=0.0, step=10.0, value=0.0, key="op_cash")
    op_phonepe = c4.number_input("PhonePe / UPI (ఆన్‌లైన్ వసూళ్లు ₹)", min_value=0.0, step=10.0, value=0.0, key="op_phonepe")

    op_notes = st.text_input("వివరాలు / రిమార్క్స్ (Optional)", placeholder="ఉదా: మార్నింగ్ & ఈవెనింగ్ OP సేల్స్", key="op_notes")

    entry_total = to_num(op_cash) + to_num(op_phonepe)
    m1, m2, m3 = st.columns(3)
    m1.metric("ప్రస్తుత Cash", f"₹{to_num(op_cash):,.2f}")
    m2.metric("ప్రస్తుత PhonePe", f"₹{to_num(op_phonepe):,.2f}")
    m3.metric("ఈ ఎంట్రీ మొత్తం", f"₹{entry_total:,.2f}")

    b1, b2 = st.columns([3, 1])
    if b1.button("💾 OP Sale సేవ్ చేయండి", use_container_width=True, type="primary", key="save_op"):
        eid = f"OP-{int(datetime.now().timestamp())}"
        row = {
            "entry_id": eid,
            "date": op_date_str,
            "staff_name": op_staff,
            "cash": to_num(op_cash),
            "phonepe": to_num(op_phonepe),
            "total": entry_total,
            "notes": op_notes.strip(),
        }
        ok, _ = post_action({"action": "add", "sheet": "op", "row": row})
        if ok:
            st.success(f"OP Sale (₹{entry_total:,.2f}) సేవ్ అయింది!")
            reset_form_keys({"op_cash": 0.0, "op_phonepe": 0.0, "op_notes": ""})
            refresh_data()

    if b2.button("🔄 Reset Form", use_container_width=True, key="reset_op"):
        reset_form_keys({"op_cash": 0.0, "op_phonepe": 0.0, "op_notes": ""})
        st.rerun()

    st.markdown("### 📜 ఇటీవలి OP Sale ఎంట్రీలు")
    day_op = filter_by_date_str(op_df, op_date_str, "date")
    if not day_op.empty:
        cols = [c for c in ["entry_id", "date", "staff_name", "cash", "phonepe", "total", "notes"] if c in day_op.columns]
        st.dataframe(day_op[cols], use_container_width=True, hide_index=True)
    else:
        st.info(f"{op_date_str} తేదీకి OP Sale ఎంట్రీలు లేవు.")

    render_tab_daily_and_monthly_reports("op", "1. OP Sale", op_df, op_date_str, mode="cash_upi")
    render_delete_expander("op", op_df)

# =============================================================================
# TAB 2: 2. DR FEES
# =============================================================================
elif selected_tab == "2. Dr Fees":
    st.markdown("## 👨‍⚕️ 2. Dr Fees (డాక్టర్ కన్సల్టేషన్ ఫీజులు)")

    c1, c2, c3 = st.columns(3)
    dr_date = c1.date_input("తేదీ (Date - DD/MM/YYYY)*", value=date.today(), format="DD/MM/YYYY", key="dr_date")
    dr_date_str = fmt_ddmmyyyy(dr_date)
    dr_name = c2.text_input("Doctor Name (డాక్టర్ పేరు)*", placeholder="ఉదా: Dr. Sharma", key="dr_name")
    dr_staff = c3.selectbox("Staff Name", STAFF_LIST, key="dr_staff")

    c4, c5 = st.columns(2)
    dr_cash = c4.number_input("Cash (క్యాష్ ఫీజు ₹)", min_value=0.0, step=10.0, value=0.0, key="dr_cash")
    dr_phonepe = c5.number_input("PhonePe / UPI (ఆన్‌లైన్ ఫీజు ₹)", min_value=0.0, step=10.0, value=0.0, key="dr_phonepe")

    dr_notes = st.text_input("వివరాలు / రిమార్క్స్ (Optional)", placeholder="OP/IP కన్సల్టేషన్ వివరాలు", key="dr_notes")

    dr_entry_total = to_num(dr_cash) + to_num(dr_phonepe)
    m1, m2, m3 = st.columns(3)
    m1.metric("ప్రస్తుత Cash", f"₹{to_num(dr_cash):,.2f}")
    m2.metric("ప్రస్తుత PhonePe", f"₹{to_num(dr_phonepe):,.2f}")
    m3.metric("ఈ ఎంట్రీ మొత్తం", f"₹{dr_entry_total:,.2f}")

    b1, b2 = st.columns([3, 1])
    if b1.button("💾 Dr Fees సేవ్ చేయండి", use_container_width=True, type="primary", key="save_dr"):
        eid = f"DR-{int(datetime.now().timestamp())}"
        row = {
            "entry_id": eid,
            "date": dr_date_str,
            "staff_name": dr_staff,
            "doctor_name": dr_name.strip(),
            "cash": to_num(dr_cash),
            "phonepe": to_num(dr_phonepe),
            "total": dr_entry_total,
            "notes": dr_notes.strip(),
        }
        ok, _ = post_action({"action": "add", "sheet": "dr", "row": row})
        if ok:
            st.success(f"Dr Fees (₹{dr_entry_total:,.2f}) సేవ్ అయింది!")
            reset_form_keys({"dr_name": "", "dr_cash": 0.0, "dr_phonepe": 0.0, "dr_notes": ""})
            refresh_data()

    if b2.button("🔄 Reset Form", use_container_width=True, key="reset_dr"):
        reset_form_keys({"dr_name": "", "dr_cash": 0.0, "dr_phonepe": 0.0, "dr_notes": ""})
        st.rerun()

    st.markdown("### 📜 ఇటీవలి Dr Fees ఎంట్రీలు")
    day_dr = filter_by_date_str(dr_df, dr_date_str, "date")
    if not day_dr.empty:
        cols = [
            c
            for c in ["entry_id", "date", "doctor_name", "staff_name", "cash", "phonepe", "total", "notes"]
            if c in day_dr.columns
        ]
        st.dataframe(day_dr[cols], use_container_width=True, hide_index=True)
    else:
        st.info(f"{dr_date_str} తేదీకి Dr Fees ఎంట్రీలు లేవు.")

    render_tab_daily_and_monthly_reports("dr", "2. Dr Fees", dr_df, dr_date_str, mode="cash_upi")
    render_delete_expander("dr", dr_df)

# =============================================================================
# TAB 3: 3. IP SALE (PATIENT BILLS & BALANCE HISTORY)
# =============================================================================
elif selected_tab == "3. IP Sale":
    st.markdown("## 🏥 3. IP Sale (ఇన్‌పేషెంట్ బిల్లులు & పేమెంట్స్)")

    c1, c2, c3 = st.columns(3)
    ip_date = c1.date_input("తేదీ (Date - DD/MM/YYYY)*", value=date.today(), format="DD/MM/YYYY", key="ip_date")
    ip_date_str = fmt_ddmmyyyy(ip_date)
    ip_staff = c2.selectbox("Staff Name", STAFF_LIST, key="ip_staff")
    patient_name = c3.text_input("Patient Name (పేషెంట్ పేరు)*", placeholder="ఉదా: k", key="ip_patient")

    c4, c5, c6 = st.columns(3)
    ip_num = c4.text_input("IP Number (IP నంబర్)*", placeholder="ఉదా: 103", key="ip_num")
    room_num = c5.text_input("Room / Ward No", placeholder="ఉదా: 1", key="ip_room")
    admit_date = c6.date_input("Admit Date (చేరిన తేదీ)*", value=date.today(), format="DD/MM/YYYY", key="ip_admit")

    c7, c8 = st.columns(2)
    status_opt = c7.selectbox("Status", ["Admitted", "Discharged"], key="ip_status")
    discharge_str = "Admitted" if status_opt == "Admitted" else fmt_ddmmyyyy(
        c8.date_input("Discharge Date", value=date.today(), format="DD/MM/YYYY", key="ip_discharge")
    )

    st.markdown("### 💳 Payments వివరాలు (Cash & PhonePe)")
    p1, p2, p3 = st.columns(3)
    bill_amt = p1.number_input("ఈ బిల్లు మొత్తం (Bill Amount ₹)", min_value=0.0, step=100.0, value=0.0, key="ip_bill")
    cash_paid = p2.number_input("Paid — Cash (కట్టిన క్యాష్ ₹)", min_value=0.0, step=100.0, value=0.0, key="ip_cash")
    phonepe_paid = p3.number_input("Paid — PhonePe (కట్టిన PhonePe ₹)", min_value=0.0, step=100.0, value=0.0, key="ip_phonepe")

    ip_notes = st.text_input("వివరాలు / రిమార్క్స్ (Optional)", key="ip_notes")

    this_paid = to_num(cash_paid) + to_num(phonepe_paid)
    this_entry_bal = max(0.0, to_num(bill_amt) - this_paid)

    m1, m2, m3 = st.columns(3)
    m1.metric("ఈ బిల్లు మొత్తం", f"₹{to_num(bill_amt):,.2f}")
    m2.metric("ఈసారి కట్టినది (Paid)", f"₹{this_paid:,.2f}", delta=f"Cash: ₹{to_num(cash_paid):,.0f} | UPI: ₹{to_num(phonepe_paid):,.0f}")
    m3.metric("ఈ ఎంట్రీ బ్యాలెన్స్", f"₹{this_entry_bal:,.2f}")

    b1, b2 = st.columns([3, 1])
    if b1.button("💾 IP Sale ఎంట్రీ సేవ్ చేయండి", use_container_width=True, type="primary", key="save_ip"):
        eid = f"IP-{int(datetime.now().timestamp())}"
        row = {
            "entry_id": eid,
            "date": ip_date_str,
            "staff_name": ip_staff,
            "patient_name": patient_name.strip(),
            "ip_num": ip_num.strip(),
            "room_num": room_num.strip(),
            "admit_date": fmt_ddmmyyyy(admit_date),
            "discharge_date": discharge_str,
            "total_amount": to_num(bill_amt),
            "cash_paid": to_num(cash_paid),
            "phonepe_paid": to_num(phonepe_paid),
            "total_paid": this_paid,
            "balance_amount": this_entry_bal,
            "notes": ip_notes.strip(),
        }
        ok, _ = post_action({"action": "add", "sheet": "ip", "row": row})
        if ok:
            st.success(f"IP Sale ఎంట్రీ సేవ్ అయింది! (Paid: ₹{this_paid:,.2f} | Balance: ₹{this_entry_bal:,.2f})")
            reset_form_keys(
                {
                    "ip_patient": "",
                    "ip_num": "",
                    "ip_room": "",
                    "ip_bill": 0.0,
                    "ip_cash": 0.0,
                    "ip_phonepe": 0.0,
                    "ip_notes": "",
                }
            )
            refresh_data()

    if b2.button("🔄 Reset Form", use_container_width=True, key="reset_ip"):
        reset_form_keys(
            {
                "ip_patient": "",
                "ip_num": "",
                "ip_room": "",
                "ip_bill": 0.0,
                "ip_cash": 0.0,
                "ip_phonepe": 0.0,
                "ip_notes": "",
            }
        )
        st.rerun()

    st.markdown("### 📋 అన్ని IP పేషెంట్ల బిల్లులు & బ్యాలెన్స్ హిస్టరీ")
    if not ip_df.empty:
        hist_df = ip_df.copy()
        if "balance_amount" in hist_df.columns:
            hist_df["balance_amount"] = hist_df["balance_amount"].apply(lambda x: max(0.0, to_num(x)))
        cols = [
            c
            for c in [
                "entry_id",
                "date",
                "staff_name",
                "patient_name",
                "ip_num",
                "room_num",
                "admit_date",
                "discharge_date",
                "total_amount",
                "cash_paid",
                "phonepe_paid",
                "total_paid",
                "balance_amount",
                "notes",
            ]
            if c in hist_df.columns
        ]
        st.dataframe(hist_df[cols], use_container_width=True, hide_index=True)
    else:
        st.info("ఇంకా IP Sale రికార్డులు లేవు.")

    render_tab_daily_and_monthly_reports("ip", "3. IP Sale", ip_df, ip_date_str, mode="ip")
    render_delete_expander("ip", ip_df)

# =============================================================================
# TAB 4: 4. DISTRIBUTOR PAYMENTS
# =============================================================================
elif selected_tab == "4. Distributor payments":
    st.markdown("## 📦 4. Distributor Payments (డిస్ట్రిబ్యూటర్ బిల్లులు & చెల్లింపులు)")

    c1, c2, c3 = st.columns(3)
    d_date = c1.date_input("తేదీ (Date - DD/MM/YYYY)*", value=date.today(), format="DD/MM/YYYY", key="d_date")
    d_date_str = fmt_ddmmyyyy(d_date)
    d_staff = c2.selectbox("Staff Name", STAFF_LIST, key="d_staff")
    dist_name = c3.text_input("Distributor Name (డిస్ట్రిబ్యూటర్ పేరు)*", placeholder="ఉదా: Sri Sai Pharma", key="d_name")

    c4, c5, c6 = st.columns(3)
    inv_num = c4.text_input("Invoice / Bill No", placeholder="ఉదా: INV-402", key="d_inv")
    d_bill = c5.number_input("Bill / Purchase Amount (₹)", min_value=0.0, step=100.0, value=0.0, key="d_bill")
    d_notes = c6.text_input("వివరాలు / రిమార్క్స్", key="d_notes")

    p1, p2 = st.columns(2)
    d_cash = p1.number_input("Paid — Cash (₹)", min_value=0.0, step=100.0, value=0.0, key="d_cash")
    d_phonepe = p2.number_input("Paid — PhonePe / Bank (₹)", min_value=0.0, step=100.0, value=0.0, key="d_phonepe")

    d_paid_now = to_num(d_cash) + to_num(d_phonepe)
    d_bal_now = max(0.0, to_num(d_bill) - d_paid_now)

    m1, m2, m3 = st.columns(3)
    m1.metric("ఈసారి చెల్లింపు (Paid)", f"₹{d_paid_now:,.2f}")
    m2.metric("ఈ బిల్లు మొత్తం", f"₹{to_num(d_bill):,.2f}")
    m3.metric("ఈ ఎంట్రీ బ్యాలెన్స్", f"₹{d_bal_now:,.2f}")

    b1, b2 = st.columns([3, 1])
    if b1.button("💾 Distributor Payment సేవ్ చేయండి", use_container_width=True, type="primary", key="save_dist"):
        eid = f"DST-{int(datetime.now().timestamp())}"
        row = {
            "entry_id": eid,
            "date": d_date_str,
            "staff_name": d_staff,
            "distributor_name": dist_name.strip(),
            "invoice_no": inv_num.strip(),
            "bill_amount": to_num(d_bill),
            "cash_paid": to_num(d_cash),
            "phonepe_paid": to_num(d_phonepe),
            "total_paid": d_paid_now,
            "balance_amount": d_bal_now,
            "notes": d_notes.strip(),
        }
        ok, _ = post_action({"action": "add", "sheet": "dist", "row": row})
        if ok:
            st.success(f"Distributor Payment (₹{d_paid_now:,.2f}) సేవ్ అయింది!")
            reset_form_keys(
                {
                    "d_name": "",
                    "d_inv": "",
                    "d_bill": 0.0,
                    "d_cash": 0.0,
                    "d_phonepe": 0.0,
                    "d_notes": "",
                }
            )
            refresh_data()

    if b2.button("🔄 Reset Form", use_container_width=True, key="reset_dist"):
        reset_form_keys(
            {
                "d_name": "",
                "d_inv": "",
                "d_bill": 0.0,
                "d_cash": 0.0,
                "d_phonepe": 0.0,
                "d_notes": "",
            }
        )
        st.rerun()

    st.markdown("### 📋 Distributor Payments హిస్టరీ")
    if not dist_df.empty:
        ddf = dist_df.copy()
        if "balance_amount" in ddf.columns:
            ddf["balance_amount"] = ddf["balance_amount"].apply(lambda x: max(0.0, to_num(x)))
        cols = [
            c
            for c in [
                "entry_id",
                "date",
                "distributor_name",
                "invoice_no",
                "staff_name",
                "bill_amount",
                "cash_paid",
                "phonepe_paid",
                "total_paid",
                "balance_amount",
                "notes",
            ]
            if c in ddf.columns
        ]
        st.dataframe(ddf[cols], use_container_width=True, hide_index=True)
    else:
        st.info("ఇంకా Distributor ఎంట్రీలు లేవు.")

    render_tab_daily_and_monthly_reports("dist", "4. Distributor Payments", dist_df, d_date_str, mode="dist")
    render_delete_expander("dist", dist_df)

# =============================================================================
# TAB 5: 5. EXPENDITURE
# =============================================================================
elif selected_tab == "5. Expendature":
    st.markdown("## 💸 5. Expenditure (రోజువారీ ఖర్చులు — Cash)")

    c1, c2, c3 = st.columns(3)
    e_date = c1.date_input("తేదీ (Date - DD/MM/YYYY)*", value=date.today(), format="DD/MM/YYYY", key="e_date")
    e_date_str = fmt_ddmmyyyy(e_date)
    e_staff = c2.selectbox("Staff Name", STAFF_LIST, key="e_staff")
    e_cat = c3.selectbox("ఖర్చు విభాగం (Category)", EXPENSE_CATEGORIES, key="e_cat")

    c4, c5 = st.columns(2)
    e_amt = c4.number_input("ఖర్చు మొత్తం (Cash ₹)", min_value=0.0, step=10.0, value=0.0, key="e_amt")
    e_notes = c5.text_input("వివరాలు / రిమార్క్స్", placeholder="ఉదా: కరెంట్ బిల్లు / టీ ఖర్చు", key="e_notes")

    m1, m2 = st.columns(2)
    m1.metric("ఈ ఖర్చు మొత్తం", f"₹{to_num(e_amt):,.2f}")
    m2.metric("విభాగం", e_cat)

    b1, b2 = st.columns([3, 1])
    if b1.button("💾 Expenditure సేవ్ చేయండి", use_container_width=True, type="primary", key="save_exp"):
        eid = f"EXP-{int(datetime.now().timestamp())}"
        row = {
            "entry_id": eid,
            "date": e_date_str,
            "staff_name": e_staff,
            "category": e_cat,
            "amount": to_num(e_amt),
            "notes": e_notes.strip(),
        }
        ok, _ = post_action({"action": "add", "sheet": "exp", "row": row})
        if ok:
            st.success(f"Expenditure (₹{to_num(e_amt):,.2f}) సేవ్ అయింది!")
            reset_form_keys({"e_amt": 0.0, "e_notes": ""})
            refresh_data()

    if b2.button("🔄 Reset Form", use_container_width=True, key="reset_exp"):
        reset_form_keys({"e_amt": 0.0, "e_notes": ""})
        st.rerun()

    st.markdown("### 📜 ఇటీవలి Expenditure ఎంట్రీలు")
    day_exp = filter_by_date_str(exp_df, e_date_str, "date")
    if not day_exp.empty:
        cols = [c for c in ["entry_id", "date", "category", "staff_name", "amount", "notes"] if c in day_exp.columns]
        st.dataframe(day_exp[cols], use_container_width=True, hide_index=True)
    else:
        st.info(f"{e_date_str} తేదీకి Expenditure ఎంట్రీలు లేవు.")

    render_tab_daily_and_monthly_reports("exp", "5. Expenditure", exp_df, e_date_str, mode="exp")
    render_delete_expander("exp", exp_df)

# =============================================================================
# TAB 6: 6. OWNER HANDOVER (DAILY CASH TALLY, WHATSAPP REPORT & DOWNLOADS)
# =============================================================================
elif selected_tab == "6. Owner Handover":
    st.markdown("## 🤝 6. Owner Handover (రోజువారీ క్యాష్ లెక్క & హ్యాండోవర్)")

    c1, c2 = st.columns(2)
    h_date = c1.date_input("తేదీ (Date - DD/MM/YYYY)*", value=date.today(), format="DD/MM/YYYY", key="h_date")
    h_date_str = fmt_ddmmyyyy(h_date)
    h_staff = c2.selectbox("Handover By (Staff)", STAFF_LIST, key="h_staff")

    def sum_for_date(df, col_name):
        sub = filter_by_date_str(df, h_date_str, "date")
        if sub.empty or col_name not in sub.columns:
            return 0.0
        return sub[col_name].apply(to_num).sum()

    op_c = sum_for_date(op_df, "cash")
    op_u = sum_for_date(op_df, "phonepe")
    dr_c = sum_for_date(dr_df, "cash")
    dr_u = sum_for_date(dr_df, "phonepe")
    ip_c = sum_for_date(ip_df, "cash_paid")
    ip_u = sum_for_date(ip_df, "phonepe_paid")
    dist_c = sum_for_date(dist_df, "cash_paid")
    dist_u = sum_for_date(dist_df, "phonepe_paid")
    exp_c = sum_for_date(exp_df, "amount")

    total_cash_in = op_c + dr_c + ip_c
    total_upi_in = op_u + dr_u + ip_u
    expected_cash = max(0.0, total_cash_in - dist_c - exp_c)

    r1, r2, r3, r4 = st.columns(4)
    r1.metric("Total Cash In (OP+Dr+IP)", f"₹{total_cash_in:,.2f}")
    r2.metric("Total PhonePe In", f"₹{total_upi_in:,.2f}")
    r3.metric("Cash Out (Dist + Exp)", f"₹{(dist_c + exp_c):,.2f}")
    r4.metric("Expected Cash in Hand", f"₹{expected_cash:,.2f}")

    h1, h2, h3 = st.columns(3)
    actual_cash = h1.number_input("Actual Cash Counted (₹)", min_value=0.0, step=50.0, value=expected_cash, key="h_actual")
    handover_amt = h2.number_input("Owner Handover Cash (₹)", min_value=0.0, step=50.0, value=0.0, key="h_handover")
    counter_cash = max(0.0, actual_cash - handover_amt)
    h3.metric("Counter Balance Cash", f"₹{counter_cash:,.2f}")

    h_notes = st.text_input("వివరాలు / రిమార్క్స్", key="h_notes")

    b1, b2 = st.columns([3, 1])
    if b1.button("💾 Owner Handover సేవ్ చేయండి", use_container_width=True, type="primary", key="save_ho"):
        eid = f"HO-{int(datetime.now().timestamp())}"
        row = {
            "entry_id": eid,
            "date": h_date_str,
            "staff_name": h_staff,
            "cash_in": total_cash_in,
            "phonepe_in": total_upi_in,
            "cash_out": dist_c + exp_c,
            "expected_cash": expected_cash,
            "actual_cash": to_num(actual_cash),
            "handover_cash": to_num(handover_amt),
            "counter_cash": counter_cash,
            "notes": h_notes.strip(),
        }
        ok, _ = post_action({"action": "add", "sheet": "handover", "row": row})
        if ok:
            st.success("Owner Handover రికార్డు సేవ్ అయింది!")
            reset_form_keys({"h_handover": 0.0, "h_notes": ""})
            refresh_data()

    if b2.button("🔄 Reset Form", use_container_width=True, key="reset_ho"):
        reset_form_keys({"h_handover": 0.0, "h_notes": ""})
        st.rerun()

    # WhatsApp Daily Summary Text & Link
    wa_text = (
        f"*Sri Lakshmi Gayatri Medicals — Daily Report ({h_date_str})*
"
        f"Staff: {h_staff}
"
        f"• OP Sale: Cash ₹{op_c:,.0f} | PhonePe ₹{op_u:,.0f}
"
        f"• Dr Fees: Cash ₹{dr_c:,.0f} | PhonePe ₹{dr_u:,.0f}
"
        f"• IP Sale: Cash ₹{ip_c:,.0f} | PhonePe ₹{ip_u:,.0f}
"
        f"• Total Cash In: ₹{total_cash_in:,.0f} | Total PhonePe: ₹{total_upi_in:,.0f}
"
        f"• Distributor Cash: ₹{dist_c:,.0f} | Expenditure: ₹{exp_c:,.0f}
"
        f"• Expected Cash: ₹{expected_cash:,.0f} | Actual: ₹{to_num(actual_cash):,.0f}
"
        f"• Owner Handover: ₹{to_num(handover_amt):,.0f} | Counter Cash: ₹{counter_cash:,.0f}"
    )
    with st.expander("📲 WhatsApp Daily Report Text & Share"):
        st.code(wa_text, language="text")
        wa_url = f"https://wa.me/?text={urllib.parse.quote(wa_text)}"
        st.link_button("📤 Share on WhatsApp", wa_url)

    st.markdown("### 📜 Handover హిస్టరీ")
    if not ho_df.empty:
        st.dataframe(ho_df, use_container_width=True, hide_index=True)
    else:
        st.info("ఇంకా Handover రికార్డులు లేవు.")

    render_tab_daily_and_monthly_reports("handover", "6. Owner Handover", ho_df, h_date_str, mode="handover")
    render_delete_expander("handover", ho_df)

# =============================================================================
# TAB 7: 7. OVERALL DAILY & MONTHLY REPORT + AI AUDIT + FULL EXCEL EXPORT
# =============================================================================
elif selected_tab == "7. Monthly Report":
    st.markdown("## 📊 7. Overall Daily & Monthly Report + AI Audit")

    report_scope = st.radio(
        "రిపోర్ట్ పరిధి (Report Scope)",
        ["📆 Monthly Overall Report", "📅 Daily Overall Report"],
        horizontal=True,
        key="ov_scope",
    )

    today_d = date.today()

    def sum_col_safe(df, col):
        if df is None or df.empty or col not in df.columns:
            return 0.0
        return df[col].apply(to_num).sum()

    if report_scope == "📅 Daily Overall Report":
        ov_date = st.date_input("తేదీ (Date - DD/MM/YYYY)", value=today_d, format="DD/MM/YYYY", key="ov_date")
        ov_tag = fmt_ddmmyyyy(ov_date)
        file_tag = f"Overall_Daily_Report_{ov_tag.replace('/', '-')}"
        op_sub = filter_by_date_str(op_df, ov_tag, "date")
        dr_sub = filter_by_date_str(dr_df, ov_tag, "date")
        ip_sub = filter_by_date_str(ip_df, ov_tag, "date")
        dist_sub = filter_by_date_str(dist_df, ov_tag, "date")
        exp_sub = filter_by_date_str(exp_df, ov_tag, "date")
        ho_sub = filter_by_date_str(ho_df, ov_tag, "date")
    else:
        c_m1, c_m2 = st.columns(2)
        m_sel_label = c_m1.selectbox("నెల (Month)", MONTHS_LIST, index=today_d.month - 1, key="ov_month")
        y_sel = c_m2.number_input("సంవత్సరం (Year)", min_value=2020, max_value=2035, value=today_d.year, step=1, key="ov_year")
        m_num = int(m_sel_label.split(" - ")[0])
        ov_tag = f"{m_sel_label.split(' - ')[1]} {int(y_sel)}"
        file_tag = f"Overall_Monthly_Report_{ov_tag.replace(' ', '_')}"
        op_sub = filter_by_month_year(op_df, m_num, int(y_sel), "date")
        dr_sub = filter_by_month_year(dr_df, m_num, int(y_sel), "date")
        ip_sub = filter_by_month_year(ip_df, m_num, int(y_sel), "date")
        dist_sub = filter_by_month_year(dist_df, m_num, int(y_sel), "date")
        exp_sub = filter_by_month_year(exp_df, m_num, int(y_sel), "date")
        ho_sub = filter_by_month_year(ho_df, m_num, int(y_sel), "date")

    op_c = sum_col_safe(op_sub, "cash")
    op_u = sum_col_safe(op_sub, "phonepe")
    op_total = sum_col_safe(op_sub, "total") if (not op_sub.empty and "total" in op_sub.columns) else (op_c + op_u)

    dr_c = sum_col_safe(dr_sub, "cash")
    dr_u = sum_col_safe(dr_sub, "phonepe")
    dr_total = sum_col_safe(dr_sub, "total") if (not dr_sub.empty and "total" in dr_sub.columns) else (dr_c + dr_u)

    ip_c = sum_col_safe(ip_sub, "cash_paid")
    ip_u = sum_col_safe(ip_sub, "phonepe_paid")
    ip_bills = sum_col_safe(ip_sub, "total_amount")
    ip_paid_total = sum_col_safe(ip_sub, "total_paid") if (not ip_sub.empty and "total_paid" in ip_sub.columns) else (ip_c + ip_u)
    ip_bal = max(0.0, ip_bills - ip_paid_total)

    dist_c = sum_col_safe(dist_sub, "cash_paid")
    dist_u = sum_col_safe(dist_sub, "phonepe_paid")
    dist_bills = sum_col_safe(dist_sub, "bill_amount")
    dist_paid_total = (
        sum_col_safe(dist_sub, "total_paid") if (not dist_sub.empty and "total_paid" in dist_sub.columns) else (dist_c + dist_u)
    )
    dist_bal = max(0.0, dist_bills - dist_paid_total)

    exp_total = sum_col_safe(exp_sub, "amount")
    ho_total = sum_col_safe(ho_sub, "handover_cash")

    gross_collections = op_total + dr_total + ip_paid_total
    total_outflow = dist_paid_total + exp_total
    net_balance = max(0.0, gross_collections - total_outflow)

    summary_rows = [
        {"విభాగం (Department)": "1. OP Sale", "Cash (₹)": round(op_c, 2), "PhonePe (₹)": round(op_u, 2), "మొత్తం (₹)": round(op_total, 2), "Balance (₹)": 0.0},
        {"విభాగం (Department)": "2. Dr Fees", "Cash (₹)": round(dr_c, 2), "PhonePe (₹)": round(dr_u, 2), "మొత్తం (₹)": round(dr_total, 2), "Balance (₹)": 0.0},
        {"విభాగం (Department)": "3. IP Sale (Paid)", "Cash (₹)": round(ip_c, 2), "PhonePe (₹)": round(ip_u, 2), "మొత్తం (₹)": round(ip_paid_total, 2), "Balance (₹)": round(ip_bal, 2)},
        {"విభాగం (Department)": "4. Distributor Payments", "Cash (₹)": round(dist_c, 2), "PhonePe (₹)": round(dist_u, 2), "మొత్తం (₹)": round(dist_paid_total, 2), "Balance (₹)": round(dist_bal, 2)},
        {"విభాగం (Department)": "5. Expenditure", "Cash (₹)": round(exp_total, 2), "PhonePe (₹)": 0.0, "మొత్తం (₹)": round(exp_total, 2), "Balance (₹)": 0.0},
        {"విభాగం (Department)": "6. Owner Handover", "Cash (₹)": round(ho_total, 2), "PhonePe (₹)": 0.0, "మొత్తం (₹)": round(ho_total, 2), "Balance (₹)": 0.0},
    ]
    summary_df = pd.DataFrame(summary_rows)
    st.markdown(f"### 📋 {ov_tag} — సమగ్ర విభాగాల నివేదిక")
    st.dataframe(summary_df, use_container_width=True, hide_index=True)

    g1, g2, g3, g4 = st.columns(4)
    g1.metric("Grand Total Collections", f"₹{gross_collections:,.2f}")
    g2.metric("Grand Total Outflow", f"₹{total_outflow:,.2f}")
    g3.metric("IP + Dist Pending Balance", f"₹{(ip_bal + dist_bal):,.2f}")
    g4.metric("Net Balance", f"₹{net_balance:,.2f}")

    # Multi-sheet Complete Workbook Download (Summary + All 6 Sheets)
    all_sheets_xlsx = build_excel_bytes(
        {
            "1_OP_Sale": op_sub,
            "2_Dr_Fees": dr_sub,
            "3_IP_Sale": ip_sub,
            "4_Distributor": dist_sub,
            "5_Expenditure": exp_sub,
            "6_Handover": ho_sub,
        },
        summary_rows=summary_rows,
    )
    st.download_button(
        label=f"📥 Download Complete Report Workbook ({file_tag}.xlsx)",
        data=all_sheets_xlsx,
        file_name=f"{file_tag}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True,
        type="primary",
        key="dl_complete_ov_xlsx",
    )

    api_key = st.secrets.get("GEMINI_API_KEY", os.environ.get("GEMINI_API_KEY", ""))
    if st.button("🤖 Generate AI Audit Summary", use_container_width=True, key="ai_audit_btn"):
        if not api_key:
            st.warning("GEMINI_API_KEY సెట్ చేయలేదు.")
        else:
            with st.spinner("AI ఆడిట్ నివేదిక సిద్ధమవుతోంది..."):
                client = genai.Client(api_key=api_key)
                prompt = (
                    f"Sri Lakshmi Gayatri Medicals Report ({ov_tag}):
"
                    f"OP Sale: ₹{op_total:,.2f} (Cash ₹{op_c:,.2f}, UPI ₹{op_u:,.2f})
"
                    f"Dr Fees: ₹{dr_total:,.2f} (Cash ₹{dr_c:,.2f}, UPI ₹{dr_u:,.2f})
"
                    f"IP Paid: ₹{ip_paid_total:,.2f} (Pending Balance ₹{ip_bal:,.2f})
"
                    f"Gross Collections: ₹{gross_collections:,.2f}
"
                    f"Distributor Paid: ₹{dist_paid_total:,.2f} (Pending Balance ₹{dist_bal:,.2f}), Expenditure: ₹{exp_total:,.2f}
"
                    f"Net Balance: ₹{net_balance:,.2f}
"
                    f"Give a concise, helpful Telugu audit summary with key observations and cash/payment tips."
                )
                res = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
                st.markdown(res.text)
