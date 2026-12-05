from pathlib import Path
import base64
import warnings

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

warnings.filterwarnings("ignore")

# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="DeliverIQ | Food Delivery Analytics",
    page_icon="🛵",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ============================================================
# 2. PATHS
# ============================================================

APP_DIR = Path(__file__).resolve().parent
PROJECT_DIR = APP_DIR.parent
DATA_PATH = PROJECT_DIR / "data" / "processed" / "cleaned_food_delivery.csv"

# Optional: apni image yahan rakho -> notebooks/assets/hero.png
HERO_IMG = APP_DIR / "assets" / "hero.png"


# ============================================================
# 3. HTML HELPER (code kabhi nahi dikhega)
# ============================================================

def html(block: str):
    clean = "\n".join(
        line.strip() for line in block.strip().splitlines() if line.strip()
    )
    if clean.startswith("<style") or not hasattr(st, "html"):
        st.markdown(clean, unsafe_allow_html=True)
    else:
        st.html(clean)


# ============================================================
# 4. THEME
# ============================================================

if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = False

with st.sidebar:
    html("""
    <div class="brand">
        <div class="brand-logo">🛵</div>
        <div>
            <div class="brand-name">DELIVERIQ</div>
            <div class="brand-sub">Operations Intelligence</div>
        </div>
    </div>
    """)
    st.toggle("🌙 Dark mode", key="dark_mode")
    st.divider()

DARK = st.session_state.dark_mode

PRIMARY, TEAL, AMBER, PINK = "#6558E8", "#18B99A", "#F0A34A", "#E56B8A"
SCALE = [TEAL, PRIMARY]

if DARK:
    BG, PANEL, PANEL2 = "#0b1020", "#141c2f", "#1b2540"
    TEXT, MUTED = "#f4f7fb", "#a6b2c5"
    BORDER, GRID = "rgba(255,255,255,0.10)", "rgba(255,255,255,0.08)"
    TEMPLATE = "plotly_dark"
else:
    BG, PANEL, PANEL2 = "#f4f7fb", "#ffffff", "#f7f8fc"
    TEXT, MUTED = "#172033", "#667085"
    BORDER, GRID = "rgba(25,40,70,0.10)", "rgba(25,40,70,0.08)"
    TEMPLATE = "plotly_white"


# ============================================================
# 5. CUSTOM CSS + ANIMATIONS
# ============================================================

