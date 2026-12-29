# Draft Room ’27 — rankings model

This folder backs up everything behind the app: projection code, Jared's manual ranks, badge rules and hand-picked badges, and the page template. The app itself lives in the repo root (GitHub Pages).

## Where things are
- `fantasy/proj.py` — 2027 projection model. **Manual ranks** are the `OVR` (moved up) and `DOWN` (moved down) dictionaries near the bottom: player name → board rank.
- `fantasy/move.py` — list-style rank moves: `python3 move.py "Name=26" "Other Name=30"` (everyone else slides).
- `fantasy/badges.py` — badge rules plus hand-picked lists: `BREAKOUT`, `BUST_ADD`, `VOLATILE_ADD`, `CEILING_ADD`.
- `fantasy/template.html` — the Draft Room page (data placeholders filled at build time).
- `fantasy/top125.py`, `top125.html` — Top 125 list, Player stats page and PDF.
- `fantasy/build_download.py` → page build + app build (`build_app.py`, which copies the latest dated Top 125 PDF into the app as top125.pdf); `push_app.sh` publishes the app and syncs this folder.
- `nfldata/build.py` — turns nflverse CSVs into `raw.json`; `stats25.csv` is the 2025 season baseline.
- `war-room-2027.html` — the NFL mock draft (War Room ’27) source.

## Weekly refresh
1. Clone the repo to `/home/claude/draft-room-27`.
2. `bash /home/claude/draft-room-27/model/weekly_update.sh`
3. `/home/claude/fantasy/push_app.sh "Weekly stats update"`
4. The app is the single published version (Claude pages and dated HTML downloads are retired). Send the dated Top 125 PDF from `/home/claude/downloads` only if asked.


Badges (7): Safety pick, Volume machine, Breakout, High ceiling, Sleeper, Bust?, Volatile. badges.py guarantees every player gets at least one via fallback rules.

Draft order vs Top 125: `fantasy/draft_order.json` is the FROZEN draft board order (set Nov 13, 2026). Weekly updates must never regenerate or edit it. The app's draft (Board tab, pick window, computer drafters) uses it; the Top 125 tab and PDF use the live weekly rank. The two lists are customized separately: `python3 move.py --top "Name=N"` changes only the Top 125 (pins in proj.py), `--draft` changes only the frozen draft board (draft_order.json), `--both` changes both. The user's in-app moves are also separate (Top 125 tab ⇅ = Top 125 only, saved as dr27-topboard; draft-side ⇅ = draft board only, dr27-myboard).

