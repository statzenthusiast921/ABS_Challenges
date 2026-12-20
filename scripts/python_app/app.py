import pandas as pd
import numpy as np
import os
import plotly.express as px
import dash
from dash import dcc, html
import dash_bootstrap_components as dbc
from dash.dependencies import Input, Output, State
from dash import dash_table
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import janitor


#----- Read in and set up data
url1 = 'https://raw.githubusercontent.com/statzenthusiast921/ABS_Challenges/refs/heads/main/data/challenge_data_2026_reg.csv'
url2 = 'https://raw.githubusercontent.com/statzenthusiast921/ABS_Challenges/refs/heads/main/data/taptochallenge_challenges_2026_P.csv'

df1 = pd.read_csv(url1).clean_names()
df2 = pd.read_csv(url2).clean_names()

df1['Post_Ind'] = 'Regular Season'
df2['Post_Ind'] = 'Postseason'

df = pd.concat([df1, df2]).sort_values(by = 'date')
df['role'] = df['role'].str.title()

# ----- Result of Challenge
conditions = [
    (df['call'] == "Called Strike") & df['result'],
    (df['call'] == "Called Strike") & ~df['result'],
    (df['call'] == "Ball") & df['result'],
    (df['call'] == "Ball") & ~df['result'],
]

choices = [
    "Ball",
    "Strike",
    "Strike",
    "Ball",
]

df['updated_call'] = np.select(conditions, choices, default=df['call'])
col = df.pop('updated_call')
df.insert(15, 'updated_call', col)

# ----- Define Leagues

al = ['ATH', 'BAL', 'BOS', 'CWS', 'CLE', 
      'DET', 'HOU', 'KC',  'LAA', 'MIN', 
      'NYY', 'SEA', 'TEX', 'TOR', 'TB'
] 

nl = ['AZ',  'ATL', 'CHC', 'CIN', 'COL', 
      'LAD', 'MIA', 'MIL', 'NYM', 'PHI', 
      'PIT', 'SD',  'SF',  'STL', 'WSH'
]

league_map = {t: 'AL' for t in al} | {t: 'NL' for t in nl}

df['league'] = df['team'].map(league_map)
league_colors = {'AL': 'crimson', 'NL': 'royalblue'}
role_colors = {'batter': 'green', 'pitcher': 'purple', 'catcher': 'orange'}

# ----- Define divisions
al_east    = ['BAL', 'BOS', 'NYY', 'TB',  'TOR']
al_central = ['CWS', 'CLE', 'DET', 'KC',  'MIN']
al_west    = ['ATH', 'HOU', 'LAA', 'SEA', 'TEX']

nl_east    = ['ATL', 'MIA', 'NYM', 'PHI', 'WSH']
nl_central = ['CHC', 'CIN', 'MIL', 'PIT', 'STL']
nl_west    = ['AZ',  'COL', 'LAD', 'SD',  'SF']

division_map = (
    {t: 'AL East' for t in al_east} |
    {t: 'AL Central' for t in al_central} |
    {t: 'AL West' for t in al_west} |
    {t: 'NL East' for t in nl_east} |
    {t: 'NL Central' for t in nl_central} |
    {t: 'NL West' for t in nl_west}
)

df['division'] = df['team'].map(division_map)


league_choices = np.sort(df['league'].unique())
division_choices = np.sort(df['division'].unique())
team_choices = np.sort(df['team'].unique())
position_choices = np.sort(df['role'].unique())
player_choices = np.sort(df['player'].dropna().unique())
metric_choices = ['Total Challenges', 'Total Wins', 'Total Losses', '% Wins', '% Losses']


#----- League --> Division Dictionary
df_for_dict = df[['league','division']]
df_for_dict = df_for_dict.drop_duplicates(keep='first')
league_division_dict = df_for_dict.groupby('league')['division'].apply(list).to_dict()

#----- Division --> Team Dictionary
df_for_dict2 = df[['division','team']]
df_for_dict2= df_for_dict2.drop_duplicates(keep='first')
division_team_dict = df_for_dict2.groupby('division')['team'].apply(list).to_dict()

