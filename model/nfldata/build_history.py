# Builds fantasy/history.json: every game (regular season + playoffs, 0-point games from snap counts) for every
# player in the pool, for each finished season from 1999 through last season. Used by the player-card chart.
# Run by weekly_update.sh whenever history.json is missing a finished season or a player in the pool.
import json, sys
sys.path.insert(0, '/home/claude/nfldata')
from game_logs import season_logs
F = '/home/claude/fantasy/'
CUR = int(__import__('pandas').read_csv('/home/claude/nfldata/stats26.csv', usecols=['season']).season.max())
ids = set(r[0] for r in json.load(open(F + 'frozen/players.json'))) | set(r[0] for r in json.load(open(F + 'players.json')))
import os
if '--if-needed' in sys.argv and os.path.exists(F + 'history.json') and os.path.exists(F + 'history_meta.json'):
    m = json.load(open(F + 'history_meta.json'))
    if m.get('through') == CUR - 1 and ids <= set(m.get('ids', [])):
        print('history up to date (through', CUR - 1, ')'); sys.exit(0)
H = {}
for y in range(1999, CUR):
    for pid, g in season_logs(y, ids).items():
        H.setdefault(pid, {})[str(y)] = g
meta = {'through': CUR - 1, 'ids': sorted(ids)}
open(F + 'history.json', 'w').write(json.dumps(H, separators=(',', ':')))
open(F + 'history_meta.json', 'w').write(json.dumps(meta))
print('history for', len(H), 'players, seasons 1999 -', CUR - 1)
