import streamlit as st
import pandas as pd
import plotly.express as px
import seaborn as sns
import matplotlib.pyplot as plt

# -----------------------------------
# PAGE CONFIG
# -----------------------------------

st.set_page_config(
    page_title="Food Desert Risk Dashboard",
    layout="wide"
)

# -----------------------------------
# LOAD DATA
# -----------------------------------

import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

csv_path = os.path.join(
    BASE_DIR,
    "data",
    "final_food_health_dataset.csv"
)

df = pd.read_csv(csv_path)

# -----------------------------------
# TITLE
# -----------------------------------

st.title("🥗 Food Desert & Public Health Risk Dashboard")

st.markdown("""
### Exploring Food Access, Poverty, and Health Outcomes Across U.S. Counties

This dashboard combines USDA Food Environment Atlas and CDC health datasets
to identify counties and states where:

- limited food access
- poverty
- obesity
- diabetes
- physical inactivity

overlap and create elevated public-health risk.

---
""")

# -----------------------------------
# SIDEBAR FILTER
# -----------------------------------

states = sorted(df["State"].unique())

selected_state = st.sidebar.selectbox(
    "Select State",
    states
)

filtered_df = df[df["State"] == selected_state]
county_search = st.sidebar.text_input(
    "Search County"
)
if county_search:
    filtered_df = filtered_df[
        filtered_df["County"].str.contains(
            county_search,
            case=False,
            na=False
        )
    ]
# -----------------------------------
# METRICS
# -----------------------------------

col1, col2, col3 = st.columns(3)

col1.metric(
    "Average Risk Score",
    round(filtered_df["RiskScore"].mean(), 2)
)

col2.metric(
    "Average Obesity",
    round(filtered_df["Obesity"].mean(), 2)
)

col3.metric(
    "Average Diabetes",
    round(filtered_df["Diabetes"].mean(), 2)
)
st.subheader("U.S. State Risk Map")

state_risk = df.groupby("State")["RiskScore"].mean().reset_index()

fig_map = px.choropleth(
    state_risk,
    locations="State",
    locationmode="USA-states",
    color="RiskScore",
    scope="usa",
    color_continuous_scale="Reds",
    title="Average Food & Health Risk by State"
)

st.plotly_chart(fig_map, use_container_width=True)
# -----------------------------------
# TOP COUNTIES
# -----------------------------------

st.subheader("Top High-Risk Counties")

top_counties = filtered_df.sort_values(
    "RiskScore",
    ascending=False
).head(10)

fig_bar = px.bar(
    top_counties,
    x="RiskScore",
    y="County",
    orientation="h",
    color="RiskScore",
    title="Top High-Risk Counties"
)

st.plotly_chart(fig_bar, use_container_width=True)

# -----------------------------------
# SCATTER PLOT
# -----------------------------------

st.subheader("Food Access vs Obesity")

fig_scatter = px.scatter(
    filtered_df,
    x="PCT_LACCESS_POP19",
    y="Obesity",
    hover_data=["County"],
    color="RiskScore",
    title="Food Access vs Obesity"
)

st.plotly_chart(fig_scatter, use_container_width=True)

# -----------------------------------
# CORRELATION HEATMAP
# -----------------------------------

st.subheader("Correlation Heatmap")

corr_cols = [
    "PCT_LACCESS_POP19",
    "PCT_LACCESS_LOWI19",
    "POVRATE21",
    "Obesity",
    "Diabetes",
    "PhysicalInactivity"
]

corr = filtered_df[corr_cols].corr()

fig, ax = plt.subplots(figsize=(10, 6))

sns.heatmap(
    corr,
    annot=True,
    cmap="coolwarm",
    ax=ax
)

st.pyplot(fig)
csv = filtered_df.to_csv(index=False)

st.download_button(
    label="Download Filtered Data",
    data=csv,
    file_name="food_health_data.csv",
    mime="text/csv"
)
st.subheader("Key Findings")

st.markdown("""
### Insights from the Analysis

- States with elevated poverty often showed higher diabetes and physical inactivity rates.
- Counties with lower food access tended to experience worse public-health outcomes.
- Physical inactivity showed one of the strongest relationships with obesity and diabetes.
- Several rural counties consistently ranked among the highest-risk regions.

These findings highlight how food access and socioeconomic conditions may influence community health outcomes.
""")
st.markdown("---")

st.caption(
    "Built using Python, Pandas, Plotly, Streamlit, USDA Food Atlas, and CDC PLACES datasets."
)