#----- Team --> Player Dictionary
df_for_dict3 = df[['team','player']]
df_for_dict3= df_for_dict3.drop_duplicates(keep='first')
team_player_dict = df_for_dict3.groupby('team')['player'].apply(list).to_dict()

#----- Role --> Player Dictionary
df_for_dict4 = df[['role','player']]
df_for_dict4= df_for_dict4.drop_duplicates(keep='first')
role_player_dict = df_for_dict4.groupby('role')['player'].apply(list).to_dict()

#----- League --> Team Dictionary
df_for_dict5 = df[['league', 'team']].drop_duplicates()
league_team_dict = df_for_dict5.groupby('league')['team'].apply(list).to_dict()

#----- Define style for different pages in app
tabs_styles = {
    'height': '44px'
}
tab_style = {
    'borderBottom': '1px solid #d6d6d6',
    'padding': '6px',
    'fontWeight': 'bold',
    'color':'white',
    'backgroundColor': '#222222'

}

tab_selected_style = {
    'borderTop': '1px solid #d6d6d6',
    'borderBottom': '1px solid #d6d6d6',
    'backgroundColor': '#626ffb',
    'color': 'white',
    'padding': '6px'
}



app = dash.Dash(
    __name__,
    assets_folder=os.path.join(os.curdir,"assets"), 
    external_stylesheets=[dbc.themes.BOOTSTRAP]
)
server = app.server
app.layout = html.Div([
    dcc.Tabs([

        # ----- Tab 1: Welcome
        dcc.Tab(label='Welcome', value='tab-1', style=tab_style, selected_style=tab_selected_style,
            children=[
                html.Div([
                    html.H1(dcc.Markdown('''**Welcome to my MLB ABS Challenge Dashboard!**''')),
                    html.Br()
                ]),

                html.Div([
                    html.P(dcc.Markdown('''**What is the purpose of this dashboard?**'''), style={'color':'white'}),
                ], style={'text-decoration': 'underline'}),
                html.Div([
                    html.P("This dashboard was created as a tool to answer the following questions:", style={'color':'white'}),
                    html.Br()
                ]),

                html.Div([
                    html.P(dcc.Markdown('''**What data is being used for this analysis?**'''), style={'color':'white'}),
                ], style={'text-decoration': 'underline'}),
                html.Div([
                    html.P([
                        "The data used for this analysis was pulled using APIs from ",
                        html.A("setlist.fm", href='https://www.setlist.fm/'),
                        " to gather all historical setlists for the artists I chose as well as "
                    ], style={'color':'white'}),
                    html.Br()
                ]),

                html.Div([
                    html.P(dcc.Markdown('''**What are the limitations of this data?**'''), style={'color':'white'}),
                ], style={'text-decoration': 'underline'}),
                html.Div([
                    html.P("1.) I was not able to pull every single concert for the selected artists in the time span I researched.", style={'color':'white'}),
                ])
            ]
        ),

        # ----- Tab 2: Challenges
        dcc.Tab(label='Challenges', value='tab-2', style=tab_style, selected_style=tab_selected_style,
            children=[
                dbc.Row([
                    dbc.Col([
                        dbc.Label('Choose a league: '),
                        dcc.Dropdown(
                            id='dropdown1',
                            style={'color':'black'},
                            options=[{'label': i, 'value': i} for i in ['All'] + list(league_choices)],
                            value='All',
                            clearable=False
                        )
                    ], width=3),
                    dbc.Col([
                        dbc.Label('Choose a division: '),
                        dcc.Dropdown(
                            id='dropdown2',
                            style={'color':'black'},
                            options=[{'label': i, 'value': i} for i in ['All'] + list(division_choices)],
                            value='All',
                            clearable=False
                        )
                    ], width=3),
                    dbc.Col([
                        dbc.Label('Choose a team: '),
                        dcc.Dropdown(
                            id='dropdown3',
                            style={'color':'black'},
                            options=[{'label': i, 'value': i} for i in ['All'] + list(team_choices)],
                            value='All',
                            clearable=False
                        )
                    ], width=3),
                    dbc.Col([
                        dbc.Label('Choose a metric: '),
                        dcc.Dropdown(
                            id='dropdown4',
                            style={'color':'black'},
                            options=[{'label': i, 'value': i} for i in metric_choices],
                            value=metric_choices[0]
                        )
                    ], width=3)
                ]),
                dbc.Row([
                    dbc.Col([
                        html.Div(id='player_challenges')
                    ], width = 6),
                    dbc.Col([
                        dcc.Graph(id = 'challenges')
                    ], width = 6),
                ])
            ]
        ),
        dcc.Tab(label='Distance', value='tab-3', style=tab_style, selected_style=tab_selected_style,
                children = [
                    dbc.Row([
                        dbc.Col([
                            dbc.Label('Choose a league: '),
                            dcc.Dropdown(
                                id='dropdown5',
                                style={'color':'black'},
                                options=[{'label': i, 'value': i} for i in ['All'] + list(league_choices)],
                                value='All',
                                clearable=False
                            )
                        ], width = 4),
                        dbc.Col([
                            dbc.Label('Choose a division: '),
                            dcc.Dropdown(
                                id='dropdown6',
                                style={'color':'black'},
                                options=[{'label': i, 'value': i} for i in ['All'] + list(division_choices)],
                                value='All',
                                clearable=False
                            )
                        ], width = 4),
                        dbc.Col([
                            dbc.Label('Choose a team: '),
                            dcc.Dropdown(
                                id='dropdown7',
                                style={'color':'black'},
                                options=[{'label': i, 'value': i} for i in ['All'] + list(team_choices)],
                                value='All',
                                clearable=False
                            )
                        ], width = 4)
                    ]),
                    dbc.Row([
                        dbc.Col([
                            html.Div(id = 'player_distance_table')
                        ], width = 6),
                        dbc.Col([
                            dcc.Graph(id = 'team_distanace_chart'),
                            dcc.Graph(id = 'player_distance_chart')
                        ], width = 6)
                    ])
                ]

        ),
        dcc.Tab(label='Over Time', value='tab-4', style=tab_style, selected_style=tab_selected_style,
            children = [
                dbc.Row([
                    dbc.Col([
                        dbc.Label('Choose team #1: '),
                        dcc.Dropdown(
                            id='dropdown8',
                            style={'color':'black'},
                            options=team_choices,
                            value='ATH',
                            clearable=False
                        )
                    ], width = 6),
                    dbc.Col([
                        dbc.Label('Choose team #2: '),
                         dcc.Dropdown(
                             id='dropdown9',
                             style={'color':'black'},
                             options=team_choices,
                             value='ATL',
                             clearable=False
                         )                       
                    ], width = 6)
                ]),
                dbc.Row([
                    dbc.Col(
                        dcc.Graph(id = 'over_time_team1')
                    ),
                    dbc.Col(
                        dcc.Graph(id = 'over_time_team2')
                    )
                ])
            ]
        )



    ])  
])       


