"""Mobile broadband performance in Nigeria, Q3 2024 vs Q3 2025 vs Q3 2026.
Data: Speedtest by Ookla open data (CC BY-NC-SA 4.0). Boundaries: geoBoundaries."""
from pathlib import Path
import geopandas as gpd
import matplotlib.pyplot as plt
import pandas as pd
import requests

YEARS = [2024, 2025, 2026]
MIN_TESTS = 100  # states below this are flagged as low confidence
METRICS = ["download_mbps", "upload_mbps", "latency_ms"]
OUT = Path("results")
OUT.mkdir(exist_ok=True)

# Step 1: state boundaries (downloaded once)
if not Path("nga_states.geojson").exists():
    info = requests.get("https://www.geoboundaries.org/api/current/gbOpen/NGA/ADM1/", timeout=60).json()
    Path("nga_states.geojson").write_bytes(requests.get(info["gjDownloadURL"], timeout=300).content)
states = gpd.read_file("nga_states.geojson")[["shapeName", "geometry"]].rename(columns={"shapeName": "state"})

# Step 2: load each year, keep Nigerian tiles, attach the state
def load(year):
    path = f"{year}-07-01_performance_mobile_tiles.zip"
    t = gpd.read_file(path, bbox=tuple(states.total_bounds))
    t = t[(t.tests > 0) & (t.avg_d_kbps > 0)].copy()
    t["geometry"] = gpd.points_from_xy(t.geometry.bounds[["minx", "maxx"]].mean(axis=1),
                                       t.geometry.bounds[["miny", "maxy"]].mean(axis=1), crs=t.crs)
    t = gpd.sjoin(t.to_crs(states.crs), states, predicate="within")  # tile centre inside a state
    t["download_mbps"] = t.avg_d_kbps / 1000
    t["upload_mbps"] = t.avg_u_kbps / 1000
    t["latency_ms"] = t.avg_lat_ms
    t["year"] = year
    print(f"{year}: {len(t):,} tiles, {t.tests.sum():,} tests")
    return pd.DataFrame(t[["quadkey", "state", "year", "tests", *METRICS]])

data = pd.concat([load(y) for y in YEARS], ignore_index=True)

# Step 3: averages weighted by number of tests
def summarise(df, by):
    weighted = df[METRICS].multiply(df.tests, axis=0)
    g = pd.concat([df[by + ["tests"]], weighted], axis=1).groupby(by).sum()
    g[METRICS] = g[METRICS].div(g.tests, axis=0)
    g["tiles"] = df.groupby(by).size()
    return g.round(2)

national = summarise(data, ["year"])
by_state = summarise(data, ["state", "year"])
national.to_csv(OUT / "national.csv")
by_state.to_csv(OUT / "by_state.csv")
print("\nNATIONAL\n", national)

# Step 4: fair check using only tiles measured in all three years
counts = data.groupby("quadkey").year.nunique()
same = data[data.quadkey.isin(counts[counts == len(YEARS)].index)]
if len(same):
    summarise(same, ["year"]).to_csv(OUT / "national_same_tiles.csv")
    print(f"\nSAME TILES ONLY\n", summarise(same, ["year"]))

# Step 5: change per state, 2024 to 2026
wide = by_state[["download_mbps", "tests"]].unstack("year")
change = pd.DataFrame({f"download_{y}": wide[("download_mbps", y)] for y in YEARS})
change["change_pct"] = ((change.download_2026 / change.download_2024 - 1) * 100).round(1)
change["min_tests"] = wide["tests"].reindex(columns=YEARS).fillna(0).min(axis=1)
change["low_confidence"] = change.min_tests < MIN_TESTS
change = change.sort_values("download_2026")
change.to_csv(OUT / "state_change.csv")
reliable = change[~change.low_confidence]
print("\nSLOWEST 5 (2026)\n", reliable.head(5))
print("\nFASTEST 5 (2026)\n", reliable.tail(5))

# Step 6: charts and maps (each chart gets its own figure)
plt.close("all")
labels = {"download_mbps": "Download (Mbps)", "upload_mbps": "Upload (Mbps)", "latency_ms": "Latency (ms)"}
fig, axes = plt.subplots(1, 3, figsize=(13, 4))
for ax, metric in zip(axes, METRICS):
    national[metric].plot.bar(ax=ax, title=labels[metric], rot=0)
    ax.set_xlabel("Q3 of year")
fig.tight_layout()
fig.savefig(OUT / "national_trend.png", dpi=200)

fig, ax = plt.subplots(figsize=(9, 10))
change.download_2026.plot.barh(ax=ax, title="Mobile download by state, Q3 2026")
ax.set_xlabel("Mbps")
ax.set_ylabel("")
fig.tight_layout()
fig.savefig(OUT / "state_ranking.png", dpi=200)

m = states.merge(change.reset_index(), on="state", how="left")
vmax = m[[f"download_{y}" for y in YEARS]].max().max()
fig, axes = plt.subplots(1, 3, figsize=(16, 5))
for ax, y in zip(axes, YEARS):
    m.plot(column=f"download_{y}", ax=ax, vmin=0, vmax=vmax, legend=True,
           edgecolor="black", linewidth=0.3, missing_kwds={"color": "lightgrey"})
    ax.set_title(f"Download Mbps, Q3 {y}")
    ax.axis("off")
fig.tight_layout()
fig.savefig(OUT / "maps.png", dpi=200)
print("\nDone. See the 'results' folder.")