html(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=Manrope:wght@600;700;800&display=swap');

html, body, [data-testid="stAppViewContainer"], [data-testid="stMain"] {{
    background: {BG};
    color: {TEXT};
    font-family: 'DM Sans', sans-serif;
}}
[data-testid="stHeader"] {{ background: transparent; }}
.stDeployButton {{ display: none; }}
.block-container {{ padding-top: 1.5rem; padding-bottom: 3rem; max-width: 1500px; }}

[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] h1,
[data-testid="stMarkdownContainer"] h2,
[data-testid="stMarkdownContainer"] h3,
[data-testid="stMarkdownContainer"] h4,
[data-testid="stWidgetLabel"] p,
[data-testid="stExpander"] summary p {{ color: {TEXT}; }}
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p {{ color: {MUTED}; }}
h1, h2, h3, h4 {{ font-family: 'Manrope', sans-serif; }}

[data-testid="stSidebar"] {{ background: {PANEL}; border-right: 1px solid {BORDER}; }}
[data-testid="stExpander"] details {{ background: {PANEL2}; border: 1px solid {BORDER}; border-radius: 12px; }}
.brand {{ display:flex; align-items:center; gap:12px; margin: 4px 0 18px; }}
.brand-logo {{
    width:44px; height:44px; border-radius:14px; display:grid; place-items:center;
    font-size:22px; background: linear-gradient(135deg, {PRIMARY}, {TEAL});
    box-shadow: 0 8px 20px rgba(101,88,232,.35); animation: float 3s ease-in-out infinite;
}}
.brand-name {{ font-family:'Manrope'; font-weight:800; letter-spacing:2px; color:{TEXT}; }}
.brand-sub {{ font-size:11px; color:{MUTED}; text-transform:uppercase; letter-spacing:1px; }}

div[data-baseweb="select"] > div {{
    background: {PANEL}; border: 1px solid {BORDER}; border-radius: 12px;
}}
[data-baseweb="tag"] {{
    background: linear-gradient(90deg, {PRIMARY}, {TEAL}) !important;
    background-color: {PRIMARY} !important;
    border-radius: 999px !important;
}}
[data-baseweb="tag"] * {{ color: #fff !important; }}

.stButton > button {{
    border-radius: 12px; border: 1px solid {BORDER}; background: {PANEL2}; color: {TEXT};
    font-weight: 600; transition: all .2s ease;
}}
.stButton > button:hover {{
    border-color: {PRIMARY}; color: {PRIMARY}; transform: translateY(-1px);
}}

.hero {{
    position: relative; overflow: hidden;
    display: flex; align-items: center; justify-content: space-between; gap: 24px;
    padding: 38px 40px; border-radius: 26px; margin-bottom: 26px;
    background: linear-gradient(115deg, #27236f 0%, #5146d8 48%, #08a6a6 100%);
    background-size: 200% 200%;
    box-shadow: 0 18px 50px rgba(65,75,190,0.25);
    animation: fadeUp .7s ease both, gradientMove 10s ease infinite;
    font-family: 'DM Sans', sans-serif;
}}
.hero::before, .hero::after {{
    content:""; position:absolute; border-radius:50%; background: rgba(255,255,255,.08);
}}
.hero::before {{ width:340px; height:340px; right:-90px; top:-140px; animation: pulse 6s ease-in-out infinite; }}
.hero::after  {{ width:200px; height:200px; right:220px; bottom:-120px; animation: pulse 8s ease-in-out infinite; }}
.hero-text {{ position:relative; z-index:1; max-width: 640px; }}
.hero-kicker {{
    display:inline-block; font-size:11px; font-weight:700; letter-spacing:2px;
    text-transform:uppercase; color:#fff; padding:6px 12px; border-radius:999px;
    background: rgba(255,255,255,.15); margin-bottom:16px;
}}
.hero-title {{
    color:#fff !important; font-family:'Manrope', sans-serif; font-size: clamp(28px, 4vw, 44px);
    line-height:1.12; margin:0 0 12px 0; font-weight:800; padding:0;
}}
.hero-sub {{ color: rgba(255,255,255,.88) !important; font-size:15px; margin:0; }}
.hero-chips {{ display:flex; gap:10px; flex-wrap:wrap; margin-top:20px; }}
.hero-chip {{
    color:#fff; font-size:13px; padding:8px 14px; border-radius:12px;
    background: rgba(255,255,255,.12); border:1px solid rgba(255,255,255,.18);
}}
.hero-art {{ position:relative; z-index:1; display:flex; gap:14px; font-size:64px; }}
.hero-art span {{ display:inline-block; animation: float 3.2s ease-in-out infinite; }}
.hero-art span:nth-child(2) {{ animation-delay: .5s; }}
.hero-art span:nth-child(3) {{ animation-delay: 1s; }}
.hero-img {{ position:relative; z-index:1; max-height:200px; border-radius:20px; animation: float 4s ease-in-out infinite; }}

.section-title {{ font-family:'Manrope', sans-serif; font-size:24px; font-weight:800; color:{TEXT}; margin: 8px 0 2px; }}
.section-note {{ color:{MUTED}; font-size:13px; margin-bottom: 6px; font-family:'DM Sans', sans-serif; }}

.kpi-grid {{ display:grid; grid-template-columns: repeat(4, minmax(0,1fr)); gap:16px; font-family:'DM Sans', sans-serif; }}
.kpi {{
    background:{PANEL}; border:1px solid {BORDER}; border-radius:18px; padding:18px 20px;
    box-shadow: 0 5px 18px rgba(20,30,60,.05);
    opacity:0; animation: fadeUp .6s ease forwards;
    transition: transform .25s ease, box-shadow .25s ease;
}}
.kpi:hover {{ transform: translateY(-5px); box-shadow: 0 14px 30px rgba(101,88,232,.18); }}
.kpi-top {{ display:flex; align-items:center; gap:10px; margin-bottom:10px; }}
.kpi-icon {{ width:36px; height:36px; border-radius:11px; display:grid; place-items:center; font-size:18px; }}
.kpi-label {{ color:{MUTED}; font-size:13px; font-weight:600; }}
.kpi-value {{ font-family:'Manrope', sans-serif; color:{TEXT}; font-size:30px; font-weight:800; line-height:1.1; }}
.kpi-sub {{ color:{MUTED}; font-size:12px; margin-top:4px; }}

.insight-grid {{ display:grid; grid-template-columns: repeat(auto-fit, minmax(230px,1fr)); gap:14px; font-family:'DM Sans', sans-serif; }}
.insight {{
    background:{PANEL}; border:1px solid {BORDER}; border-left:4px solid var(--c);
    border-radius:16px; padding:16px 18px; opacity:0; animation: fadeUp .6s ease forwards;
}}
.insight-title {{ font-size:12px; color:{MUTED}; text-transform:uppercase; letter-spacing:1px; font-weight:700; }}
.insight-body {{ color:{TEXT}; font-size:15px; margin-top:6px; }}
.insight-body b {{ color: var(--c); }}

.stTabs [data-baseweb="tab-list"] {{
    gap:6px; background:{PANEL}; padding:6px; border-radius:14px; border:1px solid {BORDER};
}}
.stTabs [data-baseweb="tab"] {{ border-radius:10px; padding:8px 18px; height:auto; }}
.stTabs [aria-selected="true"] {{ background: linear-gradient(90deg, {PRIMARY}, {TEAL}); }}
.stTabs [aria-selected="true"] p {{ color:#fff !important; }}
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] {{ display:none; }}
[data-baseweb="tab-panel"] {{ animation: fadeIn .5s ease; padding-top: 10px; }}

[data-testid="stVerticalBlockBorderWrapper"] {{
    background:{PANEL}; border-radius:18px !important; border-color:{BORDER} !important;
    animation: fadeUp .6s ease both;
}}
div[data-testid="stDataFrame"] {{ border:1px solid {BORDER}; border-radius:14px; }}

@keyframes fadeUp {{ from {{ opacity:0; translate: 0 18px; }} to {{ opacity:1; translate: 0 0; }} }}
@keyframes fadeIn {{ from {{ opacity:0; }} to {{ opacity:1; }} }}
@keyframes float {{ 0%,100% {{ translate: 0 0; }} 50% {{ translate: 0 -10px; }} }}
@keyframes pulse {{ 0%,100% {{ scale: 1; }} 50% {{ scale: 1.12; }} }}
@keyframes gradientMove {{ 0% {{ background-position: 0% 50%; }} 50% {{ background-position: 100% 50%; }} 100% {{ background-position: 0% 50%; }} }}

@media (max-width: 900px) {{
    .kpi-grid {{ grid-template-columns: repeat(2, minmax(0,1fr)); }}
    .hero-art, .hero-img {{ display:none; }}
}}
</style>
""")


# ============================================================
# 6. LOAD + CLEAN DATASET
# ============================================================

NULL_WORDS = {"nan", "NaN", "none", "None", "null", "NULL", "", "NA", "N/A", "NaT"}


@st.cache_data
def load_data(file_path, modified_time):
    data = pd.read_csv(file_path, encoding_errors="ignore")
    data.columns = [str(c).strip() for c in data.columns]
    for c in data.select_dtypes(include="object").columns:
        s = data[c].astype(str).str.strip()
        s = s.str.replace(r"^conditions\s+", "", regex=True)
        data[c] = s.where(~s.isin(NULL_WORDS), pd.NA)
    return data


if not DATA_PATH.exists():
    st.error("Dataset file nahi mili. Ye path check karo:")
    st.code(str(DATA_PATH))
    st.stop()

try:
    df_original = load_data(str(DATA_PATH), DATA_PATH.stat().st_mtime)
except Exception as error:
    st.error(f"Dataset load error: {error}")
    st.stop()

if df_original.empty:
    st.error("Dataset empty hai.")
    st.stop()


# ============================================================
# 7. COLUMN DETECTION
# ============================================================

def normalise_name(value):
    return "".join(ch.lower() for ch in str(value) if ch.isalnum())


ALIASES = {
    "delivery_time": ["time_taken(min)", "time_taken_min", "time_taken", "delivery_time", "delivery_duration", "duration_min"],
    "order_date": ["order_date", "orderdate", "date"],
    "order_time": ["time_orderd", "time_ordered", "order_time"],
    "traffic": ["road_traffic_density", "traffic_density", "traffic"],
    "weather": ["weatherconditions", "weather_conditions", "weather"],
    "city": ["city", "delivery_city"],
    "vehicle": ["type_of_vehicle", "vehicle_type", "vehicle"],
    "order_type": ["type_of_order", "order_type"],
    "festival": ["festival", "is_festival"],
    "rating": ["delivery_person_ratings", "delivery_person_rating", "rating", "ratings"],
    "distance": ["distance_km", "distance", "delivery_distance"],
    "age": ["delivery_person_age", "delivery_age", "rider_age"],
    "multiple": ["multiple_deliveries", "multiple_delivery", "number_of_deliveries"],
    "vehicle_condition": ["vehicle_condition", "vehiclecondition"],
}


def find_column(frame, aliases):
    lookup = {normalise_name(c): c for c in frame.columns}
    for alias in aliases:
        key = normalise_name(alias)
        if key in lookup:
            return lookup[key]
    for alias in aliases:
        key = normalise_name(alias)
        for norm, orig in lookup.items():
            if key and (key in norm or norm in key):
                return orig
    return None


COL = {key: find_column(df_original, aliases) for key, aliases in ALIASES.items()}
DT = COL["delivery_time"]
DATE = COL["order_date"]


# ============================================================
# 8. DATA CLEANING
# ============================================================

def to_number(series):
    if pd.api.types.is_numeric_dtype(series):
        return series
    return pd.to_numeric(
        series.astype(str).str.extract(r"(-?\d+(?:\.\d+)?)")[0],
        errors="coerce",
    )


def to_date(series):
    try:
        return pd.to_datetime(series, errors="coerce", dayfirst=True, format="mixed")
    except (TypeError, ValueError):
        return pd.to_datetime(series, errors="coerce", dayfirst=True)


def to_hour(series):
    s = series.astype(str).str.strip()
    t1 = pd.to_datetime(s, format="%H:%M:%S", errors="coerce")
    t2 = pd.to_datetime(s, format="%H:%M", errors="coerce")
    return t1.fillna(t2).dt.hour


df = df_original.copy()

for key in ["delivery_time", "rating", "distance", "age", "multiple", "vehicle_condition"]:
    column = COL.get(key)
    if column:
        df[column] = to_number(df[column])

for key in ["city", "traffic", "weather", "vehicle", "order_type", "festival"]:
    column = COL.get(key)
    if column:
        df[column] = df[column].fillna("Unknown").astype(str)

if DATE:
    df[DATE] = to_date(df[DATE])
    if df[DATE].notna().sum() == 0:
        DATE = None

HOUR = None
if COL["order_time"]:
    df["Order Hour"] = to_hour(df[COL["order_time"]])
    if df["Order Hour"].notna().any():
        HOUR = "Order Hour"

if COL["rating"]:
    df.loc[~df[COL["rating"]].between(0, 5), COL["rating"]] = pd.NA
if COL["age"]:
    df.loc[~df[COL["age"]].between(15, 70), COL["age"]] = pd.NA

rows_before = len(df)
if DT:
    df = df[df[DT].notna() & (df[DT] > 0)].copy()

if df.empty or not DT:
    st.error("No valid records found. Delivery time column check karo.")
    st.write("Detected columns:", COL)
    st.stop()


# ============================================================
# 9. SIDEBAR FILTERS
# ============================================================

def reset_filters():
    for k in list(st.session_state.keys()):
        if k.startswith("filter_") or k == "date_range":
            del st.session_state[k]


with st.sidebar:
    st.markdown("### 🎛️ Data Filters")
    st.caption(f"{len(df_original):,} source rows")

    st.button("↺ Reset filters", on_click=reset_filters, use_container_width=True)

    filtered = df.copy()

    # ---------- date range ----------
    if DATE:
        dmin = df[DATE].min().date()
        dmax = df[DATE].max().date()
        date_range = st.date_input(
            "📅 Date range",
            value=(dmin, dmax),
            min_value=dmin,
            max_value=dmax,
            key="date_range",
        )
        if isinstance(date_range, (list, tuple)) and len(date_range) == 2:
            start = pd.Timestamp(date_range[0])
            end = pd.Timestamp(date_range[1]) + pd.Timedelta(days=1)
            in_range = (filtered[DATE] >= start) & (filtered[DATE] < end)
            filtered = filtered[in_range | filtered[DATE].isna()]

    # ---------- category filters ----------
    FILTERS = [
        ("city", "🏙️ City"),
        ("traffic", "🚦 Traffic Density"),
        ("weather", "🌦️ Weather"),
        ("vehicle", "🛵 Vehicle Type"),
        ("order_type", "🍱 Order Type"),
        ("festival", "🎉 Festival"),
    ]

    for key, label in FILTERS:
        column = COL.get(key)
        if not column:
            continue
        values = sorted(df[column].dropna().astype(str).unique().tolist())
        with st.expander(label):  # label fixed -> expander band nahi hoga
            selected = st.multiselect(
                label, values, default=values,
                key=f"filter_{key}", label_visibility="collapsed",
            )
            st.caption(f"{len(selected)} of {len(values)} selected")
        if selected:
            filtered = filtered[filtered[column].astype(str).isin(selected)]
        else:
            filtered = filtered.iloc[0:0]

    st.divider()

    with st.expander("📂 Data load status"):
        st.write(f"✅ Rows loaded: **{len(df_original):,}**")
        st.write(f"✅ Valid rows: **{len(df):,}** (dropped {rows_before - len(df):,})")
        if DATE:
            st.write(f"📅 Dates: **{dmin} → {dmax}**")
        for k, v in COL.items():
            st.write(("✅ " if v else "❌ ") + f"`{k}` → {v or 'not found'}")

    st.caption("All charts update automatically with filters.")

if filtered.empty:
    st.warning("No records found. Please change your filters.")
    st.stop()


# ============================================================
# 10. HELPERS
# ============================================================

def numeric_series(frame, key):
    column = COL.get(key)
    if not column:
        return pd.Series(dtype="float64")
    return pd.to_numeric(frame[column], errors="coerce").dropna()


def safe_mean(s):
    return float(s.mean()) if len(s) else None


def safe_median(s):
    return float(s.median()) if len(s) else None


def fmt(value, digits=1, suffix=""):
    if value is None or pd.isna(value):
        return "N/A"
    return f"{value:,.{digits}f}{suffix}"


def chart_layout(fig, height=340):
    fig.update_layout(
        template=TEMPLATE,
        height=height,
        margin=dict(l=12, r=12, t=30, b=12),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="DM Sans", color=TEXT, size=12),
        legend_title_text="",
        hoverlabel=dict(bgcolor=PANEL, bordercolor=PRIMARY, font_color=TEXT),
        transition=dict(duration=500, easing="cubic-in-out"),
    )
    try:
        fig.update_layout(barcornerradius=8)
    except ValueError:
        pass
    fig.update_xaxes(showgrid=False, zeroline=False)
    fig.update_yaxes(gridcolor=GRID, zeroline=False)
    return fig


def show(fig, height=340):
    st.plotly_chart(
        chart_layout(fig, height),
        use_container_width=True,
        config={"displayModeBar": False},
    )


def section(title, note=""):
    html(f'<div class="section-title">{title}</div><div class="section-note">{note}</div>')


def grouped_mean(key):
    col = COL.get(key)
    if not (col and DT):
        return None, None
    g = (
        filtered.groupby(col)[DT]
        .agg(["mean", "count"])
        .reset_index()
        .sort_values("mean", ascending=False)
    )
    g[col] = g[col].astype(str)
    return g, col


def bar_by(key, label, height=330):
    g, col = grouped_mean(key)
    if g is None or g.empty:
        st.info(f"{label} data unavailable.")
        return
    fig = px.bar(
        g, x=col, y="mean", color="mean",
        color_continuous_scale=SCALE, text_auto=".1f",
        hover_data={"count": True},
        labels={"mean": "Avg delivery (min)", col: label, "count": "Orders"},
    )
    fig.update_layout(coloraxis_showscale=False)
    fig.update_traces(textfont_color="white", textfont_size=13, textposition="inside")
    show(fig, height)


def hero_art():
    if HERO_IMG.exists():
        b64 = base64.b64encode(HERO_IMG.read_bytes()).decode()
        return f'<img class="hero-img" src="data:image/png;base64,{b64}">'
    return '<div class="hero-art"><span>🛵</span><span>🍔</span><span>📦</span></div>'


delivery = numeric_series(filtered, "delivery_time")
rating = numeric_series(filtered, "rating")
has_d = len(delivery) > 0


# ============================================================
# 11. HERO
# ============================================================

cities = filtered[COL["city"]].nunique() if COL["city"] else "N/A"

date_chip = ""
if DATE and filtered[DATE].notna().any():
    d1 = filtered[DATE].min().strftime("%d %b %Y")
    d2 = filtered[DATE].max().strftime("%d %b %Y")
    date_chip = f'<div class="hero-chip">📅 {d1} – {d2}</div>'

html(f"""
<div class="hero">
    <div class="hero-text">
        <div class="hero-kicker">✦ Food Delivery · Operations Intelligence</div>
        <h1 class="hero-title">See the story behind every delivery.</h1>
        <p class="hero-sub">Explore delivery performance, discover operational patterns,
        and understand what shapes the customer experience.</p>
        <div class="hero-chips">
            <div class="hero-chip">📦 {len(filtered):,} orders</div>
            <div class="hero-chip">⏱️ {fmt(safe_mean(delivery), 1, ' min')} avg</div>
            <div class="hero-chip">🏙️ {cities} city types</div>
            {date_chip}
        </div>
    </div>
    {hero_art()}
</div>
""")


# ============================================================
# 12. KPI CARDS
# ============================================================

section("Performance at a glance", "A live summary of the selected records.")

KPIS = [
    ("📦", "Total Orders", f"{len(filtered):,}", f"of {len(df):,} valid", PRIMARY),
    ("⏱️", "Average Delivery", fmt(safe_mean(delivery), 1, " min"), "mean time", TEAL),
    ("📊", "Median Delivery", fmt(safe_median(delivery), 1, " min"), "50th percentile", AMBER),
    ("⚡", "Fastest Delivery", fmt(float(delivery.min()), 0, " min") if has_d else "N/A", "best case", PINK),
    ("🐢", "Longest Delivery", fmt(float(delivery.max()), 0, " min") if has_d else "N/A", "worst case", PINK),
    ("↔️", "Time Range", fmt(float(delivery.max() - delivery.min()), 0, " min") if has_d else "N/A", "max − min", AMBER),
    ("⭐", "Average Rating", fmt(safe_mean(rating), 2, " / 5"), "rider rating", TEAL),
    ("🏙️", "Cities Covered", str(cities), "city categories", PRIMARY),
]

cards = "".join(
    f'<div class="kpi" style="animation-delay:{i * 0.07:.2f}s">'
    f'<div class="kpi-top"><div class="kpi-icon" style="background:{c}22;color:{c}">{icon}</div>'
    f'<div class="kpi-label">{label}</div></div>'
    f'<div class="kpi-value">{value}</div><div class="kpi-sub">{sub}</div></div>'
    for i, (icon, label, value, sub, c) in enumerate(KPIS)
)
html(f'<div class="kpi-grid">{cards}</div>')


# ============================================================
# 13. AUTO INSIGHTS
# ============================================================

def gap_insight(key, label, icon, color, delay):
    g, col = grouped_mean(key)
    if g is None:
        return None
    g = g[~g[col].str.lower().isin(["unknown", "nan"])]
    if len(g) < 2:
        return None
    hi, lo = g.iloc[0], g.iloc[-1]
    pct = (hi["mean"] - lo["mean"]) / lo["mean"] * 100 if lo["mean"] else 0
    return (
        f'<div class="insight" style="--c:{color}; animation-delay:{delay}s">'
        f'<div class="insight-title">{icon} {label}</div>'
        f'<div class="insight-body"><b>{hi[col]}</b> orders take {hi["mean"]:.1f} min vs '
        f'{lo["mean"]:.1f} min for <b>{lo[col]}</b> (<b>+{pct:.0f}%</b>)</div></div>'
    )


insights = [
    gap_insight("traffic", "Traffic", "🚦", PINK, 0.0),
    gap_insight("weather", "Weather", "🌦️", AMBER, 0.1),
    gap_insight("vehicle", "Vehicle", "🛵", TEAL, 0.2),
    gap_insight("festival", "Festival", "🎉", PRIMARY, 0.3),
]
insights = [x for x in insights if x]

if insights:
    section("Key insights", "Auto-generated from the current filters.")
    html('<div class="insight-grid">' + "".join(insights) + "</div>")

st.write("")


# ============================================================
# 14. TABS
# ============================================================

tab1, tab_trend, tab2, tab3, tab4 = st.tabs(
    ["📈 Overview", "📅 Trends", "🚦 Delivery Factors", "⭐ Rider & Customer", "🔎 Explore Data"]
)

# ---------------- OVERVIEW ----------------
with tab1:
    left, right = st.columns([1.5, 1])

    with left:
        with st.container(border=True):
            st.markdown("#### Delivery Time Distribution")
            if has_d:
                fig = px.histogram(
                    filtered, x=DT, nbins=28,
                    color_discrete_sequence=[PRIMARY],
                    labels={DT: "Delivery Time (min)"},
                )
                fig.update_traces(marker_line_width=0, opacity=0.9)
                fig.add_vline(
                    x=safe_mean(delivery), line_dash="dash", line_color=AMBER,
                    annotation_text=f"avg {safe_mean(delivery):.1f}",
                )
                show(fig, 360)
            else:
                st.info("Delivery time data unavailable.")

    with right:
        with st.container(border=True):
            st.markdown("#### Delivery Time Summary")
            if has_d:
                summary = pd.DataFrame({
                    "Measure": ["Minimum", "25th Pct", "Median", "75th Pct", "Maximum", "Average"],
                    "Minutes": [
                        delivery.min(), delivery.quantile(0.25), delivery.median(),
                        delivery.quantile(0.75), delivery.max(), delivery.mean(),
                    ],
                })
                fig = px.bar(
                    summary, x="Minutes", y="Measure", orientation="h",
                    color="Minutes", color_continuous_scale=SCALE, text_auto=".1f",
                )
                fig.update_layout(coloraxis_showscale=False)
                fig.update_traces(textfont_color="white", textposition="inside")
                show(fig, 360)
            else:
                st.info("Delivery summary unavailable.")

    with st.container(border=True):
        st.markdown("#### Delivery Time by Category")
        options = [
            (k, l) for k, l in [
                ("traffic", "Traffic Density"), ("weather", "Weather"),
                ("vehicle", "Vehicle Type"), ("order_type", "Order Type"),
                ("city", "City"), ("festival", "Festival"),
            ] if COL.get(k)
        ]
        if options:
            choice = st.radio(
                "Choose a category", options, format_func=lambda x: x[1],
                horizontal=True, label_visibility="collapsed", key="category_choice",
            )
            bar_by(choice[0], choice[1], 360)
        else:
            st.info("Category comparison unavailable.")

# ---------------- TRENDS (DATE) ----------------
with tab_trend:
    if DATE and filtered[DATE].notna().any():
        tmp = filtered.dropna(subset=[DATE]).copy()
        tmp["Day"] = tmp[DATE].dt.date

        daily = (
            tmp.groupby("Day")
            .agg(Orders=(DT, "size"), AvgTime=(DT, "mean"))
            .reset_index()
        )

        with st.container(border=True):
            st.markdown("#### Orders per Day")
            fig = px.area(
                daily, x="Day", y="Orders", markers=True,
                color_discrete_sequence=[PRIMARY],
            )
            show(fig, 330)

        with st.container(border=True):
            st.markdown("#### Average Delivery Time per Day")
            fig = px.line(
                daily, x="Day", y="AvgTime", markers=True,
                color_discrete_sequence=[TEAL],
                labels={"AvgTime": "Avg delivery (min)"},
            )
            show(fig, 330)

        a, b = st.columns(2)

        with a:
            with st.container(border=True):
                st.markdown("#### By Day of Week")
                tmp["Weekday"] = tmp[DATE].dt.day_name()
                week_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
                wk = tmp.groupby("Weekday")[DT].agg(["mean", "count"]).reindex(week_order).dropna().reset_index()
                fig = px.bar(
                    wk, x="Weekday", y="count", color="mean",
                    color_continuous_scale=SCALE,
                    hover_data={"mean": ":.1f"},
                    labels={"count": "Orders", "mean": "Avg min"},
                )
                show(fig, 320)

        with b:
            with st.container(border=True):
                st.markdown("#### By Hour of Order")
                if HOUR:
                    hr = filtered.dropna(subset=[HOUR]).groupby(HOUR)[DT].agg(["mean", "count"]).reset_index()
                    hr[HOUR] = hr[HOUR].astype(int)
                    fig = px.bar(
                        hr, x=HOUR, y="count", color="mean",
                        color_continuous_scale=[TEAL, AMBER, PINK],
                        hover_data={"mean": ":.1f"},
                        labels={"count": "Orders", "mean": "Avg min", HOUR: "Hour (0–23)"},
                    )
                    show(fig, 320)
                else:
                    st.info("Order time column nahi mila.")
    else:
        st.info("Date column nahi mila ya dates read nahi hui. Sidebar me 📂 Data load status check karo.")

# ---------------- DELIVERY FACTORS ----------------
with tab2:
    factor_rows = [
        ("traffic", "🚦 Traffic Density"), ("weather", "🌦️ Weather Conditions"),
        ("vehicle", "🛵 Vehicle Type"), ("festival", "🎉 Festival"),
    ]
    for i in range(0, len(factor_rows), 2):
        cols = st.columns(2)
        for slot, (key, label) in zip(cols, factor_rows[i:i + 2]):
            with slot:
                with st.container(border=True):
                    st.markdown(f"#### {label}")
                    bar_by(key, label, 320)

    if COL["traffic"] and COL["weather"]:
        with st.container(border=True):
            st.markdown("#### Traffic × Weather heatmap (avg minutes)")
            pivot = filtered.pivot_table(
                index=COL["weather"], columns=COL["traffic"], values=DT, aggfunc="mean"
            ).round(1)
            if not pivot.empty:
                fig = px.imshow(
                    pivot, text_auto=True, aspect="auto",
                    color_continuous_scale=[TEAL, AMBER, PINK],
                    labels=dict(color="Avg min", x="Traffic", y="Weather"),
                )
                show(fig, 380)

    if COL["distance"]:
        with st.container(border=True):
            st.markdown("#### Distance vs Delivery Time")
            scatter = filtered[[COL["distance"], DT]].dropna()
            if len(scatter) > 5000:
                scatter = scatter.sample(5000, random_state=1)
            if len(scatter):
                try:
                    import statsmodels  # noqa: F401
                    trend = "ols"
                except ImportError:
                    trend = None
                fig = px.scatter(
                    scatter, x=COL["distance"], y=DT, opacity=0.5,
                    trendline=trend, color_discrete_sequence=[PRIMARY],
                    labels={COL["distance"]: "Distance (km)", DT: "Delivery Time (min)"},
                )
                show(fig, 390)
            else:
                st.info("Valid distance records unavailable.")

# ---------------- RIDER & CUSTOMER ----------------
with tab3:
    c1, c2, c3 = st.columns(3)

    with c1:
        with st.container(border=True):
            st.markdown("#### Average Rating")
            if len(rating):
                fig = go.Figure(go.Indicator(
                    mode="gauge+number", value=safe_mean(rating),
                    number={"suffix": " / 5", "valueformat": ".2f"},
                    gauge={
                        "axis": {"range": [0, 5]},
                        "bar": {"color": PRIMARY},
                        "steps": [
                            {"range": [0, 3], "color": "rgba(229,107,138,.25)"},
                            {"range": [3, 4.2], "color": "rgba(240,163,74,.25)"},
                            {"range": [4.2, 5], "color": "rgba(24,185,154,.25)"},
                        ],
                    },
                ))
                show(fig, 300)
            else:
                st.info("Rating data unavailable.")

    with c2:
        with st.container(border=True):
            st.markdown("#### Rider Ratings")
            if len(rating):
                fig = px.histogram(
                    filtered, x=COL["rating"], nbins=20,
                    color_discrete_sequence=[AMBER],
                    labels={COL["rating"]: "Customer Rating"},
                )
                show(fig, 300)
            else:
                st.info("Rating data unavailable.")

    with c3:
        with st.container(border=True):
            st.markdown("#### Multiple Deliveries")
            if COL["multiple"]:
                multi = (
                    filtered[COL["multiple"]].dropna().astype(int).astype(str)
                    .value_counts().reset_index()
                )
                multi.columns = ["Deliveries", "Orders"]
                fig = px.pie(
                    multi, names="Deliveries", values="Orders", hole=0.6,
                    color_discrete_sequence=[PRIMARY, TEAL, AMBER, PINK],
                )
                fig.update_traces(textposition="inside", textinfo="percent+label")
                show(fig, 300)
            else:
                st.info("Multiple deliveries data unavailable.")

    if COL["age"] and COL["rating"]:
        with st.container(border=True):
            st.markdown("#### Rider Age vs Customer Rating")
            age_rating = filtered[[COL["age"], COL["rating"]]].dropna()
            if len(age_rating):
                avg_by_age = age_rating.groupby(COL["age"])[COL["rating"]].mean().reset_index()
                fig = px.area(
                    avg_by_age, x=COL["age"], y=COL["rating"],
                    color_discrete_sequence=[TEAL], markers=True,
                    labels={COL["age"]: "Rider Age", COL["rating"]: "Avg Rating"},
                )
                show(fig, 340)

# ---------------- EXPLORE DATA ----------------
with tab4:
    with st.container(border=True):
        st.markdown("#### Dataset Preview")
        st.caption(f"Showing up to 500 of {len(filtered):,} filtered rows.")
        st.dataframe(filtered.head(500), use_container_width=True, height=360)

    with st.container(border=True):
        st.markdown("#### Column Quality Snapshot")
        quality = pd.DataFrame({
            "Column": filtered.columns,
            "Data Type": [str(filtered[c].dtype) for c in filtered.columns],
            "Missing Values": [int(filtered[c].isna().sum()) for c in filtered.columns],
            "Missing %": [round(float(filtered[c].isna().mean() * 100), 2) for c in filtered.columns],
            "Unique Values": [int(filtered[c].nunique(dropna=True)) for c in filtered.columns],
        })
        st.dataframe(
            quality, use_container_width=True, hide_index=True,
            column_config={
                "Missing %": st.column_config.ProgressColumn(
                    "Missing %", min_value=0, max_value=100, format="%.1f%%"
                )
            },
        )

    st.download_button(
        label="⬇️ Download Filtered Data (CSV)",
        data=filtered.to_csv(index=False).encode("utf-8"),
        file_name="deliveriq_filtered_data.csv",
        mime="text/csv",
        use_container_width=True,
    )


# ============================================================
# 15. FOOTER
# ============================================================

st.divider()
f1, f2 = st.columns([3, 1])
with f1:
    st.caption("DELIVERIQ · FOOD DELIVERY OPERATIONS DASHBOARD")
    st.caption(f"Source: {DATA_PATH.name} | Filtered Records: {len(filtered):,}")
with f2:
    st.caption("Built with Streamlit + Plotly")