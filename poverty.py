# poverty.py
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
poverty_data = pd.read_csv("data/ndp_poverty2004_2010.csv")
unemployment_data = pd.read_csv("data/unemployed.csv")

nigerian_suicide_cases = suicide_data[suicide_data["GEO_NAME_SHORT"] == "Nigeria"]
total_unemployed = unemployment_data[unemployment_data["indicator"] == "Total Unemployed"]
nigerian_suicide_cases['Date'] = suicide_data['DIM_TIME'].copy()
pov_data_sorted = poverty_data.sort_values('Date')
pov_mask = pov_data_sorted[['region', 'Date', 'Value']].reset_index()
sui_mask = nigerian_suicide_cases[['DIM_TIME','RATE_PER_100000_N','DIM_SEX','DIM_AGE','Date','GEO_NAME_SHORT']]
merged_sp1 = pov_mask.merge(sui_mask, on='Date', how='inner')


# data_2004 = merged_sp1[merged_sp1['Date'] == 2004]

# average_poverty_rate2004 = round(data_2004["Poverty Rate"].mean(), 2)

# suicide_data = pd.read_csv("data/who_suicide_latest.csv")
# poverty_data = pd.read_csv("data/ndp_poverty2004_2010.csv")
# unemployment_data = pd.read_csv("data/unemployed.csv")

# nigerian_suicide_cases = suicide_data[suicide_data["GEO_NAME_SHORT"] == "Nigeria"]
# total_unemployed = unemployment_data[unemployment_data["indicator"] == "Total Unemployed"]

# nigerian_suicide_cases['Date'] = suicide_data['DIM_TIME'].copy()
nigerian_suicide_cases.loc[:, 'Date'] = suicide_data['DIM_TIME'].copy()

nigerian_suicide_cases = nigerian_suicide_cases.copy()
nigerian_suicide_cases['Date'] = nigerian_suicide_cases['DIM_TIME']

pov_data_sorted = poverty_data.sort_values('Date')
pov_mask = pov_data_sorted[['region', 'Date', 'Value']].reset_index()
sui_mask = nigerian_suicide_cases[['DIM_TIME','RATE_PER_100000_N','DIM_SEX','DIM_AGE','Date','GEO_NAME_SHORT']]
merged_sp1 = pov_mask.merge(sui_mask, on='Date', how='inner')


nigerian_suicide_cases.rename(columns={
    "DIM_TIME": "Suicide Year",
    "DIM_SEX": "Gender",
    "RATE_PER_100000_N": "Suicide Rate",
    "RATE_PER_100000_NL": "Lower_Rate_NL",
    "RATE_PER_100000_NU": "Upper_Rate_NU",
    "DIM_AGE": "Age",
}, inplace=True)

# suicide_2010 = nigerian_suicide_cases[nigerian_suicide_cases["Suicide Year"] == 2010]
suicide_2010 = suicide_data[
        #    (suicide_data["Suicide Year"] == 2010) &
           (suicide_data["DIM_TIME"] == 2010) &
           (suicide_data["DIM_AGE"] == "TOTAL")
       ]
total_unemployed.rename(columns={
    "Value": "UE_Value",
    "Date": "UE_Date",
}, inplace=True)

poverty_data.rename(columns={
    "Value": "Pov_Value"
}, inplace=True)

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

merged_sp1.rename(columns={
    "Value": 'Poverty Rate',
    "DIM_TIME": 'Year',
    "RATE_PER_100000_N": 'Suicide Rate'
    }, inplace=True),
merged_sp1.groupby('Date').agg({
    'Poverty Rate': 'mean',
    'Suicide Rate': 'mean'
    }).round(2),

data_2004 = merged_sp1[merged_sp1['Date'] == 2004]
print("Columns in data_2004:", data_2004.columns.tolist())
print("Head of data_2004:\n", data_2004.head())

average_poverty_rate2004 = round(data_2004["Poverty Rate"].mean(), 2)
print(average_poverty_rate2004)
# Overview tab

