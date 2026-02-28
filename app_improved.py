import dash
from dash import dcc, html, Input, Output
import plotly.express as px
import plotly.graph_objects as go

from db import fetch_df
from modeling import predict_team_playoff_prob

LEAGUES = ["NBA", "NFL", "MLB"]
COLORS = {
    "NBA": "#1f77b4",
    "NFL": "#ff7f0e", 
    "MLB": "#2ca02c"
}

app = dash.Dash(__name__, suppress_callback_exceptions=True)
server = app.server  # for deployment

app.layout = html.Div([
    # Header
    html.Div([
        html.H1("Sports Analytics Dashboard", 
                style={
                    'textAlign': 'center',
                    'color': '#2c3e50',
                    'marginBottom': '10px',
                    'fontFamily': 'Arial, sans-serif'
                }),
        html.P("Interactive analysis of team performance across NBA, NFL, and MLB",
               style={
                   'textAlign': 'center',
                   'color': '#7f8c8d',
                   'marginBottom': '30px',
                   'fontSize': '16px'
               })
    ]),
    
    # Main content area
    html.Div([
        # Left panel - Controls
        html.Div([
            html.Div([
                html.Label("Select League", 
                          style={'fontWeight': 'bold', 'marginBottom': '5px'}),
                dcc.Dropdown(
                    id="league-dropdown",
                    options=[{"label": lg, "value": lg} for lg in LEAGUES],
                    value="NBA",
                    clearable=False,
                    style={'marginBottom': '20px'}
                ),
            ]),
            
            html.Div([
                html.Label("Select Season", 
                          style={'fontWeight': 'bold', 'marginBottom': '5px'}),
                dcc.Dropdown(
                    id="season-dropdown",
                    clearable=False,
                    style={'marginBottom': '20px'}
                ),
            ]),
            
            # Info card
            html.Div([
                html.H4("About", style={'marginBottom': '10px'}),
                html.P("This dashboard uses machine learning to predict playoff "
                      "probabilities based on team performance metrics.",
                      style={'fontSize': '14px', 'lineHeight': '1.6'}),
                html.Hr(),
                html.P("Features used:", style={'fontWeight': 'bold', 'fontSize': '14px'}),
                html.Ul([
                    html.Li("Win Percentage"),
                    html.Li("Points For/Against"),
                    html.Li("Efficiency Metric"),
                    html.Li("Games Played")
                ], style={'fontSize': '13px'})
            ], style={
                'backgroundColor': '#f8f9fa',
                'padding': '15px',
                'borderRadius': '5px',
                'marginTop': '20px'
            })
        ], style={
            'width': '28%',
            'display': 'inline-block',
            'verticalAlign': 'top',
            'padding': '20px',
            'backgroundColor': '#ffffff',
            'borderRadius': '8px',
            'boxShadow': '0 2px 4px rgba(0,0,0,0.1)'
        }),
        
        # Right panel - Visualizations
        html.Div([
            dcc.Loading(
                id="loading-1",
                type="default",
                children=[
                    dcc.Graph(id="playoff-prob-graph", style={'marginBottom': '30px'}),
                    dcc.Graph(id="cross-sport-metric-graph"),
                ]
            )
        ], style={
            'width': '68%',
            'display': 'inline-block',
            'paddingLeft': '2%',
            'verticalAlign': 'top'
        })
    ], style={'padding': '20px'}),
    
    # Footer
    html.Div([
        html.P("Data Source: Team Season Statistics | Built with Dash & Plotly",
               style={
                   'textAlign': 'center',
                   'color': '#95a5a6',
                   'fontSize': '12px',
                   'marginTop': '40px'
               })
    ])
], style={
    'backgroundColor': '#ecf0f1',
    'minHeight': '100vh',
    'fontFamily': 'Arial, sans-serif'
})


@app.callback(
    Output("season-dropdown", "options"),
    Output("season-dropdown", "value"),
    Input("league-dropdown", "value")
)
def update_season_options(league):
    """
    Update available seasons based on selected league.
    
    Args:
        league: Selected league name (NBA, NFL, or MLB)
        
    Returns:
        tuple: (season options, default selected season)
    """
    try:
        df = fetch_df("""
            SELECT DISTINCT season
            FROM team_season_stats s
            JOIN leagues l ON s.league_id = l.league_id
            WHERE l.name = ?
            ORDER BY season DESC
        """, (league,))
        
        if df.empty:
            return [], None
            
        options = [{"label": int(s), "value": int(s)} for s in df["season"]]
        default = options[0]["value"] if options else None  # Most recent season
        return options, default
        
    except Exception as e:
        print(f"Error updating seasons: {e}")
        return [], None


