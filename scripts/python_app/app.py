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



app = dash.Dash(__name__,assets_folder=os.path.join(os.curdir,"assets"))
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
                        dcc.Dropdown(
                            id='dropdown1',
                            style={'color':'black'},
                            options=[{'label': i, 'value': i} for i in league_choices],
                            value=league_choices[0]
                        )
                    ], width=3),
                    dbc.Col([
                        dcc.Dropdown(
                            id='dropdown2',
                            style={'color':'black'},
                            options=[{'label': i, 'value': i} for i in division_choices],
                            value=division_choices[0]
                        )
                    ], width=3),
                    dbc.Col([
                        dcc.Dropdown(
                            id='dropdown3',
                            style={'color':'black'},
                            options=[{'label': i, 'value': i} for i in team_choices],
                            value=team_choices[0]
                        )
                    ], width=3),
                    dbc.Col([
                        dcc.Dropdown(
                            id='dropdown4',
                            style={'color':'black'},
                            options=[{'label': i, 'value': i} for i in metric_choices],
                            value=metric_choices[0]
                        )
                    ], width=3)
                ])
            ]
        )

    ])  
])       


# ----- Process Parent-Child Dictionary Filtering
@app.callback(
    Output('dropdown2', 'options'), 
    Output('dropdown2', 'value'),
    Input('dropdown1', 'value') 
)
def set_division_options_for_league(selected_league):
        return [{'label': i, 'value': i} for i in league_division_dict[selected_league]], league_division_dict[selected_league][0]


@app.callback(
    Output('dropdown3', 'options'), 
    Output('dropdown3', 'value'),
    Input('dropdown2', 'value') 
)
def set_team_options_for_division(selected_division):
        return [{'label': i, 'value': i} for i in division_team_dict[selected_division]], division_team_dict[selected_division][0]



if __name__ == "__main__":
    app.run(debug=True)
