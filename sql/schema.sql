-- sql/schema.sql

CREATE TABLE IF NOT EXISTS leagues (
    league_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS teams (
    team_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    league_id   INTEGER NOT NULL,
    team_code   TEXT NOT NULL,
    team_name   TEXT NOT NULL,
    FOREIGN KEY (league_id) REFERENCES leagues(league_id)
);

CREATE TABLE IF NOT EXISTS games (
    game_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    league_id     INTEGER NOT NULL,
    season        INTEGER NOT NULL,
    game_date     TEXT NOT NULL,
    home_team_id  INTEGER NOT NULL,
    away_team_id  INTEGER NOT NULL,
    home_score    INTEGER,
    away_score    INTEGER,
    FOREIGN KEY (league_id)    REFERENCES leagues(league_id),
    FOREIGN KEY (home_team_id) REFERENCES teams(team_id),
    FOREIGN KEY (away_team_id) REFERENCES teams(team_id)
);

CREATE TABLE IF NOT EXISTS team_season_stats (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    team_id           INTEGER NOT NULL,
    league_id         INTEGER NOT NULL,
    season            INTEGER NOT NULL,
    games_played      INTEGER,
    points_for        REAL,
    points_against    REAL,
    win_pct           REAL,
    efficiency_metric REAL,
    made_playoffs     INTEGER,
    FOREIGN KEY (team_id)   REFERENCES teams(team_id),
    FOREIGN KEY (league_id) REFERENCES leagues(league_id)
);