@app.callback(
    Output("playoff-prob-graph", "figure"),
    Input("league-dropdown", "value"),
    Input("season-dropdown", "value")
)
def update_playoff_graph(league, season):
    """
    Generate playoff probability scatter plot.
    
    Args:
        league: Selected league
        season: Selected season
        
    Returns:
        plotly figure with playoff probability predictions
    """
    if season is None:
        return go.Figure().add_annotation(
            text="No data available",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False,
            font=dict(size=20, color="gray")
        )
    
    try:
        df = predict_team_playoff_prob(league, season)
        
        if df.empty:
            return go.Figure().add_annotation(
                text=f"No data for {league} {season}",
                xref="paper", yref="paper",
                x=0.5, y=0.5, showarrow=False,
                font=dict(size=16, color="gray")
            )
        
        # Create enhanced scatter plot
        fig = px.scatter(
            df,
            x="win_pct",
            y="playoff_prob",
            text="team_name",
            title=f"{league} {season}: Win Percentage vs Playoff Probability",
            labels={
                "win_pct": "Win Percentage",
                "playoff_prob": "Playoff Probability"
            },
            color_discrete_sequence=[COLORS.get(league, "#3498db")]
        )
        
        # Styling improvements
        fig.update_traces(
            textposition="top center",
            marker=dict(size=12, line=dict(width=2, color='white')),
            textfont=dict(size=10)
        )
        
        fig.update_layout(
            plot_bgcolor='white',
            paper_bgcolor='white',
            font=dict(family="Arial, sans-serif"),
            title_font_size=18,
            xaxis=dict(
                gridcolor='lightgray',
                range=[0, 1],
                tickformat='.0%'
            ),
            yaxis=dict(
                gridcolor='lightgray',
                range=[0, 1],
                tickformat='.0%'
            ),
            hovermode='closest'
        )
        
        # Add diagonal reference line (perfect prediction)
        fig.add_shape(
            type="line",
            x0=0, y0=0, x1=1, y1=1,
            line=dict(color="gray", width=1, dash="dash"),
        )
        
        return fig
        
    except Exception as e:
        print(f"Error creating playoff graph: {e}")
        return go.Figure().add_annotation(
            text="Error loading data",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False,
            font=dict(size=16, color="red")
        )


@app.callback(
    Output("cross-sport-metric-graph", "figure"),
    Input("season-dropdown", "value")
)
def update_cross_sport_graph(season):
    """
    Generate cross-sport efficiency comparison bar chart.
    
    Args:
        season: Selected season
        
    Returns:
        plotly figure comparing efficiency across leagues
    """
    if season is None:
        return go.Figure().add_annotation(
            text="Select a season",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False,
            font=dict(size=20, color="gray")
        )
    
    try:
        df = fetch_df("""
            SELECT l.name AS league, AVG(s.efficiency_metric) AS avg_eff
            FROM team_season_stats s
            JOIN leagues l ON s.league_id = l.league_id
            WHERE s.season = ?
            GROUP BY l.name
            ORDER BY avg_eff DESC
        """, (season,))
        
        if df.empty:
            return go.Figure().add_annotation(
                text=f"No data for season {season}",
                xref="paper", yref="paper",
                x=0.5, y=0.5, showarrow=False,
                font=dict(size=16, color="gray")
            )
        
        # Create bar chart with custom colors
        fig = px.bar(
            df,
            x="league",
            y="avg_eff",
            title=f"Cross-Sport Efficiency Comparison ({season} Season)",
            labels={"avg_eff": "Average Efficiency Metric", "league": "League"},
            color="league",
            color_discrete_map=COLORS
        )
        
        fig.update_layout(
            plot_bgcolor='white',
            paper_bgcolor='white',
            font=dict(family="Arial, sans-serif"),
            title_font_size=18,
            showlegend=False,
            xaxis=dict(gridcolor='lightgray'),
            yaxis=dict(gridcolor='lightgray')
        )
        
        fig.update_traces(
            marker_line_color='white',
            marker_line_width=2
        )
        
        return fig
        
    except Exception as e:
        print(f"Error creating efficiency graph: {e}")
        return go.Figure().add_annotation(
            text="Error loading data",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False,
            font=dict(size=16, color="red")
        )


if __name__ == "__main__":
    app.run(debug=True, host='127.0.0.1', port=8050)
