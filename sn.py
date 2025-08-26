import faicons
from functools import partial

from shiny.express import ui
from shiny.ui import page_navbar


ui.page_opts(
    title="Data Analysis of Suicide in Nigeria",  
    page_fn=partial(page_navbar, id="page"),  
)

with ui.nav_panel("Overview"):
    with ui.layout_columns(col_widths=(4, 4, 4)):  # 3 equal-width columns (12-grid layout)
        ui.value_box(
            title="Average Suicide Rate",
            value="5,300",
            showcase_icon="bi-bar-chart-line",  # Bootstrap icon
            theme="primary"
        )
        ui.value_box(
            "KPI Title",
            "$1 Billion Dollars",
            "Up 30% VS PREVIOUS 30 DAYS",
            showcase=faicons.icon_svg("piggy-bank", width="50px"),
            theme="bg-gradient-indigo-purple",  
        ),
        ui.value_box(
            title="Male Suicide Rate",
            value="75%",
            showcase_icon="bi-gender-male",
            theme="info"
        )
        ui.value_box(
            title="Female Suicide Rate",
            value="2018",
            showcase_icon="gender-female",
            theme="warning"
        )

with ui.nav_panel("Socio-Economics Indicator (Poverty)"):  
    "Page B content"

with ui.nav_panel("Socio-Economics Indicator (Unemployment)"):  
    "Page C content"


#comments
# Define UI pages
# overview = ui.nav_panel("Overview")
# with ui.layout_columns(col_widths=(4, 4, 4)):  # 3 equal-width columns (12-grid layout)
#         ui.value_box(
#             title="Average Suicide Rate",
#             value="5,300",
#             showcase_icon="bi-bar-chart-line",  # Bootstrap icon
#             theme="primary"
#         )
#         ui.value_box(
#             "KPI Title",
#             "$1 Billion Dollars",
#             "Up 30% VS PREVIOUS 30 DAYS",
#             showcase=faicons.icon_svg("piggy-bank", width="50px"),
#             theme="bg-gradient-indigo-purple",  
#         ),
#         ui.value_box(
#             title="Male Suicide Rate",
#             value="75%",
#             showcase_icon="bi-gender-male",
#             theme="info"
#         )
#         ui.value_box(
#             title="Female Suicide Rate",
#             value="2018",
#             showcase_icon="gender-female",
#             theme="warning"
#         )

# ui.nav_panel(
#     "Dashboard",
#     ui.row(
#         ui.column(6, ui.output_plot("bar_by_state")),
#         ui.column(6, ui.output_plot("line_over_time")),
#     ),
#     ui.row(
#         ui.column(6, ui.output_plot("pie_by_gender")),
#         ui.column(6, ui.output_plot("box_by_age")),
#     ),
# )
# overview = ui.nav_panel(
#     "Overview",
#     ui.layout_columns(
#         col_widths=(3, 3, 3, 3),
#         ui.value_box(
#             title="Average Suicide Rate",
#             value="5,300",
#             showcase_icon="bi-bar-chart-line",
#             theme="primary"
#         ),
#         ui.value_box(
#             title="KPI Title",
#             value="$1 Billion Dollars",
#             subtitle="Up 30% VS PREVIOUS 30 DAYS",
#             showcase=faicons.icon_svg("piggy-bank", width="50px"),
#             theme="bg-gradient-indigo-purple",
#         ),
#         ui.value_box(
#             title="Male Suicide Rate",
#             value="75%",
#             showcase_icon="bi-gender-male",
#             theme="info"
#         ),
#         ui.value_box(
#             title="Female Suicide Rate",
#             value="2018",
#             showcase_icon="bi-gender-female",
#             theme="warning"
#         ),
#     ),
# )