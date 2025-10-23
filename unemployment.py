# unemployment.py
from functools import partial
from shiny import App, ui, render
from shinywidgets import output_widget, render_widget  
from shiny.ui import page_navbar
import faicons
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
from matplotlib.ticker import FormatStrFormatter
import plotly.graph_objects as go


suicide_data = pd.read_csv("data/who_suicide_latest.csv")

unemployment_data = pd.read_csv("data/unemployed.csv")
nigerian_suicide_cases = pd.read_csv("data/nigerian_suicide_cases.csv")
nigerian_suicide_cases.drop(columns=['Unnamed: 0'], inplace=True)
nigerian_suicide_cases['Date'] = nigerian_suicide_cases['DIM_TIME'].copy()
unemployment_data = (unemployment_data[unemployment_data["indicator"] == "Total Unemployed"]).sort_values('Date').reset_index(drop=True)
sui_mask = nigerian_suicide_cases[['DIM_TIME','RATE_PER_100000_N','DIM_SEX','DIM_AGE','Date','GEO_NAME_SHORT']]
unemployment_data.loc[:, 'Date'] = unemployment_data['Date'].astype(str)
sui_mask.loc[:, 'Date'] = sui_mask['Date'].astype(str)
merged_su1 = unemployment_data.merge(sui_mask, on='Date', how='inner')
# trends = merged_su1.groupby('Date').agg({
#     'Unemployment Value': 'mean',               # Mean unemployment
#     'Suicide Rate': 'mean'    # Mean suicide rate
# }).reset_index()

# merged_su1.rename(columns={
#     "Value": "Unemployment Value",
#     "RATE_PER_100000_N": "Suicide Rate",
#     "DIM_SEX": "Gender",
#     "Date": "Year",
# }, inplace=True)
df_total = unemployment_data[unemployment_data['indicator'] == 'Total Unemployed'].copy()
df_total['Year'] = df_total['Date'].str.extract(r'(\d{4})').astype(int)
 
# Overview tab

def unemployment_tab():
    return ui.nav_panel(
        "Socio-Economic Indicator (Unemployment)",
        ui.layout_columns(
            merged_su1.rename(columns={
                "Value": "Unemployment Value",
                "RATE_PER_100000_N": "Suicide Rate",
                "DIM_SEX": "Gender",
                "Date": "Year",
            }, inplace=True),
        ),

        ui.layout_columns(
            col_widths=(6,6,6),
            *[
                ui.card(
                ui.card_header("Chart"),
                ui.navset_tab(
                    ui.nav_panel("Total Unemployed",output_widget("total_unemployed")),
                    ui.nav_panel("Unemployment by Gender", output_widget("unemployment_vs_gender")),
                    # ui.nav_panel("Suicide rates by age group for the year 2010 in Nigeria", output_widget("boxplot_suicide_by_age_2010")),
                    # ui.nav_panel("unemployment_vs_suicide",  output_widget("unemployment_vs_suicide")),
                    # ui.nav_panel("Suicide Rate",  output_widget("suicide_rate")), 
                    # ui.nav_panel("Poverty Data for Year (2010)",  output_widget("poverty_data")), 
                ),      
            ),
            # ui.card("testing")
            ui.card(
                ui.card_header("Chart"),
                ui.navset_tab(
                    ui.nav_panel("Suicide by Unemployment", output_widget("unemployment_vs_suicide")),
                    ui.nav_panel("Gender",  output_widget("un_gen")),
                    # ui.nav_panel("Poverty vs. Suicide Rate (2004 vs 2010)",  output_widget("pov_vs_suicide")), 
                ),
            ),
            ],
        ),
    )

    
def unemployment_data_outputs(output):
    # @output
    # @render_widget
    # def unemployment_vs_suicide():
    #     suicide_2010 = nigerian_suicide_cases[nigerian_suicide_cases["Suicide Year"] == 2010]
    #     # sns.barplot(data=suicide_2010, x="Gender", y="Suicide Rate")
    #     # plt.title("Suicide Rate by Gender in Nigeria (2010)");
    #     fig = px.line(
    #         merged_su1,
    #         x="Suicide Year",
    #         y=["Suicide Rate", "UE_Value"],
    #         title="Suicide Rate vs Unemployment Rate Over Time",
    #         labels={"value": "Rate", "variable": "Metric"}
    #     )
    #     return fig

    @output
    @render_widget
    def total_unemployed():
        fig = px.line(
            df_total,
            x="Year",
            y="Value",
            title="Total Unemployed in Nigeria by Group",
            labels={"Year": "Year", "Value": "Number of Unemployed"},
            markers=True,  # adds dots to each year
            line_shape="linear",
        )

        fig.update_layout(
            template="plotly_white",
            width=900,
            height=500,
            title_font=dict(size=20),
            yaxis_title="Number of Unemployed",
        )

        return fig
    

    @output
    @render_widget
    def unemployment_vs_gender():
       fig = px.bar(
        merged_su1,
        x='Gender',
        y='Unemployment Value',
        color='Year',
        barmode='group',
        title='Unemployment vs Gender',
        color_continuous_scale='Blues'
        )

        # Customize layout
       fig.update_layout(
            xaxis_title='Gender',
            yaxis_title='Unemployment Value',
            template='plotly_white',
            height=500,
            width=700
        )

       return fig


    @output
    @render_widget
    def unemployment_vs_suicide():
        # Aggregate data by year
        trends = merged_su1.groupby('Year').agg({
            'Unemployment Value': 'mean',
            'Suicide Rate': 'mean'
        }).reset_index()

        # Create figure with secondary y-axis
        fig = go.Figure()

        # Unemployment line (left y-axis)
        fig.add_trace(go.Scatter(
            x=trends['Year'],
            y=trends['Unemployment Value'],
            mode='lines+markers',
            name='Unemployment Rate',
            line=dict(color='blue')
        ))

        # Suicide rate line (right y-axis)
        fig.add_trace(go.Scatter(
            x=trends['Year'],
            y=trends['Suicide Rate'],
            mode='lines+markers',
            name='Suicide Rate',
            line=dict(color='red'),
            yaxis='y2'
        ))

        # Layout settings
        fig.update_layout(
            title='Unemployment vs Suicide in Nigeria',
            xaxis=dict(title='Year'),
            yaxis=dict(title='Unemployment Rate'),
            yaxis2=dict(
                title='Suicide Rate',
                overlaying='y',
                side='right'
            ),
            legend=dict(x=0.05, y=0.95),
            template='plotly_white',
            height=600,
            width=900
        )

        return fig
    
    @output
    @render_widget
    def un_gen():
        fig = px.box(
            merged_su1,
            x="Year",
            y="Unemployment Value",
            color="Year",
            title="Unemployment Rate Distribution by Year",
            color_discrete_sequence=px.colors.sequential.Blues
        )
        fig.update_layout(
            xaxis_title="Year",
            yaxis_title="Unemployment Value",
            template="plotly_white",
            height=500,
            width=600
        )
        return fig