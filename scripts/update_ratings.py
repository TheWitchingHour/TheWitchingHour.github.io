import json, datetime, urllib.request, gzip, csv, io

YEAR = datetime.date.today().year
URL = f"https://github.com/nflverse/nflverse-data/releases/download/pbp/play_by_play_{YEAR}.csv.gz"

print(f"Fetching {URL}...")
req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
with urllib.request.urlopen(req, timeout=60) as resp:
    raw = gzip.decompress(resp.read()).decode("utf-8", errors="ignore")

reader = csv.DictReader(io.StringIO(raw))
off_epa, def_epa, games_seen = {}, {}, {}

for row in reader:
    if row.get("season_type") != "REG":
        continue
    epa_s = row.get("epa")
    if not epa_s:
        continue
    try:
        epa = float(epa_s)
    except ValueError:
        continue
    pt = row.get("play_type")
    if pt not in ("pass", "run"):
        continue
    off_t = row.get("posteam")
    def_t = row.get("defteam")
    gid = row.get("game_id")
    if off_t:
        off_epa.setdefault(off_t, []).append(epa)
        games_seen.setdefault(off_t, set()).add(gid)
    if def_t:
        def_epa.setdefault(def_t, []).append(epa)

teams = {}
for t in sorted(off_epa.keys()):
    abbr = "LAR" if t == "LA" else t
    o_vals = off_epa.get(t, [0.0])
    d_vals = def_epa.get(t, [0.0])
    n_games = max(1, len(games_seen.get(t, {1})))
    teams[abbr] = {
        "off_epa": round(sum(o_vals) / len(o_vals), 3),
        "def_epa": round(sum(d_vals) / len(d_vals), 3),
        "pace": round(len(o_vals) / n_games, 1),
    }

out = {
    "updated": datetime.date.today().isoformat(),
    "league_avg_ppg": 22.8,
    "league_avg_plays": 63.0,
    "teams": teams,
}

with open("ratings.json", "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2)

print(f"Updated ratings.json with {len(teams)} teams.")
