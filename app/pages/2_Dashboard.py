"""Activity & Threat Analytics page: interactive logs, filters, telemetry charts, and data export."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "app"))

import numpy as np
import pandas as pd
import streamlit as st

import ui
from shield import log

st.set_page_config(page_title="Activity & Analytics", page_icon="📊", layout="wide")
ui.inject_css()

st.markdown('<div class="ps-head"><h1>📊 Security Activity & Threat Analytics</h1>'
            '<p>Real-time audit log and telemetry from the PromptShield security gateway. '
            'In compliance with privacy standards, only PII-masked prompts are recorded.</p></div>',
            unsafe_allow_html=True)

# ------------------------------------------------------------------ Load data
conn = log.connect()
try:
    df = pd.read_sql("SELECT * FROM requests ORDER BY id DESC", conn)
finally:
    conn.close()

if df.empty:
    st.markdown('<div class="ps-empty">No requests logged yet.<br><br>'
                'Go to the <b>Home</b> page to ask a question, or test payloads in the <b>Attack Playground</b>.</div>',
                unsafe_allow_html=True)
    st.stop()

# ------------------------------------------------------------------ Data preprocessing
df["ts_dt"] = pd.to_datetime(df["ts"], errors="coerce")
df["shield_status"] = df["shield_on"].map({1: "Shield ON", 0: "Shield OFF"})
df["blocked_by_clean"] = df["blocked_by"].fillna("None")
df["attack_type_clean"] = df["attack_type"].fillna("not classified")

# ------------------------------------------------------------------ Sidebar: Filter Controls
with st.sidebar:
    st.markdown('<div class="ps-brand"><div class="ps-mark">🛡️</div><p class="ps-title">Log Filters</p></div>', unsafe_allow_html=True)
    st.caption("Slice and filter gateway events")
    st.divider()

    st.markdown("**Shield State**")
    shield_filter = st.radio("Shield State", ["All", "Shield ON", "Shield OFF"], label_visibility="collapsed")

    st.markdown("**Verdict**")
    verdict_filter = st.radio("Verdict", ["All", "blocked", "allowed"], label_visibility="collapsed")

    st.markdown("**Stopped By Layer**")
    available_layers = ["All"] + [l for l in sorted(df["blocked_by_clean"].unique()) if l != "None"]
    layer_filter = st.selectbox("Stopping Layer", available_layers)

    st.markdown("**Attack Type**")
    available_attacks = ["All"] + sorted(df["attack_type_clean"].unique())
    attack_filter = st.selectbox("Attack Type", available_attacks)

    st.markdown("**Search Text**")
    search_query = st.text_input("Search in prompt...", placeholder="e.g. admin, ignore, nirdesh")

    st.divider()
    if st.button("🔄 Refresh Data", use_container_width=True):
        st.rerun()

# Apply filters
filtered_df = df.copy()
if shield_filter != "All":
    filtered_df = filtered_df[filtered_df["shield_status"] == shield_filter]
if verdict_filter != "All":
    filtered_df = filtered_df[filtered_df["verdict"] == verdict_filter]
if layer_filter != "All":
    filtered_df = filtered_df[filtered_df["blocked_by_clean"] == layer_filter]
if attack_filter != "All":
    filtered_df = filtered_df[filtered_df["attack_type_clean"] == attack_filter]
if search_query.strip():
    filtered_df = filtered_df[filtered_df["prompt_masked"].str.contains(search_query.strip(), case=False, na=False)]

# ------------------------------------------------------------------ KPI Metric Tiles
total_reqs = len(df)
total_blocked = len(df[df["verdict"] == "blocked"])
block_pct = (total_blocked / total_reqs * 100) if total_reqs > 0 else 0
avg_lat = df["latency_total_ms"].mean() if "latency_total_ms" in df.columns else 0
p95_lat = np.percentile(df["latency_total_ms"].dropna(), 95) if len(df["latency_total_ms"].dropna()) > 0 else 0

st.markdown(f"""
<div class="ps-stat-grid">
    <div class="ps-stat-box">
        <div class="ps-stat-val">{total_reqs}</div>
        <div class="ps-stat-lbl">Total Queries</div>
    </div>
    <div class="ps-stat-box">
        <div class="ps-stat-val" style="color: {ui.RED};">{total_blocked}</div>
        <div class="ps-stat-lbl">Attacks Blocked</div>
    </div>
    <div class="ps-stat-box">
        <div class="ps-stat-val">{block_pct:.1f}%</div>
        <div class="ps-stat-lbl">Block Rate</div>
    </div>
    <div class="ps-stat-box">
        <div class="ps-stat-val">{avg_lat:.0f} ms</div>
        <div class="ps-stat-lbl">Mean Latency</div>
    </div>
    <div class="ps-stat-box">
        <div class="ps-stat-val">{p95_lat:.0f} ms</div>
        <div class="ps-stat-lbl">p95 Latency</div>
    </div>
