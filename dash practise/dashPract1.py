import pandas as pd
import plotly.express as px
import dash
from dash import Dash, dcc, html, Input, Output
from dash import html


df_2007 = px.data.gapminder().query("year == 2007")


app = Dash(__name__)
app.layout = html.Div(children=[
    # 1. Top Header (Full width, stacked normally)
    html.H1('Global Gapminder Explorer (2007)', style={'textAlign': 'center'}),
    html.P('Select a continent and metric below to explore the data.'),

    # 2. Middle Control Bar (ONLY this row uses display: flex)
    html.Div(style={'display': 'flex', 'gap': '20px', 'marginBottom': '20px'}, children=[
        html.Div(style={'width': '50%'}, children=[
            html.Label("Select Continent:"),
            dcc.Dropdown(
                id='continent-dropdown',
                options=['Africa', 'Americas', 'Asia', 'Europe', 'Oceania'],
                value='Africa',
                clearable=False
            )
        ]),
        html.Div(style={'width': '50%'}, children=[
            html.Label("Select Metric:"),
            dcc.RadioItems(
                id='metric-radio',
                options=[
                    {'label': 'Population', 'value': 'pop'},
                    {'label': 'Life Expectancy', 'value': 'lifeExp'},
                    {'label': 'GDP per Capita', 'value': 'gdpPercap'}
                ],
                value='pop',
                inline=True
            )
        ])
    ]),

    # 3. Bottom Chart & Footer (Full width again!)
    dcc.Graph(id='gapminder-graph'  ),
    html.P('Data source: Gapminder dataset')
])


@app.callback(
    Output('gapminder-graph', 'figure'),
    Input('continent-dropdown', 'value'),
    Input('metric-radio', 'value')
)

def update_chart(selected_continent, selected_metric):
    filtered_df = df_2007[df_2007['continent'] == selected_continent].sort_values(by=selected_metric, ascending=False)
    fig = px.bar(filtered_df,x= 'country',y= selected_metric,title= f'{selected_metric} in {selected_continent} (2007)')

    return fig

if __name__ == '__main__':
    app.run(debug=True)