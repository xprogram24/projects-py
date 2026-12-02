import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html, Input, Output

df = pd.read_csv('NigFoodsecuity.csv')
cycle_order = df['Date of analysis'].unique()[::-1].tolist()  # Mar 2021 -> Sep 2025

tot_df = df[df['Phase'] == 'all'].groupby(['Date of analysis', 'state'], as_index=False)['Number'].sum()
tot_df = tot_df.rename(columns={'Number': 'total_pop'})

cri_df = df[df['Phase'] == '3+'].groupby(['Date of analysis', 'state'], as_index=False)['Number'].sum()
cri_df = cri_df.rename(columns={'Number': 'crisis_pop'})

state_cycle_df = pd.merge(tot_df, cri_df, on=['Date of analysis', 'state'])
state_cycle_df['Date of analysis'] = pd.Categorical(
    state_cycle_df['Date of analysis'],
    categories=cycle_order,
    ordered=True
)
state_cycle_df = state_cycle_df.sort_values(['state', 'Date of analysis'])
state_cycle_df['pct_crisis'] = (state_cycle_df['crisis_pop'] / state_cycle_df['total_pop']) * 100

sep2025_df = state_cycle_df[state_cycle_df['Date of analysis'] == 'Sep 2025'].copy()
states_list = sorted(sep2025_df['state'].unique())


app = Dash(__name__)
app.layout = html.Div(style = {'padding': '20px', 'fontFamily': 'Arial, sans-serif'}, children=[
    html.H1('Nigeria Acute Food Insecurity Explorer (IPC Phase 3+)', style={'textAlign': 'center'}),
    html.P('Track state-level crisis trends (2021–2025) and compare severity rankings.', style={'textAlign': 'center'}),

    #drop dwon and radio buttons
    html.Div(style = {'display': 'flex', 'justifyContent': 'space-between', 'marginBottom': '20px'}, 
             children=[
                 #left side
                 html.Div(style = {'width':'50%'}, children = [
                     html.Label('Select State:', style={'fontWeight': 'bold'}),
                     dcc.Dropdown(
                        id='state-dropdown',
                        options=states_list,
                        value='Borno',
                        clearable=False
                     )
                 ]),

                 #right side
                 html.Div(style = {'width':'50%'}, children = [
                        html.Label('Select Metric:', style={'fontWeight': 'bold'}),
                        dcc.RadioItems(
                            id='metric-radio',
                            options=[
                                {'label': 'Severity Rate (%)', 'value': 'pct_crisis'},
                                {'label': 'People in Phase 3+ (Headcount)', 'value': 'crisis_pop'}
                            ],
                            value='pct_crisis',
                            inline=True,
                    )
                ])

             ]),
    #graph
    #dynamic kpi callout banner
    html.Div(
        id = 'kpi-banner',style = {
            'backgroundColor': '#fff3f3',
            'borderLeft': '5px solid #b22222',
            'padding': '15px',
            'marginBottom': '20px',
            'fontSize': '18px',
            'fontWeight': 'bold'
            }),

    # Side-by-Side Charts Row
    html.Div(style = {'display':'flex','gap':'20px'}, children = [
        html.Div(style  = {'width':'50%'}, children = [
            dcc.Graph(id='state-trend-graph')
        ]),
        html.Div(style  = {'width':'50%'}, children = [
                    dcc.Graph(id='top10-bar-graph')
        ])
    ])
])
@app.callback(
    Output('kpi-banner', 'children'),
    Output('state-trend-graph', 'figure'),
    Output('top10-bar-graph', 'figure'),
    Input('state-dropdown', 'value'),
    Input('metric-radio','value')
)
def update_dashboard(selected_state, selected_metric):
    #kpi text
    row = sep2025_df[sep2025_df['state'] == selected_state].iloc[0]
    summary_string = f"{selected_state} (Sep 2025): {int(row['crisis_pop']):,} people in Phase 3+ ({row['pct_crisis']:.1f}% of analyzed population)"

    #Left Chart (fig_trend):
    # Left Chart (fig_trend):
    state_trend_df = state_cycle_df[state_cycle_df['state'] == selected_state]
    fig_trend = px.line(
        state_trend_df,
        x='Date of analysis',
        y=selected_metric,
        markers=True,
        category_orders={'Date of analysis': cycle_order},
        title=f"{selected_state} Trend (2021–2025)"
    )
    #Right Chart (fig_bar):
    sep2025_sorted = sep2025_df.sort_values(by =selected_metric, ascending = False).head(10)
    fig_bar =  px.bar(sep2025_sorted, x=selected_metric, y='state', orientation='h',title='Top 10 States (Sep 2025)')
    fig_bar.update_yaxes(autorange='reversed')

    return summary_string, fig_trend, fig_bar
if __name__ == '__main__': app.run(debug=True)