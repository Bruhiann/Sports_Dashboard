# Sports Analytics Dashboard

An interactive web application for analyzing team performance across NBA, NFL, and MLB using machine learning to predict playoff probabilities.

## Features

- **Multi-Sport Analysis**: Compare teams across NBA, NFL, and MLB
- **Playoff Predictions**: Machine learning model predicts playoff probability based on season statistics
- **Interactive Visualizations**: Dynamic charts and graphs built with Plotly
- **Cross-Sport Comparisons**: Analyze efficiency metrics across different leagues

## Tech Stack

- **Backend**: Python, SQLite
- **Frontend**: Dash (Python web framework)
- **Data Viz**: Plotly
- **ML**: scikit-learn (Logistic Regression)
- **Database**: SQLite with normalized schema

## Project Structure

```
sports-analytics-dashboard/
│
├── app.py                 # Main Dash application
├── db.py                  # Database connection and queries
├── modeling.py            # Machine learning model training/prediction
├── ingest.py             # Data ingestion pipeline
├── schema.sql            # Database schema definition
├── sports.db             # SQLite database
└── data/
    └── team_season_stats_sample.csv
```

## Database Schema

The application uses a normalized SQLite database with the following tables:

- **leagues**: Stores league information (NBA, NFL, MLB)
- **teams**: Team details linked to leagues
- **team_season_stats**: Season-level statistics for each team
- **games**: Individual game records (optional)

## Setup & Installation

### Prerequisites
- Python 3.8+
- pip

### Installation Steps

1. Clone the repository
```bash
git clone <repository-url>
cd sports-analytics-dashboard
```

2. Install dependencies
```bash
pip install dash plotly pandas scikit-learn
```

3. Initialize the database and load sample data
```bash
python ingest.py
```

4. Run the application
```bash
python app.py
```

5. Open your browser to `http://127.0.0.1:8050`

## Usage

### Loading Data

To add new data, update the CSV file or modify `ingest.py`:

```python
from ingest import ingest_sample_season_stats
ingest_sample_season_stats()
```

### Training Models

Models are automatically trained when you select a league for the first time. The training process:

1. Fetches historical data for the selected league
2. Trains a logistic regression model on features like win %, points for/against, efficiency
3. Saves the model to `models/` directory
4. Uses the model to predict playoff probabilities

### Features Used for Prediction

- Games Played
- Points For (average)
- Points Against (average)
- Win Percentage
- Efficiency Metric (sport-specific calculation)

## Key Features Explained

### Playoff Probability Model

The dashboard uses logistic regression to predict whether a team will make the playoffs based on their season statistics. The model is trained on historical data and outputs a probability between 0 and 1.

**Fallback Logic**: If there's insufficient data (e.g., only one team in the database), the model uses win percentage as a proxy for playoff probability.

### Cross-Sport Efficiency

Compares average efficiency metrics across leagues for a given season. Each sport has a different calculation:
- **NBA**: Points per possession
- **NFL**: Yards per play
- **MLB**: Runs per game ratio

## Example Queries

The application supports custom SQL queries through the `fetch_df()` function:

```python
from db import fetch_df

# Get all teams in NBA
df = fetch_df("""
    SELECT t.team_name, AVG(s.win_pct) as avg_win_pct
    FROM teams t
    JOIN team_season_stats s ON t.team_id = s.team_id
    JOIN leagues l ON t.league_id = l.league_id
    WHERE l.name = 'NBA'
    GROUP BY t.team_name
""")
```

## Future Enhancements

- [ ] Live data integration with sports APIs (ESPN, NBA.com, etc.)
- [ ] Player-level statistics and analysis
- [ ] More sophisticated ML models (Random Forest, XGBoost)
- [ ] Historical trend analysis and projections
- [ ] Export reports to PDF/Excel
- [ ] User authentication and saved dashboards

## Contributing

Feel free to submit issues or pull requests for improvements.

## License

MIT License

## Author

**Brian Hoang Tran**
- UC Irvine - Mathematics with Data Science Concentration
- Expected Graduation: March 2026

## Contact

For questions or feedback, please reach out via [email/LinkedIn].
