# %% [markdown]
# # Lesson 3: Relationships – scatter plots, regression and model evaluation
# ## What you will learn
# - The observed-against-predicted plot with a 1:1 line and scores (the core figure of every regionalisation paper)
# - A regression line with its 95 % confidence band
# - Showing thousands of points without a blob: transparency and hexbin density plots
# - A Budyko plot coloured by a third variable, with a colour bar
# - An annotated correlation matrix (heat map)
#
# **Data:** attributes and flow signatures of 671 CAMELS catchments.

# %%
from scipy import stats
att = pd.read_csv(DATA + "camels-us/camels-us-attributes-671-basins.csv", dtype={"gauge_id": str})
nice = {"p_mean": "Mean rainfall", "pet_mean": "Mean PET", "aridity": "Aridity", "frac_snow": "Snow fraction",
        "elev_mean": "Elevation", "slope_mean": "Slope", "frac_forest": "Forest fraction", "soil_depth_pelletier": "Soil depth",
        "geol_permeability": "Permeability", "runoff_ratio": "Runoff ratio", "baseflow_index": "Baseflow index", "q_mean": "Mean flow"}
att = att.rename(columns=nice)
print(len(att), "catchments")

# %% [markdown]
# ## 1. Observed against predicted
# We predict the **baseflow index** from catchment attributes with a Random Forest (cross-validated, so each catchment is predicted
# by a model that never saw it). Then we plot what every reviewer wants to see:
# - **square** axes with **equal limits**
# - a dashed **1:1 line**
# - the **scores** (R², NSE or KGE, RMSE, number of catchments) in a corner

# %%
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import cross_val_predict
feat = ["Mean rainfall", "Mean PET", "Aridity", "Snow fraction", "Elevation", "Slope", "Forest fraction", "Soil depth", "Permeability"]
d = att.dropna(subset=feat + ["Baseflow index"])
pred = cross_val_predict(RandomForestRegressor(300, min_samples_leaf=3, random_state=0, n_jobs=-1), d[feat], d["Baseflow index"], cv=10)
obs = d["Baseflow index"].values

def scores(o, p):
    nse = 1 - np.sum((p - o) ** 2) / np.sum((o - o.mean()) ** 2)
    r = np.corrcoef(o, p)[0, 1]
    kge = 1 - np.sqrt((r - 1) ** 2 + (p.std() / o.std() - 1) ** 2 + (p.mean() / o.mean() - 1) ** 2)
    rmse = np.sqrt(np.mean((p - o) ** 2))
    return nse, kge, rmse

nse, kge, rmse = scores(obs, pred)
fig, ax = plt.subplots(figsize=(SINGLE, SINGLE), layout="constrained")
ax.scatter(obs, pred, s=10, alpha=0.6, color=COLOURS[0], edgecolor="none")
fk.one_to_one(ax, obs, pred)
ax.set_xlabel("Observed baseflow index (-)"); ax.set_ylabel("Predicted baseflow index (-)")
ax.text(0.04, 0.96, f"NSE = {nse:.2f}\nKGE = {kge:.2f}\nRMSE = {rmse:.3f}\nn = {len(obs)}", transform=ax.transAxes, va="top", fontsize=9,
        bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="0.7", lw=0.6))
fk.save(fig, "Figure Observed and predicted baseflow index")
plt.show()

# %% [markdown]
# ## 2. Regression line with a 95 % confidence band
# A straight-line fit is only half the story; the band shows how sure we are about the line.
# For a simple linear fit, the band is: ŷ ± t · s · √(1/n + (x − x̄)² / Σ(x − x̄)²).

# %%
x, y = att["Aridity"].values, att["Runoff ratio"].values
ok = np.isfinite(x) & np.isfinite(y); x, y = np.log10(x[ok]), y[ok]
res = stats.linregress(x, y)
xs = np.linspace(x.min(), x.max(), 100)
n = len(x); s = np.sqrt(np.sum((y - (res.intercept + res.slope * x)) ** 2) / (n - 2))
band = stats.t.ppf(0.975, n - 2) * s * np.sqrt(1 / n + (xs - x.mean()) ** 2 / np.sum((x - x.mean()) ** 2))
fig, ax = plt.subplots(figsize=(SINGLE, 0.85 * SINGLE), layout="constrained")
ax.scatter(10 ** x, y, s=8, alpha=0.5, color="0.4", edgecolor="none", label="Catchments")
ax.plot(10 ** xs, res.intercept + res.slope * xs, color=COLOURS[3], lw=1.5, label="Linear fit (on log aridity)")
ax.fill_between(10 ** xs, res.intercept + res.slope * xs - band, res.intercept + res.slope * xs + band, color=COLOURS[3], alpha=0.25, lw=0, label="95% confidence band")
ax.set_xscale("log"); fk.log_labels(ax, "x"); ax.set_xlabel("Aridity index, PET/P (-)"); ax.set_ylabel("Runoff ratio (-)")
ax.text(0.97, 0.96, f"$R^2$ = {res.rvalue**2:.2f}, p < 0.001", transform=ax.transAxes, ha="right", va="top", fontsize=9)
ax.legend(loc="lower left", fontsize=8)
plt.show()