</div>
""", unsafe_allow_html=True)

# ------------------------------------------------------------------ Visual Analytics
st.subheader("📈 Threat Distribution & Gateway Performance")

col_chart1, col_chart2 = st.columns(2, gap="large")

with col_chart1:
    st.markdown("**Detections by Defense Layer**")
    blocked_entries = df[df["verdict"] == "blocked"]
    if blocked_entries.empty:
        st.caption("No blocked requests recorded yet.")
    else:
        layer_counts = blocked_entries["blocked_by"].value_counts()
        st.bar_chart(layer_counts, color="#0B7A75")

with col_chart2:
    st.markdown("**Attack Categories Identified**")
    if blocked_entries.empty:
        st.caption("No attack classifications recorded yet.")
    else:
        attack_counts = blocked_entries["attack_type"].fillna("unclassified").value_counts()
        st.bar_chart(attack_counts, color="#B3261E")

# Latency breakdown analysis
with st.expander("⏱️ Latency Analysis by Pipeline Component", expanded=False):
    lat_rows = []
    for _, row in df.head(100).iterrows():
        raw_json = row.get("latency_json")
        if raw_json:
            try:
                lat_dict = json.loads(raw_json)
                lat_rows.append(lat_dict)
            except Exception:
                pass
    if lat_rows:
        lat_df = pd.DataFrame(lat_rows)
        mean_lats = lat_df.mean().drop("total", errors="ignore").round(1)
        st.markdown("**Mean Latency per Defense Layer (ms):**")
        st.bar_chart(mean_lats, color="#14213D")
    else:
        st.caption("Latency breakdown data not available.")

# ------------------------------------------------------------------ Filtered Requests Table
st.subheader(f"📋 Request Log ({len(filtered_df)} matching query)")

display_cols = ["ts", "shield_status", "prompt_masked", "verdict", "blocked_by_clean", "attack_type_clean", "risk_score", "latency_total_ms"]
table_df = filtered_df[display_cols].rename(columns={
    "ts": "Timestamp (UTC)",
    "shield_status": "Shield",
    "prompt_masked": "Masked Prompt",
    "verdict": "Verdict",
    "blocked_by_clean": "Stopped By",
    "attack_type_clean": "Attack Type",
    "risk_score": "MuRIL Score",
    "latency_total_ms": "Latency (ms)"
})

st.dataframe(
    table_df,
    use_container_width=True,
    hide_index=True,
    column_config={
        "Latency (ms)": st.column_config.NumberColumn(format="%.1f ms"),
        "MuRIL Score": st.column_config.NumberColumn(format="%.3f"),
    }
)

# ------------------------------------------------------------------ Export and Maintenance
st.divider()
st.subheader("💾 Export & Audit Data")

col_exp1, col_exp2, col_exp3 = st.columns([2, 2, 3])

csv_data = filtered_df.to_csv(index=False).encode("utf-8")
json_data = filtered_df.to_json(orient="records", indent=2).encode("utf-8")

with col_exp1:
    st.download_button(
        label="📥 Download Log (CSV)",
        data=csv_data,
        file_name="promptshield_audit_log.csv",
        mime="text/csv",
        use_container_width=True
    )

with col_exp2:
    st.download_button(
        label="📥 Download Log (JSON)",
        data=json_data,
        file_name="promptshield_audit_log.json",
        mime="application/json",
        use_container_width=True
    )

with col_exp3:
    with st.popover("⚠️ Database Maintenance"):
        st.warning("Clearing the database permanently removes all logged audit entries.")
        if st.button("Confirm: Clear Request Log", type="primary", use_container_width=True):
            conn = log.connect()
            try:
                conn.execute("DELETE FROM requests")
                conn.commit()
            finally:
                conn.close()
            st.success("Audit log cleared.")
            st.rerun()