# ----- Callbacks for Dropdowns

@app.callback(
    Output('dropdown2', 'options'),
    Output('dropdown2', 'value'),
    Input('dropdown1', 'value')
)
def set_division_options_for_league(selected_league):
    if selected_league == 'All':
        divisions = list(division_choices)
    else:
        divisions = league_division_dict[selected_league]
    options = ['All'] + sorted(divisions)
    return [{'label': i, 'value': i} for i in options], 'All'


@app.callback(
    Output('dropdown3', 'options'),
    Output('dropdown3', 'value'),
    Input('dropdown1', 'value'),
    Input('dropdown2', 'value')
)
def set_team_options(selected_league, selected_division):
    if selected_division != 'All':
        teams = division_team_dict[selected_division]
    elif selected_league != 'All':
        teams = league_team_dict[selected_league]
    else:
        teams = list(team_choices)
    options = ['All'] + sorted(teams)
    return [{'label': i, 'value': i} for i in options], 'All'



@app.callback(
    Output('dropdown6', 'options'),
    Output('dropdown6', 'value'),
    Input('dropdown5', 'value')
)
def set_division_options_for_league2(selected_league):
    if selected_league == 'All':
        divisions = list(division_choices)
    else:
        divisions = league_division_dict[selected_league]
    options = ['All'] + sorted(divisions)
    return [{'label': i, 'value': i} for i in options], 'All'


