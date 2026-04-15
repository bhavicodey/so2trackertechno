import streamlit as st
import ee
import geemap.foliumap as geemap
import folium
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta, date
from twilio.rest import Client
import json
import time

# ─── PAGE CONFIG ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="SO₂ Sentinel",
    page_icon="🌋",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── CUSTOM CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=Space+Mono:wght@400;700&display=swap');

/* ── Root & Global ── */
:root {
    --bg:        #0a0e17;
    --bg2:       #111827;
    --surface:   #1a2235;
    --surface2:  #1f2d44;
    --accent:    #f97316;
    --accent2:   #fb923c;
    --glow:      #f9731640;
    --danger:    #ef4444;
    --safe:      #22c55e;
    --warn:      #eab308;
    --text:      #e2e8f0;
    --muted:     #64748b;
    --border:    #1e3a5f;
}

html, body, [class*="css"] {
    font-family: 'Space Mono', monospace;
    background-color: var(--bg) !important;
    color: var(--text);
}

/* ── Hide Streamlit chrome ── */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 1rem; }

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: var(--bg2); }
::-webkit-scrollbar-thumb { background: var(--accent); border-radius: 3px; }

/* ── Title area ── */
.hero {
    text-align: center;
    padding: 2.5rem 1rem 1.5rem;
    position: relative;
}
.hero-eyebrow {
    font-family: 'Space Mono', monospace;
    font-size: 0.7rem;
    letter-spacing: 0.35em;
    color: var(--accent);
    text-transform: uppercase;
    margin-bottom: 0.6rem;
}
.hero-title {
    font-family: 'Syne', sans-serif;
    font-size: clamp(2.6rem, 6vw, 4.2rem);
    font-weight: 800;
    line-height: 1;
    background: linear-gradient(135deg, #f97316 0%, #fb923c 40%, #fde68a 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    letter-spacing: -0.02em;
    margin: 0;
}
.hero-sub {
    font-size: 0.78rem;
    color: var(--muted);
    margin-top: 0.6rem;
    letter-spacing: 0.08em;
}
.hero-line {
    width: 60px;
    height: 3px;
    background: var(--accent);
    margin: 1rem auto 0;
    border-radius: 2px;
    box-shadow: 0 0 12px var(--glow);
}

/* ── Cards ── */
.card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 1.4rem 1.6rem;
    margin-bottom: 1.2rem;
    position: relative;
    overflow: hidden;
}
.card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: linear-gradient(90deg, transparent, var(--accent), transparent);
}
.card-title {
    font-family: 'Syne', sans-serif;
    font-size: 0.72rem;
    letter-spacing: 0.25em;
    text-transform: uppercase;
    color: var(--accent);
    margin-bottom: 1rem;
    display: flex;
    align-items: center;
    gap: 0.5rem;
}

/* ── Metric boxes ── */
.metric-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 0.8rem;
    margin-bottom: 1.2rem;
}
.metric-box {
    background: var(--surface2);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 1rem;
    text-align: center;
    transition: border-color 0.3s;
}
.metric-box:hover { border-color: var(--accent); }
.metric-val {
    font-family: 'Syne', sans-serif;
    font-size: 1.8rem;
    font-weight: 800;
    line-height: 1;
    color: var(--accent);
}
.metric-unit {
    font-size: 0.6rem;
    color: var(--muted);
    letter-spacing: 0.15em;
    text-transform: uppercase;
    margin-top: 0.2rem;
}
.metric-label {
    font-size: 0.65rem;
    color: var(--muted);
    margin-top: 0.5rem;
    letter-spacing: 0.1em;
    text-transform: uppercase;
}

