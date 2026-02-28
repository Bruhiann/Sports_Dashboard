import sqlite3
from pathlib import Path
import pandas as pd

DB_PATH = Path("sports.db")


def get_connection():
    """Return a SQLite connection to the sports.db file."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create tables according to sql/schema.sql."""
    schema_path = Path("sql") / "schema.sql"
    with get_connection() as conn, open(schema_path, "r", encoding="utf-8") as f:
        conn.executescript(f.read())
        conn.commit()


def fetch_df(query: str, params=None) -> pd.DataFrame:
    """
    Convenience helper to run a SELECT query and return a pandas DataFrame.

    Example:
        df = fetch_df("SELECT * FROM team_season_stats WHERE season = ?", (2024,))
    """
    if params is None:
        params = ()
    with get_connection() as conn:
        return pd.read_sql_query(query, conn, params=params)
