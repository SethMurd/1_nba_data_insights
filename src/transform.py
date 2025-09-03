import pandas as pd
from src.paths import DATA
from src.config import TEAM_ABBREV
from src.metrics import efg, to_rate, ft_rate

OUT = DATA / "team_games.parquet"

def build_team_games(team_abbrev: str = TEAM_ABBREV) -> pd.DataFrame:
    box = pd.read_parquet(DATA / "boxscores.parquet")

    # Aggregate to team-per-game
    team = (box.groupby(["GAME_ID","TEAM_ABBREVIATION"], as_index=False)
              .agg({"FGM":"sum","FGA":"sum","FG3M":"sum","FTA":"sum","TO":"sum","REB":"sum","PTS":"sum"}))

    # Split team vs opponent and join
    tgt = team[team["TEAM_ABBREVIATION"] == team_abbrev].copy()
    opp = (team[team["TEAM_ABBREVIATION"] != team_abbrev]
             .groupby("GAME_ID", as_index=False).sum(numeric_only=True))

    df = tgt.merge(opp, on="GAME_ID", suffixes=("", "_OPP"))

    # Four Factors + differentials
    df["EFG"]      = efg(df["FGM"],     df["FG3M"],     df["FGA"])
    df["EFG_OPP"]  = efg(df["FGM_OPP"], df["FG3M_OPP"], df["FGA_OPP"])
    df["EFG_DIFF"] = df["EFG"] - df["EFG_OPP"]

    df["TOVR"]      = to_rate(df["TO"],     df["FGA"],     df["FTA"])
    df["TOVR_OPP"]  = to_rate(df["TO_OPP"], df["FGA_OPP"], df["FTA_OPP"])
    df["TOVR_DIFF"] = df["TOVR"] - df["TOVR_OPP"]

    df["FTR"]      = ft_rate(df["FTA"],     df["FGA"])
    df["FTR_OPP"]  = ft_rate(df["FTA_OPP"], df["FGA_OPP"])
    df["FTR_DIFF"] = df["FTR"] - df["FTR_OPP"]

    df["REB_DIFF"] = df["REB"] - df["REB_OPP"]
    df["WIN"]      = (df["PTS"] > df["PTS_OPP"]).astype(int)

    df.to_parquet(OUT, index=False)
    return df

if __name__ == "__main__":
    print(build_team_games().head())
