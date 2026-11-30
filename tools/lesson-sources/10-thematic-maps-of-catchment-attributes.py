# %% [markdown]
# # Lesson 10: Thematic maps of many catchments
# ## What you will learn
# - Mapping hundreds of gauges coloured by an attribute (the standard figure of large-sample studies like CAMELS-IND)
# - Equal-area projections, so regions are not stretched
# - Classified colours (quantiles, natural breaks) against continuous colours, and when to use each
# - Proportional symbols (size shows catchment area)
# - Small multiples: several maps with the same layout
# - Maps of model errors with a diverging colour map, and maps of groups (clusters)
#
# **Data:** 671 CAMELS (USA) catchments. With CAMELS-IND, change the background to India's states and the projection to an
# Indian one (for example Lambert conformal conic, see the end of this lesson).

# %%
import geopandas as gpd
import mapclassify
states = gpd.read_file(DATA + "maps/usa-states.geojson")
att = pd.read_csv(DATA + "camels-us/camels-us-attributes-671-basins.csv", dtype={"gauge_id": str})
pts = gpd.GeoDataFrame(att, geometry=gpd.points_from_xy(att["gauge_lon"], att["gauge_lat"]), crs=4326)
ALBERS = 5070                     # USA Contiguous Albers Equal Area
states_a, pts_a = states.to_crs(ALBERS), pts.to_crs(ALBERS)

def base_map(ax):
    states_a.plot(ax=ax, color="#f4f4f2", edgecolor="0.65", lw=0.3)
    ax.set_axis_off()

# %% [markdown]
# ## 1. Degrees against an equal-area projection
# In plain longitude–latitude, the northern USA looks too wide. An **equal-area** projection keeps areas true; use it for regional maps.

# %%
fig, axes = plt.subplots(1, 2, figsize=(DOUBLE, 0.32 * DOUBLE), layout="constrained")
states.plot(ax=axes[0], color="#f4f4f2", edgecolor="0.6", lw=0.3); axes[0].set_title("Longitude–latitude (EPSG:4326)", fontweight="normal", fontsize=10)
states_a.plot(ax=axes[1], color="#f4f4f2", edgecolor="0.6", lw=0.3); axes[1].set_title("Albers equal area (EPSG:5070)", fontweight="normal", fontsize=10)
for ax in axes: ax.set_axis_off()
plt.show()

# %% [markdown]
# ## 2. Continuous colours
# A continuous colour bar is honest and simple. Choose `vmin` and `vmax` yourself (round numbers) so maps can be compared.

# %%
fig, ax = plt.subplots(figsize=(ONE_HALF, 0.62 * ONE_HALF), layout="constrained")
base_map(ax)
srt = pts_a.sort_values("baseflow_index")                  # draw high values last, so they are not hidden
sc = ax.scatter(srt.geometry.x, srt.geometry.y, c=srt["baseflow_index"], cmap="viridis", vmin=0, vmax=1, s=14, edgecolor="black", lw=0.2)
fig.colorbar(sc, ax=ax, shrink=0.7, label="Baseflow index (-)")
fk.save(fig, "Figure Baseflow index map")
plt.show()

# %% [markdown]
# ## 3. Classified colours
# Classes make maps easier to read and to describe ("the highest fifth"). How you choose the class limits changes the message:
# - **Quantiles:** the same number of catchments in each class.
# - **Natural breaks (Fisher–Jenks):** limits where the data naturally group.
# - **Equal intervals:** simple, but most points can end up in one class when data are skewed.

# %%
from matplotlib.colors import BoundaryNorm
from cmcrameri import cm as ccm
var = att["p_mean"] * 365.25               # mean annual rainfall (mm)
schemes = {"Quantiles": mapclassify.Quantiles(var, k=5), "Natural breaks": mapclassify.FisherJenks(var, k=5),
           "Equal intervals": mapclassify.EqualInterval(var, k=5)}
fig, axes = plt.subplots(1, 3, figsize=(DOUBLE, 0.3 * DOUBLE), layout="constrained")
for ax, (nm, cl) in zip(axes, schemes.items()):
    bounds = [var.min()] + list(cl.bins)
    cmap = ccm.batlow_r.resampled(5)
    base_map(ax)
    sc = ax.scatter(pts_a.geometry.x, pts_a.geometry.y, c=var, cmap=cmap, norm=BoundaryNorm(bounds, 5), s=6, lw=0)
    cb = fig.colorbar(sc, ax=ax, orientation="horizontal", shrink=0.9, ticks=bounds, format="%.0f", pad=0.02)
    cb.ax.tick_params(labelsize=7, rotation=45); ax.set_title(nm, fontweight="normal", fontsize=10)
fig.supxlabel("Mean annual rainfall (mm)", fontsize=10)
plt.show()

# %% [markdown]
# ## 4. Proportional symbols: size and colour together
# Size shows catchment area, colour shows runoff ratio. Always add a **size legend**.

# %%
area = att["area_gages2"]
size = lambda a: 4 + 120 * np.sqrt(a / area.max())          # area of the symbol grows with catchment area
fig, ax = plt.subplots(figsize=(ONE_HALF, 0.62 * ONE_HALF), layout="constrained")
base_map(ax)
o = pts_a.sort_values("area_gages2", ascending=False)       # big symbols first, small on top
sc = ax.scatter(o.geometry.x, o.geometry.y, s=size(o["area_gages2"]), c=o["runoff_ratio"], cmap="cividis", vmin=0, vmax=1,
                edgecolor="black", lw=0.3, alpha=0.85)
