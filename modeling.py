# modeling.py
import pickle
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression

from db import fetch_df

MODEL_DIR = Path("models")
MODEL_DIR.mkdir(exist_ok=True)

# Features to use if/when we can actually train a model
FEATURES = [
    "games_played",
    "points_for",
    "points_against",
    "win_pct",
    "efficiency_metric",
]


def train_league_model(league_name: str):
    """
    Train a logistic regression model for a given league.

    If there is only ONE class in made_playoffs (e.g. all 1s),
    we *skip* training and return None. The caller should fall back
    to a simple heuristic (like using win_pct as playoff_prob).
    """
    query = """
        SELECT t.team_name, s.*
        FROM team_season_stats s
        JOIN leagues l ON s.league_id = l.league_id
        JOIN teams t ON s.team_id = t.team_id
        WHERE l.name = ?
    """
    df = fetch_df(query, (league_name,))

    if df.empty:
        return None

    X = df[FEATURES].values
    y = df["made_playoffs"].astype(int).values

    unique_classes = np.unique(y)
    if unique_classes.size < 2:
        # Not enough class variation to train a model
        # (e.g. only one team, and it made playoffs).
        # Return None so callers know to use a fallback.
        return None

    model = LogisticRegression(max_iter=1000)
    model.fit(X, y)

    with open(MODEL_DIR / f"{league_name}_playoffs.pkl", "wb") as f:
        pickle.dump(model, f)

    return model


def load_league_model(league_name: str):
    """
    Load a trained model from disk if it exists, otherwise try to train one.

    May return None if we don't have enough data to train.
    """
    path = MODEL_DIR / f"{league_name}_playoffs.pkl"
    if path.exists():
        with open(path, "rb") as f:
            return pickle.load(f)

    # Try training
    return train_league_model(league_name)


def predict_team_playoff_prob(league_name: str, season: int):
    """
    Return a DataFrame with predicted playoff probability for each team
    in a given league + season.

    If we don't have enough data to train a proper model (only one class),
    we fall back to a simple heuristic:
        playoff_prob = win_pct
    """
    df = fetch_df(
        """
        SELECT t.team_name, s.*
        FROM team_season_stats s
        JOIN leagues l ON s.league_id = l.league_id
        JOIN teams t ON s.team_id = t.team_id
        WHERE l.name = ? AND s.season = ?
        """,
        (league_name, season),
    )

    if df.empty:
        return df  # nothing to show

    model = load_league_model(league_name)

    if model is None:
        # Fallback: no real model (not enough data).
        # Use win_pct as a proxy for playoff probability.
        df["playoff_prob"] = df["win_pct"].astype(float)
    else:
        X = df[FEATURES].values
        probs = model.predict_proba(X)[:, 1]  # P(made_playoffs=1)
        df["playoff_prob"] = probs

    return df[["team_name", "season", "win_pct", "efficiency_metric", "playoff_prob"]]
