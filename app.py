# app.py
# app.py
from functools import partial
from shiny import App, ui, render
from shiny.ui import page_navbar
import faicons
import pandas as pd
import plotly.express as px

# Load dataset
suicide_data = pd.read_csv("data/who_suicide_latest.csv")
poverty_data = pd.read_csv("data/ndp_poverty2004_2010.csv")
unemployment_data = pd.read_csv("data/unemployed.csv")

nigerian_suicide_cases = suicide_data[suicide_data["GEO_NAME_SHORT"] == "Nigeria"]
total_unemployed = unemployment_data[unemployment_data["indicator"] == "Total Unemployed"]

# Overview tab
overview = ui.nav_panel(
    "Overview",
    ui.layout_columns(
        col_widths=(3, 3, 3, 3),
        *[
        ui.value_box(
            title="Average Suicide Rate",
            value="5,300",
            showcase_icon="bi-bar-chart-line",
            theme="primary"
        ),
        ui.value_box(
            title="KPI Title",
            value="$1 Billion Dollars",
            subtitle="Up 30% VS PREVIOUS 30 DAYS",
            showcase=faicons.icon_svg("piggy-bank", width="50px"),
            theme="bg-gradient-indigo-purple",
        ),
        ui.value_box(
            title="Male Suicide Rate",
            value="75%",
            showcase_icon="bi-gender-male",
            theme="info"
        ),
        ui.value_box(
            title="Female Suicide Rate",
            value="2018",
            showcase_icon="bi-gender-female",
            theme="warning"
        )
        ]
    )
)
# Poverty Data Table tab
poverty = ui.nav_panel(
    "Data Table",
    ui.h4("Preview of Suicide Data"),
    ui.output_table("data_table")
)

# About tab
unemployment = ui.nav_panel(
    "About",
    ui.h4("About This Dashboard"),
    ui.p("This dashboard visualizes suicide-related statistics in Nigeria."),
    ui.p("Built with Shiny for Python and Plotly."),
)

app_ui = ui.page_navbar(
    overview,
    poverty,
    unemployment,
    title=ui.tags.div(
        ui.tags.img(src="logo.png", height="30px", style="margin-right: 10px;"),
        "Suicide in Nigeria Dashboard",
        style="display: flex; align-items: center;"
    ),
    id="page",
)

# Server logic
def server(input, output, session):

    @output
    @render.plot
    def bar_by_state():
        # Adjust column names as per your CSV
        state_counts = nigerian_suicide_cases.groupby("State")["Suicide_Count"].sum().reset_index()
        fig = px.bar(state_counts, x="State", y="Suicide_Count", title="Total Suicides by State")
        return fig

    @output
    @render.plot
    def line_over_time():
        yearly_counts = nigerian_suicide_cases.groupby("Year")["Suicide_Count"].sum().reset_index()
        fig = px.line(yearly_counts, x="Year", y="Suicide_Count", markers=True, title="Suicide Trend Over Years")
        return fig

    @output
    @render.plot
    def pie_by_gender():
        gender_counts = nigerian_suicide_cases.groupby("Gender")["Suicide_Count"].sum().reset_index()
        fig = px.pie(gender_counts, values="Suicide_Count", names="Gender", title="Suicide by Gender")
        return fig

    @output
    @render.plot
    def box_by_age():
        fig = px.box(nigerian_suicide_cases, x="Age_Group", y="Suicide_Count", title="Suicide Count by Age Group")
        return fig

    @output
    @render.table
    def data_table():
        return nigerian_suicide_cases.head(10)

# Create the app object
app = App(app_ui, server)