@app.callback(
    Output('dropdown7', 'options'),
    Output('dropdown7', 'value'),
    Input('dropdown5', 'value'),
    Input('dropdown6', 'value')
)
def set_team_options2(selected_league, selected_division):
    if selected_division != 'All':
        teams = division_team_dict[selected_division]
    elif selected_league != 'All':
        teams = league_team_dict[selected_league]
    else:
        teams = list(team_choices)
    options = ['All'] + sorted(teams)
    return [{'label': i, 'value': i} for i in options], 'All'




# ----- Challenge Callbacks
@app.callback(
    Output('challenges', 'figure'),
    Input('dropdown4', 'value')
)
def challenges_by_league(selected_metric):
    filtered = df[df['Post_Ind'] == "Regular Season"]

    if selected_metric in ('Total Challenges', 'Total Wins', 'Total Losses'):
        if selected_metric == 'Total Wins':
            filtered = filtered[filtered['result']]
        elif selected_metric == 'Total Losses':
            filtered = filtered[~filtered['result']]

        data = filtered.groupby(['team', 'league']).size().reset_index(name='value')

    else:
        pct = (filtered.groupby(['team', 'league'])['result'].mean() * 100).round(1)
        if selected_metric == '% Losses':
            pct = 100 - pct
        data = pct.reset_index(name='value')

    fig = px.bar(
        data, x='team', y='value', color='league',
        color_discrete_map=league_colors,
        labels={'value': selected_metric, 'team': 'Team', 'league': 'League'},
        category_orders={'league': ['AL', 'NL']},
    )

    fig.update_xaxes(
        categoryorder='total descending',
        tickangle=315,
        title_text='',
        showgrid=False,
        linecolor='#3a3a3a',
    )
    fig.update_yaxes(
        title_text=selected_metric,
        gridcolor='#3a3a3a',
        zeroline=False,
    )

    fig.update_traces(
        marker_line_width=0,
        hovertemplate='<b>%{x}</b><br>' + selected_metric + ': %{y}<extra></extra>'
    )

    fig.update_layout(
        title=dict(
            text=f'<b>{selected_metric} by Team</b>',
            x=0.5,
            xanchor='center',
            font=dict(size=16, color='white')
        ),
        height=525,
        paper_bgcolor='#222222',
        plot_bgcolor='#222222',
        font=dict(color='white', size=12),
        legend=dict(
            title_text='',
            orientation='h',
            yanchor='bottom',
            y=1,
            xanchor='right',
            x=0.5
        ),
        margin=dict(l=50, r=20, t=80, b=60),
        bargap=0.2,
    )
    return fig
       

# ---- Player Challenges

