# ECO346 Lab Exam, FA24-BED-029 (N = 29): world change W1, district change D2
# Run from the repository root: python code/lab.py
# pip install geopandas matplotlib mapclassify
import os
from io import BytesIO
from urllib.request import urlopen
import geopandas as gpd
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import mapclassify as mc
from matplotlib.cm import ScalarMappable
from matplotlib.colors import Normalize
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

BASE = os.environ.get("DVTE_DATA", "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/")
N = 29
GRAY = "#c8ccd0"
os.makedirs("figures", exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "svg.fonttype": "none"})


def read_gpkg(name):
    path = BASE + name
    return gpd.read_file(BytesIO(urlopen(path, timeout=60).read()) if path.startswith("http") else path)


# ---------------------------------------------------------------- W1: 2018 beside 2023
world = read_gpkg("geo/world_ne110.gpkg")
solar = pd.read_csv(BASE + "external/owid_energy_solar.csv")
country = pd.read_csv(BASE + "countries.csv").iloc[(N - 1) % 217]
iso = solar.iso_code.fillna("").str.strip()
clean = solar[iso.ne("") & ~iso.str.startswith("OWID_") & solar.solar_share_elec.notna()]

KEYS = ["ISO_A3", "ISO_A3_EH", "ADM0_A3"]
maps = {}
for year in (2018, 2023):
    s = clean.loc[clean.year.eq(year), ["iso_code", "solar_share_elec"]]
    assert not s.iso_code.duplicated().any()
    counts = {key: int(world[key].isin(s.iso_code).sum()) for key in KEYS}
    best = max(KEYS, key=counts.get)
    m = world.merge(s, left_on=best, right_on="iso_code", how="left", validate="many_to_one")
    maps[year] = m[m.ADMIN != "Antarctica"].to_crs(8857)
    value = s.loc[s.iso_code.eq(country.iso3), "solar_share_elec"]
    print(f"W1 {year}: matches {counts}, best {best}, map units with a value {m.solar_share_elec.notna().sum()}, "
          f"mean {m.solar_share_elec.mean():.2f}, max {m.solar_share_elec.max():.2f}, units above 10%: {(m.solar_share_elec > 10).sum()}")
    print(f"W1 {year}: {country.country} =", float(value.iloc[0]) if len(value) else "no value")

# One set of limits for both maps: the 2023 limits from Assignment 3
top = float(clean.loc[clean.year.eq(2023), "solar_share_elec"].max())
norm = Normalize(0, top)
print(f"W1 shared color limits: 0 to {top:.2f}")
fig, axes = plt.subplots(1, 2, figsize=(17, 6))
for ax, year in zip(axes, (2018, 2023)):
    maps[year].plot("solar_share_elec", ax=ax, cmap="viridis", norm=norm, linewidth=.24, edgecolor="#b0b0b0",
                    missing_kwds={"color": GRAY, "edgecolor": "#b0b0b0", "linewidth": .24})
    ax.set_axis_off()
    ax.set_title(str(year), fontsize=13, fontweight="bold")
fig.suptitle("Solar share of electricity (%), 2018 and 2023, same color scale", fontsize=16, fontweight="bold")
fig.subplots_adjust(left=.02, right=.98, top=.88, bottom=.2, wspace=.03)
fig.colorbar(ScalarMappable(norm=norm, cmap="viridis"), cax=fig.add_axes([.3, .14, .4, .03]),
             orientation="horizontal", label="Solar share of electricity (%)")
fig.legend(handles=[Patch(fc=GRAY, label="No data")], loc="center", bbox_to_anchor=(.77, .155), frameon=False)
fig.text(.5, .01, "Source: Our World in Data energy data. Projection: Equal Earth (EPSG:8857). Antarctica not shown.", ha="center", fontsize=9)
fig.savefig("figures/w1_solar_2018_2023.svg", bbox_inches="tight")
plt.close(fig)

# ---------------------------------------------------------------- D2: seven classes beside five
MIN_N = 50
COLORS = {5: ["#ffffb2", "#fecc5c", "#fd8d3c", "#f03b20", "#bd0026"],  # Assignment 4 palette
          7: ["#ffffb2", "#fed976", "#feb24c", "#fd8d3c", "#fc4e2a", "#e31a1c", "#b10026"]}
hh = pd.read_csv(BASE + "pslm_hh_subset.csv", usecols=["dist_code", "hhweight", "fies_raw"])
focus = pd.read_csv(BASE + "geo/pslm2019_district_codes.csv").iloc[(N - 1) % 126]
gmap = read_gpkg("geo/pak_districts_pslm2019.gpkg").to_crs(32642)
ok = hh.dropna(subset=["fies_raw"]).copy()
ok["wy"] = ok.hhweight * (ok.fies_raw >= 4)
s = ok.groupby("dist_code")[["hhweight", "wy"]].sum()
d = pd.DataFrame({"share": 100 * s.wy / s.hhweight, "n": hh.groupby("dist_code").size()})
g = gmap.merge(d, left_on="dist_code", right_index=True, how="left")
v, ns = g[g.share.notna()].copy(), g[g.share.isna()]
print("D2 districts with a share:", len(v), "| not surveyed:", len(ns), "| fewer than 50 households:", int((v.n < MIN_N).sum()))

fig, axes = plt.subplots(1, 2, figsize=(16, 8.5))
for ax, kk in zip(axes, (5, 7)):
    c = mc.FisherJenks(v.share, k=kk)
    v[f"class_{kk}"] = c.yb + 1
    f = v[v.dist_code == focus.dist_code].iloc[0]
    print(f"D2 {kk} classes: min {v.share.min():.2f}, upper breaks {[round(float(b), 2) for b in c.bins]}, "
          f"counts {c.counts.tolist()}, {f.district} {f.share:.2f}% in class {f[f'class_{kk}']}")
    cols = COLORS[kk]
    ns.plot(ax=ax, color="#bdbdbd", edgecolor="white", linewidth=.4)
    v.plot(ax=ax, color=[cols[i - 1] for i in v[f"class_{kk}"]], edgecolor="#666666", linewidth=.3)
    p = v[v.n < MIN_N].representative_point()
    ax.scatter(p.x, p.y, s=16, c="black", edgecolors="white", linewidths=.5, zorder=5)
    b = [v.share.min(), *c.bins]
    h = [Patch(fc=cols[i], ec="#666666", label=f"{i + 1}: {b[i]:.1f} to {b[i + 1]:.1f}%") for i in range(kk)]
    h += [Patch(fc="#bdbdbd", label="Not surveyed"),
          Line2D([], [], marker="o", ls="", c="black", ms=5, label="Fewer than 50 households")]
    ax.legend(handles=h, title="Food-insecure households (%)", loc="lower right", fontsize=8, title_fontsize=8, frameon=False)
    ax.set_axis_off()
    ax.set_title(f"{'Five' if kk == 5 else 'Seven'} Fisher-Jenks classes", fontweight="bold")
fig.suptitle("Food-insecure households (%), districts of Pakistan, PSLM 2019-20", fontsize=15, fontweight="bold")
fig.subplots_adjust(left=.02, right=.98, top=.9, bottom=.07, wspace=.02)
fig.text(.5, .02, "Source: PSLM 2019-20, weighted by hhweight. Projection: UTM zone 42N (EPSG:32642).", ha="center", fontsize=9)
fig.savefig("figures/d2_five_seven_classes.svg", bbox_inches="tight")
v[["dist_code", "district", "province", "share", "n", "class_5", "class_7"]].round(2).to_csv("figures/d2_district_classes.csv", index=False)