def poverty_tab():
    return ui.nav_panel(
        "Socio-Economic Indicator (Poverty)",
        ui.layout_columns(
        ui.layout_columns(
                merged_sp1.rename(columns={
                    "Value": 'Poverty Rate',
                    "DIM_TIME": 'Year',
                    "RATE_PER_100000_N": 'Suicide Rate'
            }, inplace=True),
            merged_sp1.groupby('Date').agg({
                'Poverty Rate': 'mean',
                'Suicide Rate': 'mean'
                }).round(2),
            style="height: 200px; background:cyan; width: 500px; display:flex; justify-content:center;",
        ),


           ui.layout_columns(
            ui.value_box(
                title="Average Poverty Rate for 2004",
                value=f"{average_poverty_rate2004:.1f}%",
                showcase=faicons.icon_svg("book", width="50px"),
                theme="primary"
                ),
            ui.value_box(
                title="Average Suicide Value",
                value=f"{average_suicide_value:.1f}%",
                showcase=faicons.icon_svg("book", width="50px"),
                theme="primary"
                ),
                style="height: 200px; background:cyan; width: 500px;",
        ),style ="display:flex;width:600; background:gray"
    ),
     
       

        ui.layout_columns(
        col_widths=(6,6,6),
        *[
        ui.card(
            ui.card_header("My Card Title"),
            ui.navset_tab(
                # ui.nav_panel("Poverty Data for Year (2010)",  output_widget("poverty_data")),
                ui.nav_panel("Poverty vs. Suicide Rate (2004 vs 2010)",  output_widget("pov_vs_suicide")), 
                # ui.nav_panel("unemployment_vs_suicide",  output_widget("unemployment_vs_suicide")),
                ui.nav_panel("Suicide Rate",  output_widget("suicide_rate")), 
                
                ),      
            ),
            # ui.card(
            #     ui.card_header("testing")
            # )
            ui.card(
                ui.card_header("My Card Title"),
                ui.navset_tab(
                    ui.nav_panel("Suicide rates by age group for the year 2010 in Nigeria", output_widget("boxplot_suicide_by_age_2010")),
                    ui.nav_panel("Gender comparison for year 2010",  output_widget("gender_compare")),
                    
                ),
            ),
            ],
        ),
   )

    
def poverty_data_outputs(output):
    # @output
    # @render_widget
    # def boxplot_suicide_by_age_2010():
    #    suicide_2010 = nigerian_suicide_cases[nigerian_suicide_cases["Suicide Year"] == 2010]
      
    #    fig, ax = plt.subplots(figsize=(10, 6))
    #    sns.boxplot(data=suicide_2010, x="Age", y="Suicide Rate", ax=ax)
      
    #    ax.set_title("Suicide Rate Distribution by Age Group (2010)")
    #    ax.set_xlabel("Age Group")
    #    ax.set_ylabel("Suicide Rate (per 100k)")
    #    ax.grid(axis='y', linestyle='--', alpha=0.5)
      
    #    return fig
    
    @output
    @render_widget
    def boxplot_suicide_by_age_2010():
        # suicide_2010 = nigerian_suicide_cases[nigerian_suicide_cases["Suicide Year"] == 2010]

        # Create the Plotly boxplot
        fig = px.box(
            suicide_2010,
            x="DIM_AGE",
            y="RATE_PER_100000_N",
            title="Suicide Rate Distribution by Age Group (2010)",
            labels={
                "Age": "Age Group",
                "Suicide Rate": "Suicide Rate (per 100k)"
            },
            color="DIM_AGE"  # optional — adds color per age group
        )

        # Adjust layout (optional)
        fig.update_layout(
            xaxis_title="Age Group",
            yaxis_title="Suicide Rate (per 100k)",
            showlegend=False,
            template="plotly_white"
        )

        return fig
    
    # @output
    # @render_widget
    # def unemployment_vs_suicide():
    #     suicide_2010 = nigerian_suicide_cases[nigerian_suicide_cases["Suicide Year"] == 2010]
    #     sns.barplot(data=suicide_2010, x="Gender", y="Suicide Rate")
    #     plt.title("Suicide Rate by Gender in Nigeria (2010)");
    #     fig = px.line(
    #         merged_sp1,
    #         x="Suicide Year",
    #         y=["Suicide Rate", "UE_Value"],
    #         title="Suicide Rate vs Unemployment Rate Over Time",
    #         labels={"value": "Rate", "variable": "Metric"}
    #     )
    #     return fig
    # @output
    # @render.plot
    # def suicide_rate():
    # #    Filter for 2010 data
    # #    suicide_2010 = suicide_data[
    # #        (suicide_data["Suicide Year"] == 2010) &
    # #        (suicide_data["Age"] == "TOTAL")
    # #    ]
       
    #    # Create a new figure object
    #    fig, ax = plt.subplots(figsize=(8, 5))

    #    # Bar plot on the figure's axis
    #    sns.barplot(
    #        data=suicide_2010,
    #        x="Gender",
    #        y="Suicide Rate",
    #        ax=ax,
    #        palette={"MALE": "#3498db", "FEMALE": "#e74c3c", "TOTAL": "#2ecc71"}
    #    )

    #    ax.set_title("Suicide Rate by Gender in Nigeria (2010)")
    #    ax.set_ylabel("Suicide Rate (per 100k)")
    #    ax.set_xlabel("Gender")
    #    ax.grid(axis='y', linestyle='--', alpha=0.6)

    #    # Return the figure
    #    return fig

    @output
    @render_widget
    def suicide_rate():
    # Filter for 2010 data
        # suicide_2010 = suicide_data[
        #     (suicide_data["Suicide Year"] == 2010) &
        #     (suicide_data["Age"] == "TOTAL")
        # ]

        # Create the Plotly bar chart
        fig = px.bar(
            suicide_2010,
            # x="Gender",
            x="DIM_SEX",
            # y="Suicide Rate",
            y="RATE_PER_100000_N",
            color="DIM_SEX",
            title="Suicide Rate by Gender in Nigeria (2010)",
            color_discrete_map={
                "MALE": "#3498db",
                "FEMALE": "#e74c3c",
                "TOTAL": "#2ecc71"
            },
            labels={
                "Gender": "Gender",
                "Suicide Rate": "Suicide Rate (per 100k)"
            }
        )

        # Optional layout tweaks
        fig.update_layout(
            xaxis_title="Gender",
            yaxis_title="Suicide Rate (per 100k)",
            template="plotly_white",
            showlegend=False
        )

        fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='lightgray')

        return fig

  
