import streamlit as st        # library to build the web interface
import plotly.express as px   # library to draw interactive charts


from src.data_processing import loading_data, clean_data
from src.kpi import (
    prepare_data,
    kpi_total_nights,
    kpi_nights_evolution,
    ranking_regions,
    kpi_top_origin_market,
    kpi_top_region_share,
    kpi_weighted_stay_duration,
)
from src.analysis import filter_data, monthly_series, evolution_by_origin, monthly_heatmap

# settings
st.set_page_config(page_title="Tourism dashboard - French Polynesia", layout="wide")

# month names, used for the slider and the heatmap axis
MONTH_NAMES = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
               "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

# Indicator choices: label shown to the user -> column name in the data
INDICATORS = {"Overnight stays": "nuitees", "Tourists": "touristes"}


# @st.cache_data keeps the result in memory: the CSV is read only once,
# not every time the user moves a filter.
@st.cache_data
def load_data():
    """Load, clean and prepare the dataset."""
    raw = loading_data("data/11201.csv")
    return prepare_data(clean_data(raw))


df = load_data()


# sidebar avec filters

st.sidebar.header("Filters")

# Filter 1: year (drives the KPIs, the origin bar chart, the evolution chart and the table)
years = sorted(int(y) for y in df["annee"].unique())
year = st.sidebar.selectbox("1. Year", years, index=len(years) - 1)

# Filter 2: markets of origin (drives the time series, the heatmap and the table)
all_origins = sorted(df["region"].unique())
origins = st.sidebar.multiselect("2. Markets of origin", all_origins, default=all_origins)

# Filter 3: range of months, chosen by name, converted to numbers 1 to 12
start_name, end_name = st.sidebar.select_slider(
    "3. Months", options=MONTH_NAMES, value=("Jan", "Dec")
)
first_month = MONTH_NAMES.index(start_name) + 1
last_month = MONTH_NAMES.index(end_name) + 1

# Filter 4: indicator to plot (nights or tourists)
indicator_label = st.sidebar.radio("4. Indicator", list(INDICATORS.keys()))
indicator = INDICATORS[indicator_label]

# Stop the page cleanly if the user removed every origin
if not origins:
    st.warning("Please select at least one market of origin.")
    st.stop()

# Data after origin and month filters (all years kept, for the time series)
selected = filter_data(df, origins, first_month, last_month)


# Title and context

st.title("Tourism in French Polynesia: overnight stays by market of origin")
st.write(
    "Decision-maker: head of tourism promotion. "
    "Question: which markets bring the most overnight stays, and how do they change?"
)


# Executive overview: KPIs for the selected year (all origins)

st.subheader(f"Executive overview - {year}")

ranking = ranking_regions(df, year)
evolution = kpi_nights_evolution(df, year)

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Total overnight stays", f"{kpi_total_nights(df, year):,.0f}")
with col2:
    st.metric("Change vs N-1", "n/a" if evolution is None else f"{evolution:+.1f} %")
with col3:
    st.metric("Top origin market", kpi_top_origin_market(ranking))
with col4:
    st.metric("Share of top market", f"{kpi_top_region_share(ranking):.1f} %")

st.metric("Weighted average stay (days)", f"{kpi_weighted_stay_duration(df, year):.1f}")


# Chart 1: share of each origin market for the selected year

st.subheader("1. Overnight stays by market of origin")

fig1 = px.bar(
    ranking, x="nuitees", y="region", orientation="h", text="share_pct",
    labels={"nuitees": "Overnight stays", "region": "Market of origin"},
)
fig1.update_traces(texttemplate="%{text:.1f} %", textposition="outside")
fig1.update_layout(yaxis={"categoryorder": "total ascending"})
st.plotly_chart(fig1, use_container_width=True)


# Chart 2: monthly time series by origin (all years)

st.subheader(f"2. Monthly evolution - {indicator_label}")

series = monthly_series(selected, indicator)
fig2 = px.line(
    series, x="mois", y=indicator, color="region",
    labels={"mois": "Month", indicator: indicator_label, "region": "Market of origin"},
)
st.plotly_chart(fig2, use_container_width=True)


# Chart 3: evolution vs previous year, by origin (selected year)

st.subheader(f"3. Change vs {year - 1}, by market of origin")

