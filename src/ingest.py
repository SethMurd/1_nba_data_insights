import pandas as pd
import time
from nba_api.stats.static import teams
from nba_api.stats.endpoints import leaguegamefinder, boxscoretraditionalv2
from src.paths import DATA
from src.config import TEAM_FULL_NAME, SEASON

GAMES_PATH = DATA / "games.parquet"
BOX_PATH   = DATA / "boxscores.parquet"

def get_team_id(name: str) -> int:
    return [t for t in teams.get_teams() if t["full_name"] == name][0]["id"]

def fetch_games(team_id: int, season: str) -> pd.DataFrame:
    res = leaguegamefinder.LeagueGameFinder(team_id_nullable=team_id, season_nullable=season)
    df = res.get_data_frames()[0]
    df.to_parquet(GAMES_PATH, index=False)
    return df

def fetch_boxscores(game_ids) -> pd.DataFrame:
    frames = []
    for gid in game_ids:
        time.sleep(0.6)  # be polite to the API
        df = boxscoretraditionalv2.BoxScoreTraditionalV2(game_id=gid).get_data_frames()[0]
        frames.append(df.assign(GAME_ID=gid))
    out = pd.concat(frames, ignore_index=True)
    out.to_parquet(BOX_PATH, index=False)
    return out

def load_or_ingest():
    if GAMES_PATH.exists() and BOX_PATH.exists():
        return pd.read_parquet(GAMES_PATH), pd.read_parquet(BOX_PATH)
    tid = get_team_id(TEAM_FULL_NAME)
    games = fetch_games(tid, SEASON)
    box   = fetch_boxscores(games["GAME_ID"].unique().tolist())
    return games, box

if __name__ == "__main__":
    g, b = load_or_ingest()
    print("games:", g.shape, "box:", b.shape)
