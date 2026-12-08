# Week-by-week PPR game logs for the player-card chart.
# One entry per game: [week, opponent, ppr_points, team] plus a 5th item for playoff games ("WC", "DIV", "CON", "SB").
# Includes regular season + playoffs, and games where a player took offensive snaps but recorded no stats (0.0 pts, from snap counts, 2012+).
import pandas as pd, os, subprocess
B = 'https://github.com/nflverse/nflverse-data/releases/download'
D = '/home/claude/nfldata/hist'
ROUNDS = ['WC', 'DIV', 'CON', 'SB']
_pfr = None

def _get(url, path):
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        r = subprocess.run(['curl', '-sSfL', '-o', path, url])
        if r.returncode != 0:
            if os.path.exists(path): os.remove(path)
            return None
    return path

def _pfr_map():
    global _pfr
    if _pfr is None:
        p = pd.read_csv('/home/claude/nfldata/players.csv', usecols=['gsis_id', 'pfr_id'], low_memory=False).dropna()
        _pfr = dict(zip(p.pfr_id, p.gsis_id))
    return _pfr

def season_logs(year, ids, stats_path=None, snaps_path=None):
    """Return {player_id: [[week, opp, pts, team(, round)], ...]} for one season."""
    stats_path = stats_path or _get(f'{B}/stats_player/stats_player_week_{year}.csv', f'{D}/w{year}.csv')
    d = pd.read_csv(stats_path, usecols=['player_id', 'week', 'season_type', 'team', 'opponent_team', 'fantasy_points_ppr'], low_memory=False)
    d = d[d.player_id.isin(ids) & d.season_type.isin(['REG', 'POST'])]
    reg_max = 18 if year >= 2021 else 17
    rows = {}
    for r in d.itertuples(index=False):
        rows[(r.player_id, int(r.week))] = [int(r.week), r.opponent_team, round(float(0 if pd.isna(r.fantasy_points_ppr) else r.fantasy_points_ppr), 1), r.team]
    # games played with no stat line -> 0.0 (snap counts exist from 2012)
    if year >= 2012:
        sp = snaps_path or _get(f'{B}/snap_counts/snap_counts_{year}.csv', f'{D}/s{year}.csv')
        if sp:
            s = pd.read_csv(sp, usecols=['week', 'pfr_player_id', 'team', 'opponent', 'offense_snaps', 'game_type'], low_memory=False)
            s = s[s.offense_snaps.fillna(0) > 0]
            m = _pfr_map()
            for r in s.itertuples(index=False):
                pid = m.get(r.pfr_player_id)
                if pid in ids and (pid, int(r.week)) not in rows:
                    rows[(pid, int(r.week))] = [int(r.week), r.opponent, 0.0, r.team]
    out = {}
    for (pid, w), e in rows.items():
        if w > reg_max:
            k = w - reg_max - 1
            e = e + [ROUNDS[min(k, 3)]]
        out.setdefault(pid, []).append(e)
    for v in out.values(): v.sort(key=lambda e: e[0])
    return out
