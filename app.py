import streamlit as st
import pandas as pd
import asyncio
import threading

from ingest import stream_ticks
from storage import init_db, store_tick, load_ticks
from analytics import *
from alerts import check_alert

import plotly.graph_objs as go

# ---------- Setup ----------
st.set_page_config(layout="wide")
init_db()

if "running" not in st.session_state:
    st.session_state.running = False

symbols = st.multiselect("Select Symbols", ["BTCUSDT", "ETHUSDT"], default=["BTCUSDT", "ETHUSDT"])
freq = st.selectbox("Resample Frequency", ["1S", "1Min", "5Min"])
window = st.slider("Rolling Window", 20, 200, 50)
z_thresh = st.slider("Z-Score Alert", 1.0, 3.0, 2.0)

# ---------- WebSocket Thread ----------
def start_ws():
    asyncio.run(stream_ticks(symbols, store_tick))

if st.button("▶ Start Streaming") and not st.session_state.running:
    threading.Thread(target=start_ws, daemon=True).start()
    st.session_state.running = True

# ---------- Load Data ----------
dfs = {s: load_ticks(s) for s in symbols}
if any(df.empty for df in dfs.values()):
    st.warning("Waiting for data...")
    st.stop()

resampled = {s: resample(df, freq) for s, df in dfs.items()}

# if len(y.dropna()) < window or len(x.dropna()) < window:
#     st.warning("Not enough aligned data yet...")
#     st.stop()

# ---------- Analytics ----------
y = resampled[symbols[0]]["price"]
x = resampled[symbols[1]]["price"]

spread, z = spread_zscore(y, x, window)
corr = rolling_corr(y, x, window)
adf_stat, adf_p = adf_test(spread)

# ---------- Alerts ----------
latest_z = z.iloc[-1]
alert = check_alert(latest_z, z_thresh)

# ---------- Plots ----------
col1, col2 = st.columns(2)

with col1:
    st.subheader("Prices")
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=y.index, y=y, name=symbols[0]))
    fig.add_trace(go.Scatter(x=x.index, y=x, name=symbols[1]))
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("Spread & Z-Score")
    fig2 = go.Figure()
    fig2.add_trace(go.Scatter(x=spread.index, y=spread, name="Spread"))
    fig2.add_trace(go.Scatter(x=z.index, y=z, name="Z-Score", yaxis="y2"))
    fig2.update_layout(yaxis2=dict(overlaying="y", side="right"))
    st.plotly_chart(fig2, use_container_width=True)

st.subheader("Rolling Correlation")
st.line_chart(corr)

# ---------- Stats ----------
st.metric("ADF p-value", f"{adf_p:.4f}")
st.metric("Latest Z-Score", f"{latest_z:.2f}")

if alert:
    st.error(alert)

# ---------- Export ----------
out = pd.DataFrame({"spread": spread, "z": z, "corr": corr})
st.download_button("Download CSV", out.to_csv(), "analytics.csv")
