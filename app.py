import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import plotly.express as px

# =========================================================
# DRONE SECURITY ANALYST - MODERN DASHBOARD UI
# Keeps the existing project CSV/video paths and data columns.
# =========================================================

BASE_DIR = Path(__file__).resolve().parent
REPORT_FILE = BASE_DIR / "data" / "reports" / "combined_security_report.csv"
TELEMETRY_FILE = BASE_DIR / "data" / "telemetry" / "drone_telemetry.csv"
VIDEO_FILE = BASE_DIR / "data" / "videos" / "security_video.mp4"

st.set_page_config(
    page_title="AeroGuard | Drone Security",
    page_icon="🚁",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -------------------- Modern CSS theme --------------------
st.markdown("""
<style>
:root { --bg:#0b1220; --panel:#111c2e; --panel2:#16243a; --line:#263750;
        --text:#e8eef8; --muted:#9aabc3; --cyan:#4dd8e8; --green:#43d9a3; }
.stApp { background:linear-gradient(135deg,#08101c 0%,#0b1525 55%,#101b2d 100%); color:var(--text); }
[data-testid="stHeader"] { background:transparent; }
[data-testid="stSidebar"] { background:#0b1422; border-right:1px solid #23334a; }
[data-testid="stSidebar"] * { color:#dce7f5; }
h1,h2,h3 { color:#eef5ff !important; }
p, label, .stCaption { color:#a9bad0; }
div[data-testid="stMetric"] { background:linear-gradient(145deg,#14243a,#101b2d);
    border:1px solid #263a55; padding:18px 20px; border-radius:15px; }
div[data-testid="stMetricLabel"] { color:#9db2cc !important; }
div[data-testid="stMetricValue"] { color:#f2f7ff !important; }
div[data-testid="stMetricDelta"] { color:#4dd8e8 !important; }
.block-container { padding-top:1.7rem; padding-bottom:3rem; max-width:1500px; }
div[data-testid="stVerticalBlockBorderWrapper"] { border-color:#263750 !important; }
.stButton button { border-radius:10px; border:1px solid #3a5a79; background:#18314b;
    color:#e9f5ff; font-weight:600; }
.stButton button:hover { background:#234667; border-color:#4dd8e8; color:white; }
div[data-testid="stDataFrame"] { border:1px solid #263750; border-radius:12px; overflow:hidden; }
hr { border-color:#263750 !important; }
.hero { background:linear-gradient(120deg,#13243a,#102b3c); padding:24px 28px;
        border:1px solid #29445c; border-radius:18px; margin-bottom:18px; }
.hero-tag { color:#4dd8e8; font-size:12px; letter-spacing:2px; font-weight:700; }
.hero-title { font-size:30px; font-weight:750; color:#f2f7ff; margin:5px 0; }
.hero-sub { color:#a9bad0; font-size:14px; }
.section-note { color:#8fa4bf; font-size:13px; margin-top:-8px; }
.pill { display:inline-block; padding:5px 10px; border-radius:20px; background:#18344b;
        color:#61ddeb; font-size:12px; border:1px solid #2a5069; }
</style>
""", unsafe_allow_html=True)

# -------------------- Data loading --------------------
@st.cache_data
def load_data():
    report = pd.read_csv(REPORT_FILE).fillna("")
    telemetry = pd.read_csv(TELEMETRY_FILE).fillna("")
    for col in ["timestamp_seconds", "frame_id"]:
        if col in report.columns:
            report[col] = pd.to_numeric(report[col], errors="coerce")
    for col in ["frame_id", "timestamp_seconds", "battery_percent", "altitude_m", "speed_mps"]:
        if col in telemetry.columns:
            telemetry[col] = pd.to_numeric(telemetry[col], errors="coerce")
    return report, telemetry

if st.sidebar.button("↻ Refresh project data"):
    st.cache_data.clear()
    st.rerun()

st.sidebar.markdown("## 🚁 AeroGuard")
st.sidebar.caption("Drone Security Analyst • Prototype")
st.sidebar.markdown("---")
page = st.sidebar.radio(
    "NAVIGATION",
    ["Overview", "Video & Frames", "Security Alerts", "Drone Telemetry", "Search & Ask"],
    label_visibility="visible"
)
st.sidebar.markdown("---")
st.sidebar.caption("Data source: local project CSV + video")
st.sidebar.caption("Prototype • Human review recommended")

if not REPORT_FILE.exists():
    st.error(f"Combined report is missing: {REPORT_FILE}")
    st.info("Run `python src/agent_supervisor.py` to generate it.")
    st.stop()
if not TELEMETRY_FILE.exists():
    st.error(f"Telemetry file is missing: {TELEMETRY_FILE}")
    st.info("Run `python src/telemetry_agent.py` to generate it.")
    st.stop()

report_df, telemetry_df = load_data()

defaults = {
    "final_status": "UNKNOWN", "final_severity": "UNKNOWN",
    "vision_description": "", "detected_objects": "",
    "detected_activities": "", "vision_security_concern": "",
    "security_event_type": "", "telemetry_alert_type": ""
}
for col, default in defaults.items():
    if col not in report_df.columns:
        report_df[col] = default

if "timestamp_seconds" not in report_df.columns:
    report_df["timestamp_seconds"] = 0
report_df["timestamp_seconds"] = pd.to_numeric(report_df["timestamp_seconds"], errors="coerce")

total_frames = len(report_df)
normal_count = int((report_df["final_status"].astype(str).str.upper() == "NORMAL").sum())
high_count = int((report_df["final_severity"].astype(str).str.upper() == "HIGH").sum())
review_count = int((report_df["final_status"].astype(str).str.upper() == "ANALYSIS_UNAVAILABLE").sum())
latest_battery = pd.to_numeric(telemetry_df.get("battery_percent", pd.Series(dtype=float)), errors="coerce").dropna()
battery_value = float(latest_battery.iloc[-1]) if not latest_battery.empty else None

# -------------------- Header --------------------
st.markdown("""
<div class="hero">
  <div class="hero-tag">AERIAL SURVEILLANCE • INTELLIGENCE CONSOLE</div>
  <div class="hero-title">🚁 AeroGuard Drone Security</div>
  <div class="hero-sub">Video frame intelligence, security event review, and simulated drone telemetry in one workspace.</div>
</div>
""", unsafe_allow_html=True)

k1, k2, k3, k4 = st.columns(4)
k1.metric("Frames Indexed", total_frames, help="Total frames in the combined report")
k2.metric("Normal Frames", normal_count)
k3.metric("High Severity", high_count)
k4.metric("Latest Battery", f"{battery_value:.0f}%" if battery_value is not None else "N/A")

# -------------------- Overview --------------------
if page == "Overview":
    st.subheader("Mission Overview")
    st.markdown('<div class="section-note">A quick summary of analyzed video and system review status.</div>', unsafe_allow_html=True)
    left, right = st.columns([1.25, 1])

    with left:
        st.markdown("#### Frame classification")
        status_counts = report_df["final_status"].astype(str).value_counts().rename_axis("Status").reset_index(name="Frames")
        fig = px.pie(status_counts, names="Status", values="Frames", hole=.62,
                     color_discrete_sequence=["#4dd8e8", "#43d9a3", "#f5b942", "#ff6b7a", "#8196b4"])
        fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)",
                          plot_bgcolor="rgba(0,0,0,0)", margin=dict(t=15,b=10,l=10,r=10),
                          legend_title_text="",
                          legend=dict(font=dict(color="#e8eef8")))
        st.plotly_chart(fig, use_container_width=True)

    with right:
        st.markdown("#### Alert / review distribution")
        sev = report_df["final_severity"].astype(str).value_counts().rename_axis("Severity").reset_index(name="Count")
        fig2 = px.bar(sev, x="Severity", y="Count", color="Severity",
                      color_discrete_map={"HIGH":"#ff647c","MEDIUM":"#f5b942","LOW":"#43d9a3","UNKNOWN":"#8196b4"})
        fig2.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)",
                           plot_bgcolor="rgba(0,0,0,0)", margin=dict(t=15,b=10,l=10,r=10),
                           showlegend=False,
                           xaxis=dict(tickfont=dict(color="#e8eef8")),
                           yaxis=dict(tickfont=dict(color="#e8eef8")))
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown("#### Recent items requiring attention")
    attention = report_df[
        report_df["final_severity"].astype(str).str.upper().isin(["HIGH", "MEDIUM", "UNKNOWN"]) |
        report_df["final_status"].astype(str).str.upper().isin(["ANALYSIS_UNAVAILABLE", "SECURITY_ALERT", "DRONE_SAFETY_ALERT"])
    ]
    if attention.empty:
        st.success("No alert or review items in the current report.")
    else:
        show_cols = [c for c in ["frame_id","timestamp_seconds","final_status","final_severity","security_event_type","telemetry_alert_type"] if c in attention.columns]
        st.dataframe(attention[show_cols], use_container_width=True, hide_index=True)

    st.info("Video summary: The analyzed frames mainly show a commercial building, parking areas, and vehicles on access roads. Frames marked unavailable need human review. This summary is based on stored frame descriptions, not a newly generated AI video summary.")