@app.callback(
    Output('player_challenges','children'),
    Input('dropdown1','value'),
    Input('dropdown2','value'),
    Input('dropdown3','value')
)
def table(dd1, dd2, dd3):

    filtered_df = df
    if dd1 != 'All':
        filtered_df = filtered_df[filtered_df['league'] == dd1]
    if dd2 != 'All':
        filtered_df = filtered_df[filtered_df['division'] == dd2]
    if dd3 != 'All':
        filtered_df = filtered_df[filtered_df['team'] == dd3]

    table_df = filtered_df[['player', 'result']].value_counts().reset_index()
    table_df = table_df.pivot(index='player', columns='result', values='count').fillna(0).astype(int)
    table_df = table_df.rename(columns={True: 'wins', False: 'losses'})
    table_df['total'] = table_df['wins'] + table_df['losses']
    table_df['win_pct'] = (table_df['wins'] / table_df['total'] * 100).round(1)
    table_df = table_df.rename_axis(columns=None).reset_index().sort_values(['total', 'win_pct'], ascending=[False, False])

    team_lookup = filtered_df.sort_values('date').groupby('player')['team'].last()
    table_df.insert(1, 'team', table_df['player'].map(team_lookup))

    table_df.columns = ['Player', 'Team', 'Wins', 'Losses', 'Total Challenges', 'Win %']

    return dash_table.DataTable(
        columns=[{"name": i, "id": i} for i in table_df.columns],
        data=table_df.to_dict('records'),

        sort_action='native', sort_mode='multi',
        page_action='native', page_current=0, page_size=14,

        style_table={'overflowX': 'auto', 'borderRadius': '8px'},

        style_header={
            'backgroundColor': '#626ffb',
            'color': 'white',
            'fontWeight': 'bold',
            'border': 'none',
            'textAlign': 'left',
        },
        style_cell={
            'backgroundColor': '#222222',
            'color': 'white',
            'border': 'none',
            'borderBottom': '1px solid #3a3a3a',
            'padding': '8px 12px',
            'fontSize': '12px',
            'textAlign': 'center',
            'minWidth': '70px',
            'overflow': 'hidden',
            'textOverflow': 'ellipsis',
        },
        style_cell_conditional=[
            {'if': {'column_id': 'Player'}, 'textAlign': 'left', 'minWidth': '150px'},
        ],
        style_data_conditional=[
            {'if': {'row_index': 'odd'}, 'backgroundColor': '#2b2b2b'},
            {'if': {'filter_query': '{Win %} >= 50', 'column_id': 'Win %'}, 'color': '#4cd964'},
            {'if': {'filter_query': '{Win %} < 50', 'column_id': 'Win %'}, 'color': '#ff6b6b'},
        ]
    )


# ----- Player Challenges by Distance

@app.callback(
    Output('player_distance_table','children'),
    Input('dropdown5','value'),
    Input('dropdown6','value'),
    Input('dropdown7','value')
)
def table2(dd5, dd6, dd7):

    filtered_df = df
    if dd5 != 'All':
        filtered_df = filtered_df[filtered_df['league'] == dd5]
    if dd6 != 'All':
        filtered_df = filtered_df[filtered_df['division'] == dd6]
    if dd7 != 'All':
        filtered_df = filtered_df[filtered_df['team'] == dd7]


    table = filtered_df.pivot_table(index='player', columns='result', values='dist_in_', aggfunc='mean').round(2)
    table = table.rename(columns={False: 'avg_dist_lost', True: 'avg_dist_won'})
    table = table.reset_index()

    team_lookup = filtered_df.sort_values('date').groupby('player')['team'].last()
    table.insert(1, 'team', table['player'].map(team_lookup))

    latest = filtered_df.sort_values('date').groupby('player').last()
    table['league'] = table['player'].map(latest['league'])
    table['division'] = table['player'].map(latest['division'])
    table['team'] = table['player'].map(latest['team'])

    table = table[['player', 'team', 'avg_dist_lost', 'avg_dist_won']]
    table.columns = ['Player', 'Team', 'Avg Dist Lost', 'Avg Dist Won']

    totals = filtered_df.groupby('player').size().reset_index(name = 'Total')
    totals = totals.rename(columns={'player': 'Player'})

    table = pd.merge(table, totals, on = 'Player', how = 'left')
    table = table.sort_values(['Total','Avg Dist Won'], ascending=[False, False])



    return dash_table.DataTable(
        columns=[{"name": i, "id": i} for i in table.columns],
        data=table.to_dict('records'),

        sort_action='native', sort_mode='multi',
        page_action='native', page_current=0, page_size=25,

        style_table={'overflowX': 'auto', 'borderRadius': '8px'},

        style_header={
            'backgroundColor': '#626ffb',
            'color': 'white',
            'fontWeight': 'bold',
            'border': 'none',
            'textAlign': 'left',
        },
        style_cell={
            'backgroundColor': '#222222',
            'color': 'white',
            'border': 'none',
            'borderBottom': '1px solid #3a3a3a',
            'padding': '8px 12px',
            'fontSize': '12px',
            'textAlign': 'center',
            'minWidth': '70px',
            'overflow': 'hidden',
            'textOverflow': 'ellipsis',
        },
        style_cell_conditional=[
            {'if': {'column_id': 'Player'}, 'textAlign': 'left', 'minWidth': '150px'},
        ]
    )


