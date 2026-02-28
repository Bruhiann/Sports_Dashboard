# app.py
import dash
from dash import dcc, html, Input, Output

import plotly.express as px

from db import fetch_df
from modeling import predict_team_playoff_prob

LEAGUES = ["NBA", "NFL", "MLB"]

app = dash.Dash(__name__)
server = app.server  # for deployment (Heroku, etc.)

app.layout = html.Div([
    html.H1("Sports Analytics Dashboard"),

    html.Div([
        html.Label("League"),
        dcc.Dropdown(
            id="league-dropdown",
            options=[{"label": lg, "value": lg} for lg in LEAGUES],
            value="NBA",
            clearable=False
        ),
        html.Label("Season"),
        dcc.Dropdown(id="season-dropdown", clearable=False),
    ], style={"width": "30%", "display": "inline-block", "verticalAlign": "top"}),

    html.Div([
        dcc.Graph(id="playoff-prob-graph"),
        dcc.Graph(id="cross-sport-metric-graph"),
    ], style={"width": "68%", "display": "inline-block", "paddingLeft": "2%"})
])

@app.callback(
    Output("season-dropdown", "options"),
    Output("season-dropdown", "value"),
    Input("league-dropdown", "value")
)
def update_season_options(league):
    df = fetch_df("""
        SELECT DISTINCT season
        FROM team_season_stats s
        JOIN leagues l ON s.league_id = l.league_id
        WHERE l.name = ?
        ORDER BY season
    """, (league,))
    options = [{"label": int(s), "value": int(s)} for s in df["season"]]
    default = options[-1]["value"] if options else None
    return options, default

@app.callback(
    Output("playoff-prob-graph", "figure"),
    Input("league-dropdown", "value"),
    Input("season-dropdown", "value")
)
def update_playoff_graph(league, season):
    if season is None:
        return px.scatter(title="No data")
    df = predict_team_playoff_prob(league, season)
    fig = px.scatter(
        df,
        x="win_pct",
        y="playoff_prob",
        text="team_name",
        title=f"{league} {season}: Win% vs Predicted Playoff Probability",
        labels={"win_pct": "Win Percentage", "playoff_prob": "Playoff Probability"}
    )
    fig.update_traces(textposition="top center")
    return fig

@app.callback(
    Output("cross-sport-metric-graph", "figure"),
    Input("season-dropdown", "value")
)
def update_cross_sport_graph(season):
    if season is None:
        return px.bar(title="No data")
    df = fetch_df("""
        SELECT l.name AS league, AVG(s.efficiency_metric) AS avg_eff
        FROM team_season_stats s
        JOIN leagues l ON s.league_id = l.league_id
        WHERE s.season = ?
        GROUP BY l.name
    """, (season,))
    fig = px.bar(
        df,
        x="league",
        y="avg_eff",
        title=f"Cross-Sport Efficiency Comparison (Season {season})",
        labels={"avg_eff": "Average Efficiency Metric"}
    )
    return fig

if __name__ == "__main__":
    app.run(debug=True)