# -------------------- Video & Frames --------------------
elif page == "Video & Frames":
    st.subheader("Video & Frame Explorer")
    st.markdown('<div class="section-note">Watch the source clip and inspect individual AI-analyzed frames.</div>', unsafe_allow_html=True)
    video_col, details_col = st.columns([1.2, 1])
    with video_col:
        st.markdown("#### Source surveillance video")
        if VIDEO_FILE.exists():
            st.video(str(VIDEO_FILE))
        else:
            st.warning(f"Video file not found: {VIDEO_FILE}")
    with details_col:
        ids = report_df["frame_id"].dropna().tolist() if "frame_id" in report_df else list(range(len(report_df)))
        if ids:
            chosen = st.selectbox("Choose a frame", ids)
            row = report_df[report_df["frame_id"] == chosen].iloc[0]
            st.markdown(f"**Frame {chosen}** · **{row.get('timestamp_seconds','?')} sec**")
            st.markdown(f'<span class="pill">{row.get("final_status","UNKNOWN")}</span> &nbsp; <span class="pill">Severity: {row.get("final_severity","UNKNOWN")}</span>', unsafe_allow_html=True)
            st.markdown("##### AI scene description")
            st.write(row.get("vision_description", "No description saved."))
            st.markdown("##### Objects")
            st.write(row.get("detected_objects", "Not available"))
            st.markdown("##### Activity")
            st.write(row.get("detected_activities", "Not available"))
            st.markdown("##### Security concern")
            st.write(row.get("vision_security_concern", "Not available"))
            st.markdown("##### Agent flags")
            st.write(f"Security event: {row.get('security_event_type','None')}")
            st.write(f"Telemetry alert: {row.get('telemetry_alert_type','None')}")

    st.markdown("#### Indexed frame list")
    st.dataframe(report_df[[c for c in ["frame_id","timestamp_seconds","vision_description","detected_objects","final_status","final_severity"] if c in report_df.columns]],
                 use_container_width=True, hide_index=True)

