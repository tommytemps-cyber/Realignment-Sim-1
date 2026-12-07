"""
Rebuilds index.html from your data folder (run after re-running scripts 07c/14).
Usage:  python build_site.py "C:/Users/tommy/OneDrive/Desktop/CFB Data Folder"
Needs:  pip install pandas
Reads:  team_master.csv, team_value_scores.csv, teams.csv, rivalry_scores.csv,
        conference_history.csv, research/dma_overrides.csv (optional)
Writes: index.html next to this script (from template.html)
"""
import sys, os, json, math
import pandas as pd

folder = sys.argv[1] if len(sys.argv) > 1 else "."
here = os.path.dirname(os.path.abspath(__file__))
P = lambda f: os.path.join(folder, f)

def nz(x, d=None):
    if x is None: return d
    if isinstance(x, float) and math.isnan(x): return d
    return x
def r1(x, d=1):
    x = nz(x)
    if x is None: return None
    try: return round(float(x), d)
    except: return None

m = pd.read_csv(P("team_master.csv"))
v = pd.read_csv(P("team_value_scores.csv"))
tm = pd.read_csv(P("teams.csv"))
t = m.merge(v[["team_id","team_value_score","d1_rank","value_tier","on_field_score","finances_score","brand_score",
               "market_score","recruiting_score","academics_score"]], on="team_id", how="left")
t = t.merge(tm[["team_id","color"]], on="team_id", how="left")
dma = pd.read_csv(P("research/dma_overrides.csv")).set_index("team_id") if os.path.exists(P("research/dma_overrides.csv")) else None

teams = []
for _, r in t.iterrows():
    col = str(r.color).lstrip("#") if isinstance(r.color, str) else ""
    fn = nz(r.finance_note, "")
    if "revenue = expenses" in fn:
        fn = "Reports athletics revenue equal to expenses (EADA balancing), so budget figures show size, not profit."
    d_name, d_rank = (nz(r.dma_name, ""), None)
    if dma is not None and r.team_id in dma.index:
        dr = dma.loc[r.team_id]
        d_name = dr.dma if isinstance(dr.dma, str) else d_name
        d_rank = None if pd.isna(dr.dma_rank) else int(dr.dma_rank)
    teams.append({
        "id": int(r.team_id), "n": r.school, "mc": nz(r.mascot, ""), "ab": nz(r.abbreviation, ""), "sd": r.subdivision,
        "c": nz(r.conference, "Independent"), "ci": nz(r.city, ""), "st": nz(r.state, ""),
        "la": r1(r.latitude, 4), "lo": r1(r.longitude, 4), "v": r1(r.team_value_score),
        "rk": None if pd.isna(r.d1_rank) else int(r.d1_rank), "tr": nz(r.value_tier, ""),
        "of": r1(r.on_field_score), "fi": r1(r.finances_score), "br": r1(r.brand_score), "mk": r1(r.market_score),
        "rc": r1(r.recruiting_score), "ac": r1(r.academics_score), "w": r1(r.win_pct_vs_d1_5yr, 3),
        "srs": r1(r.srs_avg_5yr), "rev": r1(r.avg_dept_revenue, 0), "fr": r1(r.avg_football_revenue, 0),
        "att": r1(r.avg_attendance_5yr, 0), "dma": d_name, "dmr": d_rank, "tvh": r1(r.dma_tv_homes, 0),
        "aau": 1 if str(r.aau_member).upper() == "TRUE" else 0, "r1": nz(r.carnegie_research, ""),
        "en": r1(r.enrollment_total, 0), "pv": r1(r.avg_monthly_views_5yr, 0), "nb": r1(r.national_broadcast_games_5yr, 0),
        "col": "#" + col if len(col) == 6 else "#7a8699", "vn": nz(r.venue_name, ""),
        "cap": r1(r.capacity_final if "capacity_final" in r and not pd.isna(r.capacity_final) else r.venue_capacity, 0),
        "fn": fn})

riv = pd.read_csv(P("rivalry_scores.csv"))
riv = riv[riv.is_rivalry.isin(["yes", "unsure", "unreviewed"])]
tiers = {"Tier 1": 1, "Tier 2": 2, "Tier 3": 3}
rivs = [[int(r.team_a_id), int(r.team_b_id), r1(r.current_value), r1(r.rivalry_score), tiers.get(r.tier, 3),
         nz(r.rivalry_name, ""), nz(r.trophy_name, ""), nz(r.status, ""), r1(r.games_played, 0),
         1 if r.is_rivalry == "yes" else 0] for _, r in riv.iterrows()]

h = pd.read_csv(P("conference_history.csv"))
hist = {}
for Y in [1995, 2004, 2010, 2023]:
    hh = h[(h.start_year <= Y) & ((h.end_year.isna()) | (h.end_year >= Y)) & (h.classification == "FBS")]
    hist[str(Y)] = {str(int(i)): c for i, c in zip(hh.team_id, hh.conference)}

data = json.dumps({"teams": teams, "rivalries": rivs, "history": hist, "asOf": "August 2026", "window": "2021-2025"},
                  separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/")
tpl = open(os.path.join(here, "template.html"), encoding="utf-8").read()
open(os.path.join(here, "index.html"), "w", encoding="utf-8").write(tpl.replace("__DATA__", data))
print(f"index.html rebuilt: {len(teams)} teams, {len(rivs)} rivalries")