# ----- Distance Callbacks
@app.callback(
    Output('team_distanace_chart', 'figure'),
    Input('dropdown5', 'value'),
    Input('dropdown6', 'value'),
    Input('dropdown7', 'value')
)
def team_distance_chart(dd5, dd6, dd7):

    filtered_df = df
    if dd5 != 'All':
        filtered_df = filtered_df[filtered_df['league'] == dd5]
    if dd6 != 'All':
        filtered_df = filtered_df[filtered_df['division'] == dd6]
    if dd7 != 'All':
        filtered_df = filtered_df[filtered_df['team'] == dd7]

    team_dist = filtered_df.pivot_table(index=['team', 'league'], columns='result', values='dist_in_', aggfunc='mean').reindex(columns=[False, True]).round(2)
    team_dist = team_dist.rename(columns={False: 'avg_dist_lost', True: 'avg_dist_won'})
    team_dist = team_dist.reset_index()

    fig = px.scatter(
            team_dist,
            x='avg_dist_lost', y='avg_dist_won',
            color='league',
            color_discrete_map=league_colors,
            category_orders={'league': ['AL', 'NL']},
            hover_name='team',
            hover_data={
                'league': False, 
                'avg_dist_lost': ':.2f',
                'avg_dist_won': ':.2f',
            },
            labels={
                'avg_dist_lost': 'Avg Distance Lost (in)',
                'avg_dist_won': 'Avg Distance Won (in)',
                'league': 'League',
            }
        )
    fig.add_hline(y=0, line_dash='dash', line_color='white')
    fig.add_vline(x=0, line_dash='dash', line_color='white')
    fig.update_traces(marker=dict(size=10))
    fig.update_xaxes(gridcolor='#3a3a3a', zeroline=False)
    fig.update_yaxes(gridcolor='#3a3a3a', zeroline=False)
    fig.update_layout(
            title=dict(text='<b>Avg Challenge Distance by Team</b>', x=0.5, xanchor='center',
                    font=dict(size=16, color='white')),
            height=400,
            paper_bgcolor='#222222',
            plot_bgcolor='#222222',
            font=dict(color='white', size=12),
            legend=dict(title_text='', orientation='h', yanchor='bottom', y=1, xanchor='right', x=1),
            margin=dict(l=50, r=20, t=80, b=50),
        )
    return fig

