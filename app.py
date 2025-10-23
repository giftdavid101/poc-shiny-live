# app.py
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
from poverty import poverty_tab, poverty_data_outputs
from unemployment import unemployment_tab, unemployment_data_outputs


# Load dataset
suicide_data = pd.read_csv("data/who_suicide_latest.csv")
# poverty_data = pd.read_csv("data/ndp_poverty2004_2010.csv")
# unemployment_data = pd.read_csv("data/unemployed.csv")

nigerian_suicide_cases = suicide_data[suicide_data["GEO_NAME_SHORT"] == "Nigeria"]
# total_unemployed = unemployment_data[unemployment_data["indicator"] == "Total Unemployed"]

# nigerian_suicide_cases['Date'] = suicide_data['DIM_TIME'].copy()
# nigerian_suicide_cases = nigerian_suicide_cases.copy()
# nigerian_suicide_cases['Date'] = nigerian_suicide_cases['DIM_TIME']

# pov_data_sorted = poverty_data.sort_values('Date')
# pov_mask = pov_data_sorted[['region', 'Date', 'Value']].reset_index()
# sui_mask = nigerian_suicide_cases[['DIM_TIME','RATE_PER_100000_N','DIM_SEX','DIM_AGE','Date','GEO_NAME_SHORT']]
# merged_sp1 = pov_mask.merge(sui_mask, on='Date', how='inner')


nigerian_suicide_cases.rename(columns={
    "DIM_TIME": "Suicide Year",
    "DIM_SEX": "Gender",
    "RATE_PER_100000_N": "Suicide Rate",
    "RATE_PER_100000_NL": "Lower_Rate_NL",
    "RATE_PER_100000_NU": "Upper_Rate_NU",
    "DIM_AGE": "Age",
}, inplace=True)

# total_unemployed.rename(columns={
#     "Value": "UE_Value",
#     "Date": "UE_Date",
# }, inplace=True)

# poverty_data.rename(columns={
#     "Value": "Pov_Value"
# }, inplace=True)

male_suicide_rate = nigerian_suicide_cases[nigerian_suicide_cases["Gender"] == "MALE"]
female_suicide_rate = nigerian_suicide_cases[nigerian_suicide_cases["Gender"] == "FEMALE"]
overall_suicide_rate = nigerian_suicide_cases[nigerian_suicide_cases["Gender"] == "TOTAL"]
mask = (nigerian_suicide_cases["Suicide Year"] >= 2000) & (nigerian_suicide_cases["Suicide Year"] <= 2019)


male_data = nigerian_suicide_cases[(nigerian_suicide_cases["Gender"] == "MALE") & (nigerian_suicide_cases["Age"] == "TOTAL") & (nigerian_suicide_cases["Suicide Year"].between(2000, 2019))]
# Calculate average rate
average_male_rate = male_data["Suicide Rate"].mean()

female_data = nigerian_suicide_cases[(nigerian_suicide_cases["Gender"] == "FEMALE") & (nigerian_suicide_cases["Age"] == "TOTAL") & (nigerian_suicide_cases["Suicide Year"].between(2000, 2019))]
# Calculate average rate
average_female_rate = female_data["Suicide Rate"].mean()


suicide_rate_for_total_genders = nigerian_suicide_cases[(nigerian_suicide_cases["Gender"] == "TOTAL") & (nigerian_suicide_cases["Age"] == "TOTAL")]
average_suicide_value = suicide_rate_for_total_genders["Suicide Rate"].mean()

total__rate = male_suicide_rate.loc[mask]
total_ov_rate = round(overall_suicide_rate["Suicide Rate"].mean(), 2)

male_suicide_rate = male_suicide_rate.sort_values("Suicide Year").reset_index(drop=True)
male_suicide_rate["Suicide Year"] = male_suicide_rate["Suicide Year"].astype(int)

female_suicide_rate = female_suicide_rate.sort_values("Suicide Year").reset_index(drop=True)
female_suicide_rate["Suicide Year"] = female_suicide_rate["Suicide Year"].astype(int)
# Overview tab
overview = ui.nav_panel(
    "Overview",
    ui.layout_columns(
        col_widths=(4, 4, 4),
        *[
        ui.value_box(
            title="Male Suicide Rate",
            value=f"{average_male_rate:.1f}%",
            showcase=faicons.icon_svg("person", width="50px"),
            theme="primary"
        ),
        ui.value_box(
            title="Female Suicide Rate",
            value=f"{average_female_rate:.1f}%",
            subtitle="Up 30% VS PREVIOUS 30 DAYS",
            showcase=faicons.icon_svg("person-dress", width="50px"),
            theme="bg-gradient-indigo-purple",
        ),
        ui.value_box(
            title="Average Suicide Rate",
            value=f"{average_suicide_value:.1f}%",
            showcase=faicons.icon_svg("chart-bar"),
            theme="info"
        ),
        ]
    ),      
    ui.layout_columns(
    col_widths=(6,6),
    *[
           ui.card(
            ui.card_header("Bar Charts"),
            ui.navset_tab(
                ui.nav_panel("Yearly Average Suicide Rate",  output_widget("suicide_by_gender")),
                ui.nav_panel("By Age Group",  output_widget("bar_by_gender")), 
                # ui.nav_panel("By Age Group",  output_widget("trends")), 
            ),
            style="height: 650px;"
            
        ),
        ui.card(
            ui.card_header("My Card Title"),
            ui.navset_tab(
                ui.nav_panel("Yearly Average Suicide Rate",  output_widget("bar_by_state")),
    
                ui.nav_panel("By Age and Gender",  output_widget("age_and_gender")), 
            ),
            style="height: 650px; background:#DEDED1; marginTop: 50px"
        ),
    ],
    )
   
  
)
poverty_tab()
unemployment_tab()
poverty = ui.nav_panel(
    "Socio-Economics Indicator (Poverty)",
    ui.layout_columns(
        col_widths=(4, 4, 4),
    ),       
)

