import sys;sys.path.insert(0,'/home/claude/fantasy')
import json
# Builds the Draft Room page + local standalone test copy, then the app.
import glob,os,datetime
import pandas as _pd
WEEK=str(int(_pd.read_csv('/home/claude/nfldata/stats26.csv',usecols=['week']).week.max()))
DATE_LONG=datetime.date.today().strftime('%b %-d, %Y')
D=datetime.date.today().strftime('%b %-d')
t=open('/home/claude/fantasy/template.html').read()
FZ='/home/claude/fantasy/frozen/'
FMETA=json.load(open(FZ+'meta.json'))
def _order(fn):
    # Frozen order file (draft_order.json / top_order.json). If a player's NFL id changed, remap by name in memory; the order never changes.
    D=json.load(open('/home/claude/fantasy/'+fn));pool={r[1]:r[0] for r in json.load(open(FZ+'players.json'))};ids=set(pool.values())
    names=D.get('names',[]);out=[]
    for k,i in enumerate(D['ids']):
        if i not in ids and k<len(names) and names[k] in pool: i=pool[names[k]]
        out.append(i)
    return {'set':D['set'],'ids':out}
def _livewk():
    sys.path.insert(0,'/home/claude/nfldata');from game_logs import season_logs
    ids=set(r[0] for r in json.load(open(FZ+'players.json')))|set(r[0] for r in json.load(open('/home/claude/fantasy/players.json')))
    yr=int(_pd.read_csv('/home/claude/nfldata/stats26.csv',usecols=['season']).season.max())
    return season_logs(yr,ids,'/home/claude/nfldata/stats26.csv','/home/claude/nfldata/snaps26.csv')
def _livestat():
    # Live 2026 stats for display everywhere (every game played): {id:[games, ppr, ppg, line, target share, PPG pos rank]}
    B=json.load(open('/home/claude/fantasy/badges.json'))
    out={r[0]:[r[9],r[10],r[11],r[12],r[13],B.get(r[0],{}).get('pr')] for r in json.load(open('/home/claude/fantasy/players.json'))}
    # every other player in the app's pool: compute straight from the game logs (all games, incl. 0-stat games)
    sys.path.insert(0,'/home/claude/nfldata');from game_logs import season_logs
    pool={r[0]:r[2] for r in json.load(open(FZ+'players.json'))}
    miss=[i for i in pool if i not in out]
    if miss:
        s=_pd.read_csv('/home/claude/nfldata/stats26.csv',low_memory=False);s=s[(s.season_type=='REG')&s.player_id.isin(miss)]
        A=s.groupby('player_id').sum(numeric_only=True)
        logs=season_logs(int(s.season.max()) if len(s) else 2026,set(miss),'/home/claude/nfldata/stats26.csv','/home/claude/nfldata/snaps26.csv')
        f=lambda v:f"{int(v):,}"
        for i in miss:
            g=len([e for e in logs.get(i,[]) if len(e)<5])
            if not g: continue
            x=A.loc[i] if i in A.index else None
            ppr=round(float(x.fantasy_points_ppr),1) if x is not None else 0.0
            pos=pool[i]
            if x is None: line='No stats (played on offense only)'
            elif pos=='QB': line=f"{f(x.passing_yards)} pass yds · {int(x.passing_tds)} TD · {int(x.passing_interceptions)} INT · {f(x.rushing_yards)} rush yds · {int(x.rushing_tds)} rush TD"
            elif pos=='RB': line=f"{int(x.carries)} car · {f(x.rushing_yards)} yds · {int(x.rushing_tds)} TD · {int(x.receptions)} rec · {int(x.receiving_yards)} rec yds · {int(x.receiving_tds)} rec TD"
            else: line=f"{int(x.receptions)} rec · {f(x.receiving_yards)} yds · {int(x.receiving_tds)} TD on {int(x.targets)} targets"
            out[i]=[g,ppr,round(ppr/g,1),line,None,None]
    return out
def _live():
    # Weekly-updated Player stats page ONLY (independent of the Top 125 and draft board orders):
    # rows of [id, name, pos, team, games, 2026 PPG, 2025 PPG, 2027 proj, pos rank by PPG]
    B=json.load(open('/home/claude/fantasy/badges.json'))
    return {'rows':[[r[0],r[1],r[2],r[3],r[9],r[11],B.get(r[0],{}).get('p25'),r[16],B.get(r[0],{}).get('pr')] for r in json.load(open('/home/claude/fantasy/players.json'))]}
def _draft_ids():
    # Frozen draft order. If a player's NFL id changed (e.g. a rookie placeholder id), remap by name in memory; the order never changes.
    D=json.load(open('/home/claude/fantasy/draft_order.json'));pool={r[1]:r[0] for r in json.load(open('/home/claude/fantasy/players.json'))};ids=set(pool.values())
    names=D.get('names',[]);out=[]
    for k,i in enumerate(D['ids']):
        if i not in ids and k<len(names) and names[k] in pool: i=pool[names[k]]
        out.append(i)
    return {'set':D['set'],'ids':out}
t=t.replace('__PLAYERS__',open(FZ+'players.json').read()).replace('__BREAK__',open(FZ+'breakouts.json').read()).replace('__BADGES__',open(FZ+'badges.json').read()).replace('__TOPORDER__',json.dumps(_order('top_order.json'))).replace('__LIVE__',json.dumps(_live())).replace('__LIVESTAT__',json.dumps(_livestat(),separators=(',',':'))).replace('__FWEEK__',str(FMETA['week'])).replace('__HIST__',open('/home/claude/fantasy/history.json' if os.path.exists('/home/claude/fantasy/history.json') else FZ+'history.json').read()).replace('__LIVEWK__',json.dumps(_livewk(),separators=(',',':'))).replace('__TRADE__',json.dumps(__import__('trade_data').build(),separators=(',',':'))).replace('__DRAFT__',json.dumps(_order('draft_order.json'))).replace('__DRAFTSET__',json.load(open('/home/claude/fantasy/draft_order.json'))['set']).replace('__WEEK__',WEEK).replace('__DATE__',DATE_LONG)
open('/home/claude/fantasy/draft-room-2027.html','w').write(t)
for f in glob.glob('/home/claude/downloads/draft-room-2027*.html'): os.remove(f)
i=t.index('</style>')+8
out='/home/claude/fantasy/standalone.html'  # local test copy; dated HTML downloads retired (the app is the single version)
open(out,'w',encoding='utf-8').write('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n<style>[hidden]{display:none!important}:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}img{max-width:100%}</style>\n'+t[:i]+'\n</head>\n<body>\n'+t[i:]+'\n</body>\n</html>\n')
print(out)

import subprocess; subprocess.run(['python3','/home/claude/fantasy/build_app.py'])
