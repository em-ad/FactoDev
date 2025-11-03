import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime

st.set_page_config(page_title="Sharif Dev Factory Monitor", page_icon="⚙️", layout="wide")

DATA_PATH = "data/factory_data.csv"

# --- Load or initialize data ---
@st.cache_data
def load_data():
    df = pd.read_csv(DATA_PATH)
    if "LastUpdated" not in df.columns:
        df["LastUpdated"] = datetime.now().strftime("%Y-%m-%d")
    return df

df = load_data()

st.title("🏭 Factory Development Dashboard")
st.markdown("Real-time performance and progress tracking for **Sharif Dev Factory Operators**")

# --- Sidebar Filters ---
st.sidebar.header("🔍 Filters")
lines = st.sidebar.multiselect("Select Production Lines", df["Line"].unique(), default=df["Line"].unique())
xp_range = st.sidebar.slider("XP Range", 0, int(df["XP"].max() + 50), (0, int(df["XP"].max() + 50)))

filtered_df = df[(df["Line"].isin(lines)) & (df["XP"].between(xp_range[0], xp_range[1]))]

# --- Leaderboard ---
st.subheader("🏆 Leaderboard")
sorted_df = filtered_df.sort_values(by="XP", ascending=False).reset_index(drop=True)

for idx, row in sorted_df.iterrows():
    progress = min(row["XP"] / 300, 1.0)  # assume 300 XP target per cycle
    st.progress(progress)
    st.markdown(
        f"**{row['Operator']}** — `{row['Line']}` — XP: **{row['XP']}**<br>"
        f"🎖️ Badges: {row['Badges']} <br><br>",
        unsafe_allow_html=True
    )

# --- Operator Detail Section ---
st.subheader("👤 Operator Details")

selected_operator = st.selectbox("Select Operator", df["Operator"].unique())
operator_data = df[df["Operator"] == selected_operator].iloc[0]

col1, col2 = st.columns(2)

with col1:
    st.markdown(f"### {operator_data['Operator']}")
    st.markdown(f"**Line:** {operator_data['Line']}")
    st.markdown(f"**XP:** {operator_data['XP']}")
    st.markdown(f"**Badges:** {operator_data['Badges']}")
    st.markdown(f"**Last Updated:** {operator_data['LastUpdated']}")

with col2:
    xp_target = 300
    progress = operator_data["XP"] / xp_target * 100
    st.metric("Progress toward next level", f"{progress:.1f}%")
    st.progress(min(operator_data["XP"] / xp_target, 1.0))

# --- XP and Badge Updates ---
st.markdown("---")
st.subheader("⚙️ Update Operator Data")

xp_to_add = st.number_input("Add XP", min_value=0, max_value=200, step=10)
badge_to_add = st.text_input("Add Badge (emoji or text)")

if st.button("💾 Apply Updates"):
    df.loc[df["Operator"] == selected_operator, "XP"] += xp_to_add
    if badge_to_add:
        old_badges = df.loc[df["Operator"] == selected_operator, "Badges"].values[0]
        df.loc[df["Operator"] == selected_operator, "Badges"] = f"{old_badges} {badge_to_add}".strip()
    df.loc[df["Operator"] == selected_operator, "LastUpdated"] = datetime.now().strftime("%Y-%m-%d %H:%M")
    df.to_csv(DATA_PATH, index=False)
    st.success(f"Updated {selected_operator}! +{xp_to_add} XP {('and badge ' + badge_to_add) if badge_to_add else ''}.")
    st.rerun()

# --- Cycle Summary ---
st.markdown("---")
st.subheader("📈 Cycle Summary")

col1, col2, col3 = st.columns(3)
col1.metric("Total Factory XP", int(df["XP"].sum()))
col2.metric("Average XP per Operator", int(df["XP"].mean()))
col3.metric("Active Lines", len(df["Line"].unique()))

fig = px.bar(df, x="Operator", y="XP", color="Line", title="XP Distribution Across Operators", text="XP")
fig.update_layout(height=400)
st.plotly_chart(fig, use_container_width=True)

st.caption("Sharif Dev Factory © 2025 — Internal Monitoring Prototype v0.2")