app_ui = ui.page_navbar(
    overview,
    poverty_tab(),
    unemployment_tab(),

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
    @render_widget
    def bar_by_state():
        # Adjust column names as per your CSV
       
        yearly_avg = nigerian_suicide_cases.groupby('Suicide Year')['Suicide Rate'].mean().reset_index()
        full_years = pd.DataFrame({'Suicide Year': range(2000, 2020)})
        yearly_avg = pd.merge(full_years, yearly_avg, on='Suicide Year', how='left')
        yearly_avg_full = pd.merge(full_years, yearly_avg, on='Suicide Year', how='left')
        fig = px.line(yearly_avg, x='Suicide Year', y='Suicide Rate',
              title="Average Suicide Rate for year (2000-2019)",
              markers=True, color_discrete_sequence=['#e74c3c'])
        fig.update_layout(
            xaxis_title="Year",
            yaxis_title="Suicide Rate (per 100k)",
            hovermode="x unified",
            xaxis=dict(
                # x-axis settings must be under 'xaxis'
                tickmode='linear',      # Linear ticks
                tick0=2000,            # Starting tick
                dtick=1,               # Step size = 1 year
                range=[2000, 2019]     # Optional: limit x-axis to 2000-2019
                ))

        return fig
    
    @output
    @render_widget
    def bar_by_gender():
        fig = px.bar(
            nigerian_suicide_cases[nigerian_suicide_cases.Gender != 'Total'],
            x='Age',
            y='Suicide Rate',
            color='Gender',
            barmode='group',   # This makes it grouped (side-by-side)
            color_discrete_map={'MALE': '#e74c3c', 'FEMALE': '#3498db'},
            title='Suicide Rates in Nigeria by Age and Gender',
            labels={
                'Age': 'Age Group',
                'Suicide Rate': 'Number of Suicides',
                'Gender': 'Gender'
                })

        fig.update_layout(
            xaxis_tickangle=-90,
            legend_title_text='Gender',
            xaxis_title='Age Group',
            yaxis_title='Number of Suicides',
            width=700,
            height=400
            )
        return fig
    
    @output
    @render_widget
    def age_and_gender():
        fig = px.scatter_3d(
            nigerian_suicide_cases,
            x="Age",
            y="Suicide Rate",
            z="Gender",  # Use Gender as the third axis (categorical)
            color="Gender",  # Color-code by gender
            title="Suicide Rate variation by Age and Gender(3D)",
            labels={"Suicide Rate": "Suicide Rate (per 100k)", "Age": "Age (Years)"},
            hover_data={"Age": True, "Gender": True, "Suicide Rate": ":.2f"},
            symbol="Gender",  # Optional: Different symbols for genders
            opacity=0.8,
            height=600,)
        fig.show()
        return fig
    
    @output
    @render_widget
    def suicide_by_gender():
        filtered_df = nigerian_suicide_cases[nigerian_suicide_cases['Gender'].isin(['FEMALE', 'MALE'])]
        # Group by Gender and sum Suicide Rate
        gender_totals = filtered_df.groupby('Gender', as_index=False)['Suicide Rate'].sum()
        fig = px.bar(
            gender_totals,
            x='Gender',
            y='Suicide Rate',
            title='Total Suicide Rates by Gender',
            labels={'Gender': 'Gender', 'Suicide Rate': 'Total Suicides'},
            color='Gender',  # Optional: to give each bar a color
            color_discrete_map={'MALE': '#00809D', 'FEMALE': '#328E6E'}
        )

        fig.update_layout(
            xaxis_title='Gender',
            yaxis_title='Suicide Rate',

        )
        return fig
    poverty_data_outputs(output)
    unemployment_data_outputs(output)
    
    # @output
    # @render_widget
    # def trends():
       
        # plt.figure(figsize=(12, 6))
        # sns.lineplot(
        #     data=male_suicide_rate,
        #     x="Suicide Year", y="Suicide Rate",
        #     marker="o",
        #     label="Male",
        #     color="#1f77b4"
        # )
        # sns.lineplot(
        #     data=female_suicide_rate,
        #     x="Suicide Year", y="Suicide Rate",
        #     marker="o", label="Female", color="#ff7f0e"
        # )
        # sns.lineplot(
        #     data=overall_suicide_rate,
        #     x="Suicide Year", y="Suicide Rate",
        #     marker="o",
        #     label="overall suicide rate",
        #     color="#2ca02c"
        # )

        # plt.fill_between(
        #     male_suicide_rate["Suicide Year"],
        #     male_suicide_rate["Lower_Rate_NL"],
        #     male_suicide_rate["Upper_Rate_NU"],
        #     alpha=0.2, color="#1f77b4"
        # )
        # plt.fill_between(
        #     female_suicide_rate["Suicide Year"],
        #     female_suicide_rate["Lower_Rate_NL"],
        #     female_suicide_rate["Upper_Rate_NU"],
        #     alpha=0.2, color="#ff7f0e"
        # )

        # plt.ylim(0, 12)
        # plt.grid(alpha=0.3)
        # plt.title("Suicide Mortality Trends in Nigeria (2000-2017)");
        # plt.legend()
        # plt.gca().xaxis.set_major_formatter(FormatStrFormatter('%.0f'));
        # plt.show();

        

# Create the app object
app = App(app_ui, server)