# -------------------- Security Alerts --------------------
elif page == "Security Alerts":
    st.subheader("Security & Safety Review")
    st.markdown('<div class="section-note">Alerts and unavailable analyses are shown for review. Do not treat missing analysis as proof of safety.</div>', unsafe_allow_html=True)
    severity_filter = st.multiselect("Severity", sorted(report_df["final_severity"].astype(str).unique()), default=sorted(report_df["final_severity"].astype(str).unique()))
    status_filter = st.multiselect("Status", sorted(report_df["final_status"].astype(str).unique()), default=sorted(report_df["final_status"].astype(str).unique()))
    alerts = report_df[
        report_df["final_severity"].astype(str).isin(severity_filter) &
        report_df["final_status"].astype(str).isin(status_filter)
    ]
    if alerts.empty:
        st.success("No rows match your filters.")
    else:
        st.dataframe(alerts[[c for c in ["frame_id","timestamp_seconds","final_status","final_severity","security_event_type","vision_security_concern","telemetry_alert_type","vision_description"] if c in alerts.columns]],
                     use_container_width=True, hide_index=True)
        for _, row in alerts.iterrows():
            sev = str(row.get("final_severity","UNKNOWN")).upper()
            title = f"Frame {row.get('frame_id','?')} · {row.get('timestamp_seconds','?')} sec · {sev}"
            with st.expander(title):
                st.write(f"Status: {row.get('final_status','UNKNOWN')}")
                st.write(f"Security event: {row.get('security_event_type','None')}")
                st.write(f"Vision concern: {row.get('vision_security_concern','None')}")
                st.write(f"Telemetry alert: {row.get('telemetry_alert_type','None')}")
                st.write(f"Frame description: {row.get('vision_description','No description')}")