# %% [markdown]
# **Note:** the confidence band is for the **line**. The spread of individual catchments (the prediction band) is much wider.
#
# ## 3. Too many points? Use a density plot
# With thousands of points (for example all daily values), a scatter becomes a black blob. A **hexbin** counts points per hexagon.

# %%
daily = pd.concat([pd.read_csv(DATA + f"camels-us/basin-{g}.csv", index_col="Date", parse_dates=True).loc["2000":"2002"]
                   for g in ["01022500", "01547700", "02064000", "03015500"]]).dropna(subset=["Flow"])
daily["Rain 7 days"] = daily["Rain"].rolling(7).sum()
dd = daily.dropna()
fig, axes = plt.subplots(1, 2, figsize=(DOUBLE, 0.45 * DOUBLE), sharey=True, layout="constrained")
axes[0].scatter(dd["Rain 7 days"], dd["Flow"], s=4, color="black")
axes[0].set_title("Plain scatter: a blob", fontweight="normal", fontsize=10)
hb = axes[1].hexbin(dd["Rain 7 days"], dd["Flow"], gridsize=35, yscale="log", bins="log", cmap="viridis", mincnt=1)
axes[1].set_title("Hexbin: density is visible", fontweight="normal", fontsize=10)
axes[0].set_yscale("log")
for ax in axes:
    ax.set_xlabel("7-day rainfall (mm)"); fk.log_labels(ax, "y")
axes[0].set_ylabel("Daily flow (mm/day)")
fig.colorbar(hb, ax=axes[1], label="Number of days")
fk.panel_labels(axes, y=0.97, color="black", bbox=dict(fc="white", ec="none", pad=1))
plt.show()

# %% [markdown]
# ## 4. Budyko plot with a third variable as colour
# Colour each catchment by its snow fraction. A **colour bar with a title and units** is essential.

# %%
ai = np.linspace(0.01, 5, 300)
fig, ax = plt.subplots(figsize=(SINGLE, 0.9 * SINGLE), layout="constrained")
sc = ax.scatter(att["Aridity"], 1 - att["Runoff ratio"], c=att["Snow fraction"], cmap="cividis", s=10, edgecolor="none", vmin=0, vmax=0.6)
ax.plot(ai, 1 + ai - (1 + ai ** 2.6) ** (1 / 2.6), color="black", lw=1.2, label="Fu curve (w = 2.6)")
ax.plot([0, 1, 5], [0, 1, 1], color="grey", ls=":", lw=1, label="Energy and water limits")
ax.set_xlim(0, 3); ax.set_ylim(0, 1.1)
ax.set_xlabel("Aridity index, PET/P (-)"); ax.set_ylabel("Evaporative index, ET/P (-)")
cb = fig.colorbar(sc, ax=ax, extend="max", shrink=0.9)
cb.set_label("Snow fraction (-)")
ax.legend(loc="lower right", fontsize=8)
plt.show()

# %% [markdown]
# ## 5. Correlation matrix
# Show only the lower triangle (the upper one repeats it), use a **diverging** colour map centred on 0, and write the values.

# %%
import seaborn as sns
cols = ["Mean rainfall", "Aridity", "Snow fraction", "Elevation", "Slope", "Forest fraction", "Soil depth", "Runoff ratio", "Baseflow index"]
corr = att[cols].corr(method="spearman")
mask = np.triu(np.ones_like(corr, dtype=bool))
fig, ax = plt.subplots(figsize=(ONE_HALF, 0.8 * ONE_HALF), layout="constrained")
sns.heatmap(corr, mask=mask, cmap="RdBu_r", vmin=-1, vmax=1, center=0, annot=True, fmt=".2f", annot_kws={"size": 8},
            square=True, linewidths=0.5, cbar_kws={"label": "Spearman correlation (-)", "shrink": 0.8}, ax=ax)
ax.tick_params(axis="both", length=0)
plt.show()

# %% [markdown]
# ## 6. Label the interesting points (and only those)
# Labelling every point makes a mess. Label the few that the text talks about, for example the largest errors.

# %%
err = pred - obs
worst = np.argsort(np.abs(err))[-4:]
fig, ax = plt.subplots(figsize=(SINGLE, SINGLE), layout="constrained")
ax.scatter(obs, pred, s=8, color="0.6", edgecolor="none")
ax.scatter(obs[worst], pred[worst], s=25, color=COLOURS[3], edgecolor="black", lw=0.5, zorder=3)
for k, i in enumerate(worst[np.argsort(pred[worst])]):          # stagger the labels so they never overlap
    ax.annotate(f"Gauge {d['gauge_id'].iloc[i]}", (obs[i], pred[i]), xytext=(0.62, 0.08 + 0.07 * k), textcoords="axes fraction",
                fontsize=8, arrowprops=dict(arrowstyle="-", lw=0.6, color="0.3"))
fk.one_to_one(ax, obs, pred)
ax.set_xlabel("Observed baseflow index (-)"); ax.set_ylabel("Predicted baseflow index (-)")
plt.show()

# %% [markdown]
# ## Exercises
# 1. Make the observed-against-predicted plot for **runoff ratio**, and colour the points by aridity with a colour bar.
# 2. Add a **prediction band** (replace `1/n` by `1 + 1/n` in the formula) to Section 2 and compare its width with the confidence band.
# 3. Redo the correlation matrix with Pearson correlation. Which pairs change most? Why can Spearman be safer for hydrological data?
