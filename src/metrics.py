import pandas as pd

def efg(fgm, fg3m, fga):
    return (fgm + 0.5 * fg3m) / fga

def to_rate(to, fga, fta):
    denom = (fga + 0.44 * fta + to).replace(0, pd.NA)
    return to / denom

def ft_rate(fta, fga):
    denom = fga.replace(0, pd.NA)
    return fta / denom