evo = evolution_by_origin(df, year)
evo = evo[evo["region"].isin(origins)].dropna(subset=["change_pct"])

if evo.empty:
    st.info("No comparison possible: data for the previous year is missing.")
else:
    fig3 = px.bar(
        evo, x="change_pct", y="region", orientation="h",
        color="change_pct", color_continuous_scale="RdYlGn", color_continuous_midpoint=0,
        labels={"change_pct": "Change (%)", "region": "Market of origin"},
        text="change_pct",
    )
    fig3.update_traces(texttemplate="%{text:+.1f} %", textposition="outside")
    st.plotly_chart(fig3, use_container_width=True)
    st.caption("Same months for both years: January up to the last month available for the selected year.")


# Chart 4: heatmap years x months (seasonality)

st.subheader(f"4. Seasonality - {indicator_label} by year and month")

heat = monthly_heatmap(selected, indicator)
fig4 = px.imshow(
    heat.values,
    x=[MONTH_NAMES[m - 1] for m in heat.columns],  # month numbers -> names
    y=heat.index.astype(str),                       # years as text labels
    color_continuous_scale="Blues",
    aspect="auto",
    labels={"x": "Month", "y": "Year", "color": indicator_label},
)
st.plotly_chart(fig4, use_container_width=True)


# Interactive table and CSV export (selected year)

st.subheader(f"5. Detailed data - {year}")

table = selected[selected["annee"] == year][
    ["mois", "region", "touristes", "nuitees", "duree_sejour"]
].copy()
table["mois"] = table["mois"].dt.strftime("%Y-%m")  # show dates as 2026-07
table = table.rename(columns={
    "mois": "Month", "region": "Market of origin", "touristes": "Tourists",
    "nuitees": "Overnight stays", "duree_sejour": "Average stay (days)",
})

# st.dataframe gives a table the user can sort and scroll
st.dataframe(table, use_container_width=True, hide_index=True)

# sep=";" and utf-8-sig make the file open correctly with accents in French Excel
st.download_button(
    label="Download CSV",
    data=table.to_csv(index=False, sep=";").encode("utf-8-sig"),
    file_name=f"tourism_{year}.csv",
    mime="text/csv",
)

#Chart 6: Decision support / recommandation

st.header("Decision Support / Recommendations")

# Shares and values are computed here, not typed by hand, so they stay correct
# when the data changes. We use the full ranking for the selected year.
top_share = kpi_top_region_share(ranking)   # share of the top origin market (%)
top_name = kpi_top_origin_market(ranking)          # name of the top origin market

# Three key insights, each linked to a chart above
st.subheader("Three key insights")

# Insight 1: concentration on one market (chart 1)
st.markdown(
    f"**1. Strong dependence on one market.** {top_name} represents "
    f"**{top_share:.1f} %** of overnight stays in {year} (see chart 1). "
    "A single market drives most of the activity."
)

# Insight 2: the trend is not the same for every market (chart 3)
st.markdown(
    "**2. Changes vary by market.** Some origins grow while others decline "
    "when we compare the same months with the previous year (see chart 3). "
    "A total can hide these opposite movements."
)

# Insight 3: seasonality (chart 4)
st.markdown(
    "**3. Activity is seasonal.** The heatmap shows which months are busiest "
    "and whether the pattern repeats from one year to the next (see chart 4)."
)

# Two recommendations, both based on the evidence above
st.subheader("Two recommendations")

st.markdown(
    f"**1. Diversify promotion beyond {top_name}.** Because {top_name} weighs "
    f"{top_share:.1f} %, a drop in this market would strongly affect the total. "
    "Test campaigns in the smaller markets that show growth in chart 3."
)

st.markdown(
    "**2. Plan campaigns around the low season, because the economy is unbalanced due to tourism in high season.** "
    "Regions such as Middle East of Africa have few overnight stays, and target promotion for months like mays . "
    "Seasonal pattern in several years is mainly coming from Europe in july due to holidays."
)

# One limitation: what the decision-maker should NOT conclude
st.subheader("One limitation")

st.info(
    "The data counts overnight stays and tourists, not their spending or satisfaction. "
    "A growing market is not necessarily a more profitable one. "
    "The 2026 data covers only part of the year, so it must not be compared "
    "with full years except on the months shown in chart 3."
)