/* ── Alert badge ── */
.alert-safe  { color: var(--safe);   border-color: var(--safe);   background: #16a34a18; }
.alert-warn  { color: var(--warn);   border-color: var(--warn);   background: #ca8a0418; }
.alert-danger{ color: var(--danger); border-color: var(--danger); background: #dc262618; }

.alert-badge {
    border: 1.5px solid;
    border-radius: 8px;
    padding: 0.9rem 1.2rem;
    text-align: center;
    margin-bottom: 1rem;
    font-family: 'Syne', sans-serif;
    font-size: 1.1rem;
    font-weight: 700;
    letter-spacing: 0.05em;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 0.6rem;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: var(--bg2) !important;
    border-right: 1px solid var(--border);
}
[data-testid="stSidebar"] .stSlider label,
[data-testid="stSidebar"] .stNumberInput label,
[data-testid="stSidebar"] .stTextInput label,
[data-testid="stSidebar"] .stDateInput label,
[data-testid="stSidebar"] .stSelectbox label {
    color: var(--text) !important;
    font-size: 0.72rem !important;
    letter-spacing: 0.08em !important;
    text-transform: uppercase !important;
}
[data-testid="stSidebar"] .stMarkdown h3 {
    font-family: 'Syne', sans-serif;
    color: var(--accent);
    font-size: 0.9rem;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    border-bottom: 1px solid var(--border);
    padding-bottom: 0.4rem;
    margin-top: 1.4rem;
}

/* ── Buttons ── */
.stButton > button {
    background: linear-gradient(135deg, #f97316, #ea580c) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 8px !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important;
    font-size: 0.85rem !important;
    letter-spacing: 0.1em !important;
    text-transform: uppercase !important;
    padding: 0.65rem 1.4rem !important;
    width: 100% !important;
    transition: all 0.2s !important;
    box-shadow: 0 4px 20px #f9731640 !important;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 28px #f9731660 !important;
}

/* ── Inputs ── */
.stTextInput input, .stNumberInput input {
    background: var(--surface2) !important;
    border: 1px solid var(--border) !important;
    color: var(--text) !important;
    border-radius: 8px !important;
    font-family: 'Space Mono', monospace !important;
    font-size: 0.8rem !important;
}
.stTextInput input:focus, .stNumberInput input:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 2px var(--glow) !important;
}
.stDateInput input {
    background: var(--surface2) !important;
    border: 1px solid var(--border) !important;
    color: var(--text) !important;
    border-radius: 8px !important;
    font-family: 'Space Mono', monospace !important;
}

/* ── Selectbox ── */
.stSelectbox > div > div {
    background: var(--surface2) !important;
    border: 1px solid var(--border) !important;
    color: var(--text) !important;
    border-radius: 8px !important;
}

/* ── Progress / spinner ── */
.stProgress > div > div { background: var(--accent) !important; border-radius: 4px !important; }

/* ── Divider ── */
hr { border-color: var(--border) !important; margin: 1.2rem 0 !important; }

/* ── SO2 level bar ── */
.level-bar-wrap {
    background: var(--surface2);
    border-radius: 6px;
    height: 14px;
    overflow: hidden;
    margin: 0.5rem 0 0.2rem;
    position: relative;
}
.level-bar-fill {
    height: 100%;
    border-radius: 6px;
    transition: width 1.2s cubic-bezier(.16,1,.3,1);
    position: relative;
}
.level-bar-fill::after {
    content: '';
    position: absolute;
    top: 0; right: 0;
    width: 20px; height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.35));
    border-radius: 0 6px 6px 0;
}

/* ── Tick labels ── */
.tick-row {
    display: flex;
    justify-content: space-between;
    font-size: 0.58rem;
    color: var(--muted);
    letter-spacing: 0.08em;
    margin-bottom: 0.8rem;
}

/* ── Coordinates display ── */
.coords {
    font-family: 'Space Mono', monospace;
    font-size: 0.75rem;
    color: var(--muted);
    background: var(--surface2);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 0.5rem 0.8rem;
    display: inline-block;
    margin-bottom: 0.6rem;
}

/* ── Timeline table ── */
.stDataFrame { background: var(--surface2) !important; }

/* ── Pulse animation for danger ── */
@keyframes pulse-danger {
    0%, 100% { box-shadow: 0 0 0 0 #ef444440; }
    50%       { box-shadow: 0 0 0 12px #ef444400; }
}
.pulse { animation: pulse-danger 2s infinite; }

/* ── Sidebar logo area ── */
.sidebar-brand {
    padding: 1rem 0 0.5rem;
    text-align: center;
}
.sidebar-brand-name {
    font-family: 'Syne', sans-serif;
    font-size: 1.4rem;
    font-weight: 800;
    background: linear-gradient(135deg, #f97316, #fde68a);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.sidebar-brand-sub {
    font-size: 0.6rem;
    color: var(--muted);
    letter-spacing: 0.25em;
    text-transform: uppercase;
}

/* ── Info chips ── */
.chip {
    display: inline-block;
    font-size: 0.62rem;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    border-radius: 20px;
    padding: 0.2rem 0.7rem;
    border: 1px solid;
    margin: 0.15rem;
    font-weight: 700;
}
.chip-orange { color: var(--accent); border-color: var(--accent); background: var(--glow); }
.chip-blue   { color: #60a5fa; border-color: #60a5fa; background: #3b82f620; }
.chip-green  { color: var(--safe); border-color: var(--safe); background: #22c55e18; }

</style>
""", unsafe_allow_html=True)


# ─── HERO ─────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <div class="hero-eyebrow">🛰 Sentinel-5P · Google Earth Engine</div>
    <h1 class="hero-title">SO₂ Sentinel</h1>
    <p class="hero-sub">Real-time sulfur dioxide monitoring from space</p>
    <div class="hero-line"></div>
</div>
""", unsafe_allow_html=True)


# ─── SIDEBAR ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div class="sidebar-brand">
        <div class="sidebar-brand-name">SO₂ SENTINEL</div>
        <div class="sidebar-brand-sub">Atmospheric Monitor</div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("---")

    # ── GEE Auth ──
    st.markdown("### 🌍 Earth Engine")
    gee_project = st.text_input(
        "GEE Project ID",
        placeholder="your-gee-project",
        help="Your Google Earth Engine cloud project ID",
    )
    gee_key_json = st.text_area(
        "Service Account Key (JSON)",
        placeholder='{"type": "service_account", ...}',
        height=100,
        help="Paste your GEE service account key JSON",
    )

    st.markdown("### 📍 Location")
    col_a, col_b = st.columns(2)
    with col_a:
        lat = st.number_input("Latitude", value=37.7749, min_value=-90.0, max_value=90.0, step=0.01, format="%.4f")
    with col_b:
        lon = st.number_input("Longitude", value=-122.4194, min_value=-180.0, max_value=180.0, step=0.01, format="%.4f")

    radius_km = st.slider("Radius (km)", 10, 500, 50, 10)

    st.markdown("### 📅 Time Range")
    today = date.today()
    default_start = today - timedelta(days=30)
    start_date = st.date_input("Start Date", value=default_start, max_value=today)
    end_date   = st.date_input("End Date",   value=today,          max_value=today)

    st.markdown("### ⚠️ Alert Threshold")
    threshold = st.slider(
        "SO₂ Threshold (mol/m²)",
        min_value=0.0001, max_value=0.01,
        value=0.002, step=0.0001, format="%.4f",
        help="Alert fires when mean SO₂ column exceeds this value",
    )

    st.markdown("### 📱 Twilio SMS Alert")
    twilio_sid   = st.text_input("Account SID",   type="password", placeholder="ACxxxxxxxxxxxxxxxx")
    twilio_token = st.text_input("Auth Token",    type="password", placeholder="••••••••••••••••")
    twilio_from  = st.text_input("From Number",   placeholder="+1xxxxxxxxxx")
    twilio_to    = st.text_input("To Number",     placeholder="+1xxxxxxxxxx")

    st.markdown("---")
    run_btn = st.button("🔬  Run Analysis")


# ─── HELPERS ──────────────────────────────────────────────────────────────────

def init_gee(project_id: str, key_json_str: str) -> bool:
    """Authenticate and initialise Earth Engine."""
    try:
        import json as _json
        credentials = ee.ServiceAccountCredentials(
            email=_json.loads(key_json_str)["client_email"],
            key_data=key_json_str,
        )
        ee.Initialize(credentials=credentials, project=project_id)
        return True
    except Exception as e:
        st.error(f"GEE auth failed: {e}")
        return False


def fetch_so2_timeseries(lat, lon, radius_km, start, end):
    """Pull Sentinel-5P SO₂ column data over an AOI."""
    point  = ee.Geometry.Point([lon, lat])
    aoi    = point.buffer(radius_km * 1000)

    collection = (
        ee.ImageCollection("COPERNICUS/S5P/OFFL/L3_SO2")
        .filterDate(str(start), str(end))
        .filterBounds(aoi)
        .select("SO2_column_number_density")
    )

    def extract(img):
        date_str = ee.Date(img.get("system:time_start")).format("YYYY-MM-dd")
        mean_val = img.reduceRegion(
            reducer=ee.Reducer.mean(),
            geometry=aoi,
            scale=5000,
            maxPixels=1e9,
        ).get("SO2_column_number_density")
        return ee.Feature(None, {"date": date_str, "so2": mean_val})

    features = collection.map(extract).filter(
        ee.Filter.notNull(["so2"])
    )
    info = features.getInfo()

    rows = []
    for f in info.get("features", []):
        props = f.get("properties", {})
        if props.get("so2") is not None:
            rows.append({"date": props["date"], "so2": props["so2"]})

    df = pd.DataFrame(rows)
    if not df.empty:
        df["date"] = pd.to_datetime(df["date"])
        df = df.sort_values("date").reset_index(drop=True)
    return df


def fetch_so2_map_image(lat, lon, radius_km, start, end):
    """Return a folium map with an SO₂ layer."""
    point  = ee.Geometry.Point([lon, lat])
    aoi    = point.buffer(radius_km * 1000)

    collection = (
        ee.ImageCollection("COPERNICUS/S5P/OFFL/L3_SO2")
        .filterDate(str(start), str(end))
        .filterBounds(aoi)
        .select("SO2_column_number_density")
        .mean()
        .clip(aoi)
    )

    vis_params = {
        "min": 0.0,
        "max": 0.005,
        "palette": ["#0c1445", "#1a237e", "#283593", "#f57f17", "#e65100", "#bf360c"],
    }

    Map = geemap.Map(center=[lat, lon], zoom=8)
    Map.addLayer(collection, vis_params, "SO₂ Mean")
    Map.add_colorbar(vis_params, label="SO₂ column (mol/m²)")

    # AOI circle
    folium.Circle(
        location=[lat, lon],
        radius=radius_km * 1000,
        color="#f97316",
        weight=2,
        fill=False,
        dash_array="6 4",
    ).add_to(Map)

    folium.Marker(
        [lat, lon],
        popup=f"({lat:.4f}, {lon:.4f})",
        icon=folium.Icon(color="orange", icon="crosshairs", prefix="fa"),
    ).add_to(Map)

    return Map


def build_timeseries_chart(df, threshold):
    """Dark-themed Plotly time-series with threshold line."""
    fig = go.Figure()

    # Filled area
    fig.add_trace(go.Scatter(
        x=df["date"], y=df["so2"],
        fill="tozeroy",
        mode="lines",
        line=dict(color="#f97316", width=2),
        fillcolor="rgba(249,115,22,0.12)",
        name="SO₂",
        hovertemplate="<b>%{x|%b %d, %Y}</b><br>SO₂: %{y:.6f} mol/m²<extra></extra>",
    ))

    # Markers above threshold (danger dots)
    danger = df[df["so2"] > threshold]
    if not danger.empty:
        fig.add_trace(go.Scatter(
            x=danger["date"], y=danger["so2"],
            mode="markers",
            marker=dict(color="#ef4444", size=8, symbol="circle",
                        line=dict(color="#fff", width=1)),
            name="Above threshold",
            hovertemplate="⚠️ %{x|%b %d}<br>%{y:.6f} mol/m²<extra></extra>",
        ))

    # Threshold line
    fig.add_hline(
        y=threshold,
        line=dict(color="#eab308", width=1.5, dash="dot"),
        annotation_text=f"Threshold: {threshold:.4f}",
        annotation_font_color="#eab308",
        annotation_font_size=11,
    )

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Space Mono, monospace", color="#94a3b8", size=11),
        showlegend=False,
        margin=dict(l=10, r=10, t=10, b=40),
        height=280,
        xaxis=dict(
            gridcolor="#1e3a5f",
            linecolor="#1e3a5f",
            tickformat="%b %d",
        ),
        yaxis=dict(
            gridcolor="#1e3a5f",
            linecolor="#1e3a5f",
            tickformat=".5f",
            title="mol/m²",
        ),
        hovermode="x unified",
    )
    return fig


def build_distribution_chart(df, threshold):
    """Histogram of SO₂ values."""
    fig = go.Figure()
    safe_vals   = df[df["so2"] <= threshold]["so2"]
    danger_vals = df[df["so2"] >  threshold]["so2"]

    fig.add_trace(go.Histogram(
        x=safe_vals, nbinsx=25,
        marker_color="#22c55e", opacity=0.7, name="Safe",
    ))
    fig.add_trace(go.Histogram(
        x=danger_vals, nbinsx=10,
        marker_color="#ef4444", opacity=0.8, name="Above threshold",
    ))

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Space Mono, monospace", color="#94a3b8", size=11),
        barmode="overlay",
        margin=dict(l=10, r=10, t=10, b=40),
        height=200,
        xaxis=dict(gridcolor="#1e3a5f", tickformat=".5f"),
        yaxis=dict(gridcolor="#1e3a5f"),
        showlegend=True,
        legend=dict(font=dict(size=10), bgcolor="rgba(0,0,0,0)"),
    )
    return fig


def send_sms_alert(sid, token, from_num, to_num, lat, lon, mean_val, max_val, threshold):
    """Send Twilio SMS."""
    client = Client(sid, token)
    body = (
        f"🚨 SO2 SENTINEL ALERT\n"
        f"Location: {lat:.4f}, {lon:.4f}\n"
        f"Mean SO₂: {mean_val:.6f} mol/m²\n"
        f"Peak SO₂: {max_val:.6f} mol/m²\n"
        f"Threshold: {threshold:.6f} mol/m²\n"
        f"⚠️ Elevated SO₂ levels detected. Consider checking air quality advisories."
    )
    message = client.messages.create(body=body, from_=from_num, to=to_num)
    return message.sid


def level_color(val, threshold):
    if val < threshold * 0.5:  return "#22c55e", "SAFE", "safe"
    if val < threshold:         return "#eab308", "MODERATE", "warn"
    return "#ef4444", "ELEVATED — ALERT", "danger"


# ─── MAIN CONTENT ─────────────────────────────────────────────────────────────

if not run_btn:
    # ── Landing state ──────────────────────────────────────────────────────────
    col1, col2, col3 = st.columns(3)
    for col, icon, title, body in [
        (col1, "🛰", "Sentinel-5P Data", "Pulls SO₂ column density from ESA's Sentinel-5P satellite via Google Earth Engine."),
        (col2, "📊", "Time-Series Analysis", "Visualises daily SO₂ averages over your chosen region and date window."),
        (col3, "📲", "SMS Alerts", "Fires a Twilio SMS the moment SO₂ exceeds your custom threshold."),
    ]:
        with col:
            st.markdown(f"""
            <div class="card" style="text-align:center;min-height:160px">
                <div style="font-size:2.2rem;margin-bottom:0.6rem">{icon}</div>
                <div style="font-family:'Syne',sans-serif;font-weight:700;font-size:1rem;
                            color:#e2e8f0;margin-bottom:0.5rem">{title}</div>
                <div style="font-size:0.72rem;color:#64748b;line-height:1.6">{body}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("""
    <div style="text-align:center;padding:2rem 0 1rem">
        <span class="chip chip-orange">Sentinel-5P / TROPOMI</span>
        <span class="chip chip-blue">Google Earth Engine</span>
        <span class="chip chip-green">Twilio SMS</span>
    </div>
    <div style="text-align:center;font-size:0.7rem;color:#475569;letter-spacing:0.15em">
        ← Configure your parameters in the sidebar, then hit <strong style="color:#f97316">RUN ANALYSIS</strong>
    </div>
    """, unsafe_allow_html=True)

else:
    # ── Validate inputs ────────────────────────────────────────────────────────
    if not gee_project or not gee_key_json:
        st.error("⛔ Please enter your GEE Project ID and Service Account Key JSON in the sidebar.")
        st.stop()
    if start_date >= end_date:
        st.error("⛔ Start date must be before end date.")
        st.stop()

    # ── Authenticate GEE ──────────────────────────────────────────────────────
    with st.spinner("🔐 Authenticating with Google Earth Engine…"):
        ok = init_gee(gee_project, gee_key_json)
    if not ok:
        st.stop()

    # ── Fetch data ────────────────────────────────────────────────────────────
    prog = st.progress(0, text="Querying Sentinel-5P archive…")

    with st.spinner(""):
        try:
            df = fetch_so2_timeseries(lat, lon, radius_km, start_date, end_date)
            prog.progress(60, text="Processing SO₂ columns…")
        except Exception as e:
            st.error(f"GEE query failed: {e}")
            st.stop()

    if df.empty:
        st.warning("⚠️ No SO₂ data found for the selected region and date range. Try widening the time range or radius.")
        st.stop()

    prog.progress(80, text="Generating visualisations…")
    time.sleep(0.3)
    prog.progress(100, text="Done!")
    time.sleep(0.3)
    prog.empty()

    # ── Compute stats ─────────────────────────────────────────────────────────
    mean_so2  = df["so2"].mean()
    max_so2   = df["so2"].max()
    min_so2   = df["so2"].min()
    std_so2   = df["so2"].std()
    n_days    = len(df)
    n_exceed  = (df["so2"] > threshold).sum()
    pct_exceed = n_exceed / n_days * 100 if n_days else 0
    color, status, level = level_color(mean_so2, threshold)
    bar_pct   = min(mean_so2 / (threshold * 1.5) * 100, 100)

    # ── Layout ────────────────────────────────────────────────────────────────
    left_col, right_col = st.columns([2, 1], gap="large")

    with right_col:
        # ── Status badge ──────────────────────────────────────────────────────
        pulse_cls = "pulse" if level == "danger" else ""
        st.markdown(f"""
        <div class="alert-badge alert-{level} {pulse_cls}">
            {'🚨' if level=='danger' else '⚠️' if level=='warn' else '✅'}
            &nbsp;{status}
        </div>
        """, unsafe_allow_html=True)

        # ── Metrics ───────────────────────────────────────────────────────────
        st.markdown(f"""
        <div class="metric-grid">
          <div class="metric-box">
            <div class="metric-val">{mean_so2:.5f}</div>
            <div class="metric-unit">mol/m²</div>
            <div class="metric-label">Mean SO₂</div>
          </div>
          <div class="metric-box">
            <div class="metric-val" style="color:#ef4444">{max_so2:.5f}</div>
            <div class="metric-unit">mol/m²</div>
            <div class="metric-label">Peak SO₂</div>
          </div>
          <div class="metric-box">
            <div class="metric-val" style="color:#60a5fa">{n_days}</div>
            <div class="metric-unit">scenes</div>
            <div class="metric-label">Data Points</div>
          </div>
        </div>
        """, unsafe_allow_html=True)

        # ── Level bar ─────────────────────────────────────────────────────────
        bar_col = color
        st.markdown(f"""
        <div class="card">
            <div class="card-title">📊 SO₂ Level Gauge</div>
            <div class="coords">📍 {lat:.4f}°, {lon:.4f}°  ·  r={radius_km} km</div>
            <div class="level-bar-wrap">
                <div class="level-bar-fill" style="width:{bar_pct:.1f}%;
                     background:linear-gradient(90deg, {bar_col}88, {bar_col})">
                </div>
            </div>
            <div class="tick-row">
                <span>0</span><span>½ thresh</span><span>Threshold</span><span>1.5×</span>
            </div>
            <div style="display:flex;justify-content:space-between;font-size:0.68rem;color:#64748b">
                <span>Days above threshold: <strong style="color:{color}">{n_exceed} / {n_days}</strong></span>
                <span><strong style="color:{color}">{pct_exceed:.0f}%</strong></span>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # ── Distribution ──────────────────────────────────────────────────────
        st.markdown('<div class="card"><div class="card-title">📈 Value Distribution</div>', unsafe_allow_html=True)
        st.plotly_chart(build_distribution_chart(df, threshold), use_container_width=True, config={"displayModeBar": False})
        st.markdown("</div>", unsafe_allow_html=True)

        # ── SMS alert ─────────────────────────────────────────────────────────
        st.markdown('<div class="card"><div class="card-title">📱 SMS Alert</div>', unsafe_allow_html=True)
        if mean_so2 > threshold:
            if twilio_sid and twilio_token and twilio_from and twilio_to:
                if st.button("🚨  Send SO₂ Alert SMS"):
                    with st.spinner("Sending SMS…"):
                        try:
                            sid = send_sms_alert(
                                twilio_sid, twilio_token,
                                twilio_from, twilio_to,
                                lat, lon, mean_so2, max_so2, threshold,
                            )
                            st.success(f"✅ SMS sent! SID: {sid[:20]}…")
                        except Exception as e:
                            st.error(f"SMS failed: {e}")
            else:
                st.warning("Fill in Twilio credentials in the sidebar to enable SMS.")
        else:
            st.markdown("""
            <div style="font-size:0.72rem;color:#22c55e;letter-spacing:0.08em;
                        text-align:center;padding:0.5rem 0">
                ✅ Levels below threshold — no alert needed
            </div>
            """, unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with left_col:
        # ── Time series chart ─────────────────────────────────────────────────
        st.markdown('<div class="card"><div class="card-title">📉 SO₂ Time Series</div>', unsafe_allow_html=True)
        st.plotly_chart(build_timeseries_chart(df, threshold), use_container_width=True, config={"displayModeBar": False})
        st.markdown("</div>", unsafe_allow_html=True)

        # ── Map ───────────────────────────────────────────────────────────────
        st.markdown('<div class="card"><div class="card-title">🗺 SO₂ Spatial Map</div>', unsafe_allow_html=True)
        with st.spinner("Rendering map layer…"):
            try:
                m = fetch_so2_map_image(lat, lon, radius_km, start_date, end_date)
                m.to_streamlit(height=420)
            except Exception as e:
                st.warning(f"Map could not be rendered: {e}")
        st.markdown("</div>", unsafe_allow_html=True)

        # ── Data table ───────────────────────────────────────────────────────
        with st.expander("🗃  Raw Data Table"):
            df_display = df.copy()
            df_display["date"]  = df_display["date"].dt.strftime("%Y-%m-%d")
            df_display["so2"]   = df_display["so2"].map(lambda x: f"{x:.7f}")
            df_display["alert"] = df["so2"].apply(lambda x: "🚨 EXCEED" if x > threshold else "✅ OK")
            st.dataframe(
                df_display.rename(columns={"date": "Date", "so2": "SO₂ (mol/m²)", "alert": "Status"}),
                use_container_width=True,
                hide_index=True,
            )