# -------------------- Drone Telemetry --------------------
elif page == "Drone Telemetry":
    st.subheader("Drone Telemetry")
    st.markdown('<div class="section-note">Visualize the project’s simulated flight readings. These are not real drone sensor measurements.</div>', unsafe_allow_html=True)
    a, b, c = st.columns(3)
    for col, field, label, suffix in [(a,"battery_percent","Battery","%"),(b,"altitude_m","Altitude"," m"),(c,"speed_mps","Speed"," m/s")]:
        vals = pd.to_numeric(telemetry_df.get(field, pd.Series(dtype=float)), errors="coerce").dropna()
        col.metric(label, f"{vals.iloc[-1]:.1f}{suffix}" if not vals.empty else "N/A")
    x_axis = "timestamp_seconds" if "timestamp_seconds" in telemetry_df.columns else "frame_id"
    for field, title, y_label in [("battery_percent","Battery level over time","Battery (%)"),("altitude_m","Altitude over time","Altitude (m)"),("speed_mps","Drone speed over time","Speed (m/s)")]:
        if field in telemetry_df.columns:
            fig = px.line(telemetry_df, x=x_axis, y=field, markers=True, title=title)
            fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", yaxis_title=y_label, margin=dict(t=45,b=10,l=10,r=10),
                              xaxis=dict(tickfont=dict(color="#e8eef8")),
                              yaxis=dict(tickfont=dict(color="#e8eef8")))
            if field == "battery_percent":
                fig.add_hline(y=20, line_dash="dash", line_color="#ff647c", annotation_text="Low battery threshold")
            st.plotly_chart(fig, use_container_width=True)
    st.markdown("#### Telemetry records")
    st.dataframe(telemetry_df, use_container_width=True, hide_index=True)