fig.colorbar(sc, ax=ax, shrink=0.6, label="Runoff ratio (-)")
for a in [100, 1000, 10000]:
    ax.scatter([], [], s=size(a), facecolor="none", edgecolor="black", lw=0.6, label=f"{a:,} km²")
ax.legend(title="Catchment area", loc="lower left", fontsize=8, title_fontsize=8, labelspacing=1.1, frameon=False)
plt.show()

# %% [markdown]
# ## 5. Small multiples
# Four attributes, same map, same layout: the reader compares patterns at a glance.

# %%
panels = [("aridity", "Aridity, PET/P (-)", ccm.lajolla, 0, 3), ("frac_snow", "Snow fraction (-)", ccm.devon_r, 0, 0.6),
          ("elev_mean", "Mean elevation (m)", ccm.batlow, 0, 3000), ("high_q_freq", "High flow days per year", ccm.acton_r, 0, 30)]
fig, axes = plt.subplots(2, 2, figsize=(DOUBLE, 0.62 * DOUBLE), layout="constrained")
for ax, (col, lab, cmap, lo, hi) in zip(axes.flat, panels):
    base_map(ax)
    sc = ax.scatter(pts_a.geometry.x, pts_a.geometry.y, c=att[col], cmap=cmap, vmin=lo, vmax=hi, s=7, lw=0)
    fig.colorbar(sc, ax=ax, shrink=0.75, label=lab, extend="max")
fk.panel_labels(axes, y=1.0)
plt.show()

# %% [markdown]
# ## 6. Where does the model go wrong? A map of errors
# A **diverging** colour map centred on zero: blue = model too high, red = model too low (say which in the caption!).
# Here: the cross-validated Random Forest prediction of baseflow index from Lesson 3.

# %%
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import cross_val_predict
feat = ["p_mean", "pet_mean", "aridity", "frac_snow", "elev_mean", "slope_mean", "frac_forest", "soil_depth_pelletier", "geol_permeability"]
ok = att.dropna(subset=feat + ["baseflow_index"]).index
pred = cross_val_predict(RandomForestRegressor(300, min_samples_leaf=3, random_state=0, n_jobs=-1), att.loc[ok, feat], att.loc[ok, "baseflow_index"], cv=10)
err = pd.Series(pred - att.loc[ok, "baseflow_index"].values, index=ok)
p = pts_a.loc[ok].assign(err=err).reindex(err.abs().sort_values().index)
fig, ax = plt.subplots(figsize=(ONE_HALF, 0.62 * ONE_HALF), layout="constrained")
base_map(ax)
sc = ax.scatter(p.geometry.x, p.geometry.y, c=p["err"], cmap=ccm.vik, vmin=-0.3, vmax=0.3, s=14, edgecolor="black", lw=0.2)
fig.colorbar(sc, ax=ax, shrink=0.7, extend="both", label="Predicted − observed baseflow index (-)")
plt.show()

# %% [markdown]
# ## 7. Maps of groups (clusters)
# Categories need **qualitative** colours **and** different marker shapes.

# %%
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
sig = ["q_mean", "runoff_ratio", "baseflow_index", "slope_fdc", "high_q_freq", "low_q_freq"]
okc = att.dropna(subset=sig).index
lab = KMeans(4, n_init=20, random_state=0).fit_predict(StandardScaler().fit_transform(att.loc[okc, sig])) + 1
fig, ax = plt.subplots(figsize=(ONE_HALF, 0.62 * ONE_HALF), layout="constrained")
base_map(ax)
for c, mk in zip(range(1, 5), "osD^"):
    sel = pts_a.loc[okc][lab == c]
    ax.scatter(sel.geometry.x, sel.geometry.y, s=14, marker=mk, color=COLOURS[c - 1], edgecolor="black", lw=0.3, label=f"Group {c} (n = {len(sel)})")
ax.legend(loc="lower left", fontsize=8, title="Hydrological group", title_fontsize=8)
plt.show()

# %% [markdown]
# ## 8. The same for India (CAMELS-IND)
# Replace the background and projection:
# ```python
# india_states = gpd.read_file(DATA + "maps/india-states.geojson")
# INDIA_LCC = "+proj=lcc +lat_1=12 +lat_2=24 +lat_0=0 +lon_0=80 +datum=WGS84 +units=m"   # Lambert conformal conic for India
# states_a = india_states.to_crs(INDIA_LCC)
# pts_a = camels_ind_points.to_crs(INDIA_LCC)      # a GeoDataFrame of your CAMELS-IND gauges with their attributes
# ```
# Everything else in this lesson stays the same.
#
# ## Exercises
# 1. Map the **runoff ratio** with natural-breaks classes and write two sentences describing the pattern.
# 2. Make a 1 × 3 small multiple of observed, predicted and error of baseflow index, with one shared colour bar for the first two.
# 3. Add the 10 worst-predicted catchments as larger black-edged symbols with their gauge IDs.