@app.callback(
    Output('player_distance_chart', 'figure'),
    Input('dropdown5', 'value'),
    Input('dropdown6', 'value'),
    Input('dropdown7', 'value')
)
def player_distance_chart(dd5, dd6, dd7):

    filtered_df = df
    if dd5 != 'All':
        filtered_df = filtered_df[filtered_df['league'] == dd5]
    if dd6 != 'All':
        filtered_df = filtered_df[filtered_df['division'] == dd6]
    if dd7 != 'All':
        filtered_df = filtered_df[filtered_df['team'] == dd7]

    player_dist = filtered_df.pivot_table(index='player', columns='result', values='dist_in_', aggfunc='mean').reindex(columns=[False, True]).round(2)
    player_dist = player_dist.rename(columns={False: 'avg_dist_lost', True: 'avg_dist_won'})
    player_dist = player_dist.reset_index()

    latest = filtered_df.sort_values('date').groupby('player').last()
    player_dist['team'] = player_dist['player'].map(latest['team'])
    player_dist['league'] = player_dist['player'].map(latest['league'])
    player_dist['role'] = player_dist['player'].map(latest['role'])

    fig = px.scatter(
        player_dist,
        x='avg_dist_lost', y='avg_dist_won',
        color='role',
        color_discrete_map=role_colors,
        category_orders={'role': ['Batter', 'Pitcher', 'Catcher']},
        hover_name='player',
        hover_data={
            'league': False,
            'team': True,
            'avg_dist_lost': ':.2f',
            'avg_dist_won': ':.2f',
            'role': True
        },
        labels={
            'avg_dist_lost': 'Avg Distance Lost (in)',
            'avg_dist_won': 'Avg Distance Won (in)',
            'league': 'League',
            'team': 'Team',
            'role': 'Position'
        }
    )
    fig.update_traces(marker=dict(size=10))
    fig.update_xaxes(gridcolor='#3a3a3a', zeroline=False)
    fig.update_yaxes(gridcolor='#3a3a3a', zeroline=False)
    fig.add_hline(y=0, line_dash='dash', line_color='white')
    fig.add_vline(x=0, line_dash='dash', line_color='white')
    fig.update_layout(
        title=dict(text='<b>Avg Challenge Distance by Player</b>', x=0.5, xanchor='center',
                   font=dict(size=16, color='white')),
        height=400,
        paper_bgcolor='#222222',
        plot_bgcolor='#222222',
        font=dict(color='white', size=12),
        legend=dict(title_text='', orientation='h', yanchor='bottom', y=1, xanchor='right', x=1),
        margin=dict(l=50, r=20, t=80, b=50),
    )
    return fig


# ----- Over Time: Disallow the same selection for team comparison over time

@app.callback(
    Output('dropdown8', 'options'),
    Input('dropdown9', 'value')
)
def set_team1_options(team2):
    return [{'label': t, 'value': t} for t in team_choices if t != team2]


@app.callback(
    Output('dropdown9', 'options'),
    Input('dropdown8', 'value')
)
def set_team2_options(team1):
    return [{'label': t, 'value': t} for t in team_choices if t != team1]

# ----- Over Time Callbacks
@app.callback(
    Output('over_time_team1', 'figure'),
    Input('dropdown8', 'value')
)
def over_time_team1(dd8):

    filtered_df = df[(df['team'] == dd8) & (df['result'] == True)]
    filtered_df['date'] = pd.to_datetime(filtered_df['date'])

    all_dates = pd.date_range(pd.to_datetime(df['date']).min(), pd.to_datetime(df['date']).max())

    timeline = filtered_df.groupby('date').size().reindex(all_dates, fill_value=0).rename_axis('date').reset_index(name='count')

    # ----- Average per day within each month
    timeline['month'] = timeline['date'].dt.to_period('M')
    timeline['monthly_avg'] = timeline.groupby('month')['count'].transform('mean')

    team1_fig = px.line(timeline, x='date', y='count')

    # ----- Overlay the monthly average in red
    team1_fig.add_trace(go.Scatter(
        x=timeline['date'],
        y=timeline['monthly_avg'],
        mode='lines',
        line=dict(color='red', width=3),
        name='Monthly average'
    ))

    return team1_fig

@app.callback(
    Output('over_time_team2', 'figure'),
    Input('dropdown9', 'value')
)
def over_time_team2(dd9):

    filtered_df = df[(df['team'] == dd9) & (df['result'] == True)]
    filtered_df['date'] = pd.to_datetime(filtered_df['date'])

    all_dates = pd.date_range(pd.to_datetime(df['date']).min(), pd.to_datetime(df['date']).max())

    timeline = filtered_df.groupby('date').size().reindex(all_dates, fill_value=0).rename_axis('date').reset_index(name='count')

    # ----- Average per day within each month
    timeline['month'] = timeline['date'].dt.to_period('M')
    timeline['monthly_avg'] = timeline.groupby('month')['count'].transform('mean')

    team2_fig = px.line(timeline, x='date', y='count')

    # ----- Overlay the monthly average in red
    team2_fig.add_trace(go.Scatter(
        x=timeline['date'],
        y=timeline['monthly_avg'],
        mode='lines',
        line=dict(color='red', width=3),
        name='Monthly average'
    ))

    return team2_fig


if __name__ == "__main__":
    app.run(debug=True)