# -------------------- Search & Ask --------------------
elif page == "Search & Ask":
    st.subheader("Search the indexed video")
    st.markdown('<div class="section-note">Search saved descriptions, objects, activities, events, or narrow the results by timestamp.</div>', unsafe_allow_html=True)
    query = st.text_input("Search keyword", placeholder="Try car, truck, parking, road, battery...")
    max_time = float(report_df["timestamp_seconds"].max()) if report_df["timestamp_seconds"].notna().any() else 0.0
    start, end = st.slider("Time range (seconds)", 0.0, max(max_time, 1.0), (0.0, max(max_time, 1.0)))
    search_cols = [c for c in ["vision_description","detected_objects","detected_activities","security_event_type","telemetry_alert_type","final_status","final_severity"] if c in report_df.columns]
    results = report_df[
        (report_df["timestamp_seconds"] >= start) &
        (report_df["timestamp_seconds"] <= end)
    ].copy()
    if query.strip():
        mask = results[search_cols].astype(str).apply(lambda col: col.str.contains(query, case=False, na=False, regex=False)).any(axis=1)
        results = results[mask]
    st.markdown(f"**{len(results)} result(s)**")
    st.dataframe(results, use_container_width=True, hide_index=True)

    st.markdown("---")
    st.subheader("Ask the stored-data analyst")
    st.caption("This is rule-based question answering over saved project data, not a general-purpose live AI chat.")
    question = st.text_input("Ask a question", placeholder="Which frame has low battery? What objects were seen?")
    if st.button("Get answer"):
        q = question.lower().strip()
        if not q:
            st.warning("Please type a question.")
        elif "battery" in q:
            battery = pd.to_numeric(telemetry_df.get("battery_percent"), errors="coerce")
            low = telemetry_df[battery <= 20]
            if low.empty:
                st.success("No telemetry reading is at or below the 20% low-battery threshold.")
            else:
                st.warning(f"I found {len(low)} low-battery reading(s).")
                for _, item in low.iterrows():
                    frame = item.get("frame_id", "unknown")
                    timestamp = item.get("timestamp_seconds", None)
                    level = pd.to_numeric(pd.Series([item.get("battery_percent")]), errors="coerce").iloc[0]
                    when = f" at {float(timestamp):.2f} seconds" if pd.notna(timestamp) else ""
                    st.write(f"• Frame {frame}{when}: battery at {float(level):.1f}%.")
        elif "altitude" in q and "altitude_m" in telemetry_df:
            values = pd.to_numeric(telemetry_df["altitude_m"], errors="coerce").dropna()
            st.info(f"The recorded altitude ranged from {values.min():.1f} m to {values.max():.1f} m." if not values.empty else "No altitude data was found.")
        elif "speed" in q and "speed_mps" in telemetry_df:
            values = pd.to_numeric(telemetry_df["speed_mps"], errors="coerce").dropna()
            st.info(f"The recorded speed ranged from {values.min():.1f} m/s to {values.max():.1f} m/s." if not values.empty else "No speed data was found.")
        elif any(w in q for w in ["alert","security","risk","unsafe"]):
            found = report_df[
                report_df["final_severity"].astype(str).str.upper().isin(["HIGH","MEDIUM","UNKNOWN"]) |
                report_df["final_status"].astype(str).str.upper().isin(["SECURITY_ALERT","DRONE_SAFETY_ALERT","ANALYSIS_UNAVAILABLE"])
            ]
            if found.empty:
                st.success("There are no alert or review items in the stored report.")
            else:
                st.write(f"I found {len(found)} alert/review item(s):")
                for _, item in found.iterrows():
                    frame = item.get("frame_id", "unknown")
                    severity = item.get("final_severity", "UNKNOWN")
                    status = item.get("final_status", "UNKNOWN")
                    concern = str(item.get("vision_security_concern", "")).strip()
                    detail = f" — {concern}" if concern and concern.lower() not in ["nan", "none"] else ""
                    st.write(f"• Frame {frame}: {severity} severity, status {status}{detail}")
        elif any(w in q for w in ["object","vehicle","car","truck","van","person"]):
            requested = next((w for w in ["car","truck","van","person","vehicle"] if w in q), None)
            if requested:
                object_mask = report_df["detected_objects"].astype(str).str.contains(requested, case=False, na=False, regex=False)
                description_mask = report_df["vision_description"].astype(str).str.contains(requested, case=False, na=False, regex=False)
                found = report_df[object_mask | description_mask]
                label = requested
            else:
                found = report_df[
                    report_df["detected_objects"].astype(str).str.strip().ne("") &
                    report_df["detected_objects"].astype(str).str.strip().ne("[]")
                ]
                label = "objects"
            if found.empty:
                st.info(f"I couldn't find any stored frames mentioning {label}.")
            else:
                st.write(f"I found {len(found)} frame(s) containing information about {label}:")
                for _, item in found.iterrows():
                    frame = item.get("frame_id", "unknown")
                    objects = str(item.get("detected_objects", "")).strip()
                    description = str(item.get("vision_description", "")).strip()
                    details = []
                    if objects and objects.lower() not in ["nan", "none", "[]"]:
                        details.append(f"Detected objects: {objects}")
                    if description and description.lower() not in ["nan", "none"]:
                        details.append(description)
                    st.write(f"• Frame {frame}: " + (" ".join(details) if details else "No additional description saved."))
        elif any(w in q for w in ["summary","video","happened","activity"]):
            st.info("The analyzed video mainly shows a commercial building, parking areas, and vehicles moving or parked on access roads. Some frames could not be analyzed; one low-battery telemetry alert was recorded.")
        else:
            st.info("Try asking about objects, summary, alerts, battery, altitude, or speed.")

st.markdown("---")
st.caption("AeroGuard Drone Security Prototype • Vision Agent + Event Detection + Telemetry + Supervisor")
st.caption("Prototype output can be incomplete or incorrect. Security decisions should be reviewed by a human.")