WEEKLY UPDATE RULE (set Nov 16, 2026): weekly stat updates change ONLY the Top 125 "Player stats" page (and the stats columns in the Top 125 PDF).
- Frozen and never touched by weekly runs: `fantasy/draft_order.json` (draft board), `fantasy/top_order.json` (Top 125 rankings), and `fantasy/frozen/` (players, badges, breakouts used everywhere else in the app: draft side, bios, badges, pick window).
- The app gets this week's numbers through __LIVE__ (built from the live players.json/badges.json), used only by the Top 125 stats table.
- Orders change only via `move.py --top|--draft|--both` (when the user asks) or the user's in-app moves.
- The Player stats page has its OWN ranking: top 125 players by live 2026 PPR points per game (4+ games), rebuilt weekly from __LIVE__ rows. It is independent of the Top 125 board and the draft board.
- Trade tab (added Nov 17, 2026): rest-of-2026 trade values built by `trade_data.py` from the live Player stats data, the 2026 schedule (nfldata/sched/games.csv) and injury reports (nfldata/injuries26.csv). 0-100 value = value over a 16-team replacement player x games left, with a light strength-of-schedule nudge (25% of matchup difference, capped at +/-8%). Rebuilt every weekly update along with the Player stats page.
- Trade formula (Nov 18): depth weights 100/80/55/40%, -6 per extra roster spot the receiving side must clear, and the single best player in the deal gets a boost of 1 + 0.1*min(1, lead/20) (up to 1.1x). Ceiling/floor = average of a player's 3 best/worst 2026 games (4+ games). Value styles: Safe/Upside shift ROS PPG 25% toward floor/ceiling (vs/vu in trade_data.py); Balanced = val.
- QB ladder (Nov 18): trade values get a QB discount of 5% for QB1 rising smoothly to 20% by QB15 (qb_disc in trade_data.py), by QB rank within each value style. Trade tab only.
- Manual projections (Nov 18): `PROJ_SET` in proj.py overrides the model's 2027 projected PPR/G (Kenneth Walker III = 20.0; Justin Jefferson and Matthew Golden = 16.5; Bhayshul Tuten = 16.0; Jonah Coleman = 15.5). The frozen players.json carries the same value for the draft side and grades.
- Draft checklist (Nov 18): pick window has a Checklist tab (after Picks) with Jared's 18-item draft plan (Breakout candidate added Nov 18). Items fill in automatically from the team's picks (CK list in template.html: round targets, rookies, late-round rules, handcuff, backup QB, and the NO rules for injury-prone / over 30 with 2 exceptions / injured). Tapping an item overrides it (saved per team in S.ck; cleared with the picks). Player rows in the pick list show green chips for open items a player would check off and red/amber chips for NO-rule conflicts.
- Saved mocks (Nov 18): each saved mock in My mocks has a 📊 Grades button that opens Grades & standings for that save without loading it (openSavedGrades in template.html).
- Custom trade values (Nov 19): ✎ next to a player's name in the Trade tab opens a 1-100 slider with an on/off switch (saved as dr27-tradeovr); while on it replaces the model value in every style.
- Pick window order dropdown (Nov 24): Draft board / Top 125 (saved as dr27-pkord); Top 125 mode shows Top 125 rank with a Board # tag.
- Undo picks (Dec 29): ↶ Undo on the Draft toolbar and in the pick window takes back the most recent pick (yours or CPU), unlimited times, in the order picks were made (S.hist; every pick goes through markPick()). Undo pauses a live draft so the CPU doesn't instantly re-pick; undoing your own pick reopens your pick window. Clear picks resets the history.
- Pick cutoffs (Dec 26): green "Your pick R.PP · No. N" lines on the Board tab List view and in the pick window mark where each of your upcoming picks lands on that list, assuming the picks before it follow the list (taken players skipped; works with position filters). The player right below each line gets a green outline (projected best available). Helpers myCuts()/cutMarker() in template.html.
- Live 2026 stats everywhere (Dec 21): every 2026 games/PPG/total/stat line/target share shown in the app (player cards, Top 125 and draft board PPG + Pos columns, compare view, trade tab, Player stats page) comes from __LIVESTAT__ (live players.json, plus game logs for pool players outside it), counting every game played. Display only: rankings, projections, draft order and badges stay frozen.
- Games played (Dec 21): 2026 games played, PPG, badges and trade values count every game a player took offensive snaps, including games with no stat line (0 points). Before this, those games were skipped and inflated PPG for 61 players. nfldata/build.py (games) and fantasy/badges.py (weekly log via nfldata/game_logs.py).
- Player card weekly chart (Dec 8): every player card's week-by-week chart shows EVERY game: regular season and playoffs (bars labeled WC/DIV/CON/SB), plus games where the player took offensive snaps but had no stats (0.0, from snap counts, 2012+). Past seasons (1999 on) come from fantasy/history.json, built by nfldata/build_history.py (weekly_update.sh reruns it automatically when a season finishes or a new player joins the pool). The current season comes from __LIVEWK__ (nfldata/game_logs.py on stats26.csv + snaps26.csv) and updates every weekly run. Chart summary shows regular-season PPG with playoff PPG listed separately. Everything else on the card (ranks, projections, badges, bio, stats rows) stays frozen; frozen/history.json is the old regular-season-only copy and is no longer used.

