import pandas as pd
from db import get_connection, init_db


def load_league(conn, name: str) -> int:
    cur = conn.cursor()
    cur.execute("INSERT OR IGNORE INTO leagues(name) VALUES (?)", (name,))
    conn.commit()
    cur.execute("SELECT league_id FROM leagues WHERE name = ?", (name,))
    return cur.fetchone()[0]


def ingest_nba():
    """Example: ingest full NBA league data from csvs."""
    teams_df = pd.read_csv("data/nba_teams.csv")              
    stats_df = pd.read_csv("data/nba_team_season_stats.csv")  

    with get_connection() as conn:
        league_id = load_league(conn, "NBA")
        cur = conn.cursor()

        # Insert teams
        for _, row in teams_df.iterrows():
            cur.execute(
                """
                INSERT OR IGNORE INTO teams(league_id, team_code, team_name)
                VALUES (?, ?, ?)
                """,
                (league_id, row["team_code"], row["team_name"]),
            )

        conn.commit()

        # Map team_id
        team_map = dict(
            conn.execute(
                "SELECT team_code, team_id FROM teams WHERE league_id = ?",
                (league_id,),
            ).fetchall()
        )

        # Insert season stats
        for _, row in stats_df.iterrows():
            cur.execute(
                """
                INSERT INTO team_season_stats(
                    team_id, league_id, season, games_played,
                    points_for, points_against, win_pct,
                    efficiency_metric, made_playoffs
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    team_map[row["team_code"]],
                    league_id,
                    int(row["season"]),
                    int(row["games_played"]),
                    float(row["points_for"]),
                    float(row["points_against"]),
                    float(row["win_pct"]),
                    float(row["efficiency_metric"]),
                    bool(row["made_playoffs"]),
                ),
            )
        conn.commit()


def ingest_sample_season_stats():
    """
    Ingest the three-team sample CSV:
    Lakers (NBA), Chargers (NFL), Dodgers (MLB).
    """
    df = pd.read_csv("team_season_stats_expanded.csv")

    with get_connection() as conn:
        cur = conn.cursor()

        for _, row in df.iterrows():
            league_name = row["league"]
            league_id = load_league(conn, league_name)

            # Ensure team exists
            cur.execute(
                """
                INSERT OR IGNORE INTO teams(league_id, team_code, team_name)
                VALUES (?, ?, ?)
                """,
                (league_id, row["team_code"], row["team_name"]),
            )

            # Get team_id
            cur.execute(
                """
                SELECT team_id FROM teams
                WHERE league_id = ? AND team_code = ?
                """,
                (league_id, row["team_code"]),
            )
            team_id = cur.fetchone()[0]

            # Insert season stats
            cur.execute(
                """
                INSERT INTO team_season_stats(
                    team_id, league_id, season, games_played,
                    points_for, points_against, win_pct,
                    efficiency_metric, made_playoffs
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    team_id,
                    league_id,
                    int(row["season"]),
                    int(row["games_played"]),
                    float(row["points_for"]),
                    float(row["points_against"]),
                    float(row["win_pct"]),
                    float(row["efficiency_metric"]),
                    int(row["made_playoffs"]),
                ),
            )

        conn.commit()


if __name__ == "__main__":
    init_db()

    ingest_sample_season_stats()
