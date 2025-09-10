import streamlit as st
import pandas as pd
import plotly.express as px

# Page setup with emoji in title
st.set_page_config(page_title="FloatChat Prototype", layout="wide", page_icon="🌊")
st.title("🌊 FloatChat - AI-Powered Conversational Interface for ARGO Ocean Data Discovery and Visualization")

@st.cache_data
def load_data():
    df = pd.read_csv("large_argo_dataset.csv")
    df["Ocean"] = df["Ocean"].str.strip()
    return df

df = load_data()

# Sidebar filters
st.sidebar.header("🔍 Filter Data (optional)")
metric_filter = st.sidebar.selectbox("Select Metric", ["", "Temperature", "Salinity"])
ocean_filter = st.sidebar.selectbox("Select Ocean", [""] + sorted(df["Ocean"].unique().tolist()))
year_options = sorted(df["Year"].unique().tolist())
year_filter = st.sidebar.selectbox("Select Year", [""] + [str(y) for y in year_options])

user_query = st.text_input("💬 Or enter your query (e.g., 'Show temperature in Indian Ocean in 2022')")

def parse_query(query):
    query = query.lower().strip()
    metric = None
    if any(word in query for word in ["temp", "temperature"]):
        metric = "Temperature"
    elif any(word in query for word in ["salinity", "sal"]):
        metric = "Salinity"
    ocean = None
    for oc in df["Ocean"].unique():
        if oc.lower() in query:
            ocean = oc
    year = None
    for yr in df["Year"].unique():
        if str(yr) in query:
            year = yr
    return metric, ocean, year

if user_query:
    metric, ocean, year = parse_query(user_query)
else:
    metric = metric_filter if metric_filter else None
    ocean = ocean_filter if ocean_filter else None
    year = int(year_filter) if year_filter else None

if not metric or not ocean or not year:
    st.info("Please specify or select Metric, Ocean, and Year either through the query or sidebar filters.")
else:
    filtered = df[(df["Ocean"].str.lower() == ocean.lower()) & (df["Year"] == year)]
    if filtered.empty:
        st.warning("⚠️ No data found for the selected combination.")
    else:
        # Aggregate and round to 2 decimals
        monthly_avg = filtered.groupby("Month", as_index=False)[metric].mean()
        monthly_avg[metric] = monthly_avg[metric].round(2)

        st.subheader(f"Bar Chart: {metric} by Month in {ocean} ({year})")
        fig = px.bar(
            monthly_avg,
            x="Month",
            y=metric,
            labels={metric: metric, "Month": "Month"},
            title=f"Average {metric} by Month in {ocean} ({year})",
            category_orders={"Month": [str(i) for i in range(1, 13)]},
            text=metric
        )

        # Set y-axis range
        if metric == "Temperature":
            fig.update_yaxes(range=[0, 40])
        elif metric == "Salinity":
            fig.update_yaxes(range=[30, 40])

        # Text label position, color white, bold font, and 2 decimals ensured by round above
        fig.update_traces(
            textposition='outside',
            textfont=dict(
                family="Arial Black",
                size=14,
                color='white'
            )
        )

        # Optional: set background color to navy blue for better contrast
        fig.update_layout(plot_bgcolor='navy', paper_bgcolor='navy', font_color='white')

        st.plotly_chart(fig, use_container_width=True)