#     @output
#     @render_widget
#     def poverty_data():
#        nigerian_suicide = (
#            nigerian_suicide_cases.groupby("Suicide Year")["Suicide Rate"]
#            .mean()
#            .reset_index()
#            .astype(int)
#        )
      
#    # Create figure and axis
#        fig, ax = plt.subplots(figsize=(12, 6))

#    # Seaborn line plot
#        sns.lineplot(data=nigerian_suicide, x="Suicide Year", y="Suicide Rate", marker="o", ax=ax)

#    # Add vertical line for poverty year
#        ax.axvline(2010, color="red", linestyle="--", label="Poverty Data Year (2010)")

#    # Add formatting and legend
#        ax.legend()
#        ax.xaxis.set_major_formatter(FormatStrFormatter('%.0f'))

#    # Return the figure
#        return fig
  
  
#     @output
#     @render_widget
#     def gender_compare():
#        suicide_2010 = nigerian_suicide_cases[nigerian_suicide_cases["Suicide Year"] == 2010]

#    # Create figure and axis
#        fig, ax = plt.subplots(figsize=(8, 5))

#    # Plot using Seaborn
#        sns.barplot(data=suicide_2010, x="Gender", y="Suicide Rate", ax=ax)

#    # Set title and labels
#        ax.set_title("Suicide Rate by Gender in Nigeria (2010)")
#        ax.set_xlabel("Gender")
#        ax.set_ylabel("Suicide Rate (per 100k)")
#        ax.grid(axis="y", linestyle="--", alpha=0.5)

#    # Return the figure to Shiny
#        return fig
  

    @output
    @render_widget
    def gender_compare():
        # Filter for 2010 data
        suicide_2010 = nigerian_suicide_cases[nigerian_suicide_cases["Suicide Year"] == 2010]

        # Create interactive bar chart
        fig = px.bar(
            suicide_2010,
            x="Gender",
            y="Suicide Rate",
            color="Gender",
            title="Suicide Rate by Gender in Nigeria (2010)",
            color_discrete_map={
                "MALE": "#3498db",
                "FEMALE": "#e74c3c",
                "TOTAL": "#2ecc71"
            },
            labels={
                "Gender": "Gender",
                "Suicide Rate": "Suicide Rate (per 100k)"
            },
        )

        # Tidy up layout
        fig.update_layout(
            xaxis_title="Gender",
            yaxis_title="Suicide Rate (per 100k)",
            template="plotly_white",
            showlegend=False,
        )

        # Return the Plotly figure
        return fig

#     @output
#     @render_widget
#     def pov_vs_suicide():
#        summary = merged_sp1.groupby('Date').agg({
#            'Poverty Rate': 'mean',
#            'Suicide Rate': 'mean'
#        }).reset_index()

#    # Create figure and axis
#        fig, ax = plt.subplots(figsize=(10, 6))

#    # Bar plot for Poverty Rate
#        ax.bar(summary['Date'], summary['Poverty Rate'], label='Poverty Rate', alpha=0.7)

#    # Line plot for Suicide Rate on same axis
#        ax.plot(summary['Date'], summary['Suicide Rate'], color='red', marker='o', label='Suicide Rate')

#    # Titles and labels
#        ax.set_title("Poverty vs. Suicide Rate (2004 vs 2010)")
#        ax.set_xlabel("Year")
#        ax.set_ylabel("Rate (%)")
#        ax.legend()

#    # Optionally rotate x-axis labels if needed
#        plt.xticks(rotation=45)

#    # Return the figure
#        return fig
  
    @output
    @render_widget
    def pov_vs_suicide():
        # Group and summarize data
        summary = merged_sp1.groupby("Date").agg({
            "Poverty Rate": "mean",
            "Suicide Rate": "mean"
        }).reset_index()

        # Create figure
        fig = go.Figure()

        # Add Poverty Rate as bar
        fig.add_trace(go.Bar(
            x=summary["Date"],
            y=summary["Poverty Rate"],
            name="Poverty Rate",
            marker_color="#3498db",
            opacity=0.7
        ))

        # Add Suicide Rate as line
        fig.add_trace(go.Scatter(
            x=summary["Date"],
            y=summary["Suicide Rate"],
            name="Suicide Rate",
            mode="lines+markers",
            marker=dict(color="red", size=8),
            line=dict(color="red", width=2)
        ))

        # Update layout
        fig.update_layout(
            title="Poverty vs. Suicide Rate (2004 vs 2010)",
            xaxis_title="Year",
            yaxis_title="Rate (%)",
            template="plotly_white",
            legend_title_text="Metric",
            xaxis=dict(tickangle=45)
        )

        # Return the interactive Plotly figure
        return fig
