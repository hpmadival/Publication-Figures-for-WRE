# %% [markdown]
# # Lesson 4: Special plots used in hydrology papers
# ## What you will learn
# - The recession plot (−dQ/dt against Q) with binned medians and a fitted power law, as used in recession and regionalisation studies
# - A Gumbel probability plot with return periods on a second axis and a bootstrap confidence band
# - A trend figure with Sen's slope and the Mann–Kendall result
# - A year-by-day heat map of daily flow (a "raster hydrograph")
# - A Taylor diagram to compare several models in one picture
# - A polar plot of the monthly flow regime

# %%
from scipy import stats
from matplotlib.ticker import FuncFormatter
fv = pd.read_csv(DATA + "camels-us/basin-02064000.csv", index_col="Date", parse_dates=True).loc["2000":"2002"]
mn = pd.read_csv(DATA + "camels-us/basin-01022500.csv", index_col="Date", parse_dates=True).loc["2000":"2002"]
k = pd.read_csv(DATA + "knmi-debilt/debilt-rain-evaporation-1980-2020.csv", index_col="Date", parse_dates=True).loc[:"2019"]

# %% [markdown]
# ## 1. Recession plot
# Steps (Brutsaert and Nieber, 1977): keep days when flow falls for at least 5 days in a row, drop the first 2 days,
# then plot −dQ/dt = Q(t) − Q(t+1) against Q = mean of the two days, on log–log axes.
# Thousands of noisy points hide the pattern, so we also show the **median in each flow bin** and fit −dQ/dt = a·Qᵇ.

# %%
def recession_points(q, min_len=5, skip=2):
    v = q.values; X, Y = [], []; i = 0
    while i < len(v) - 1:
        if v[i] > 0 and v[i + 1] > 0 and v[i + 1] < v[i]:
            j = i + 1
            while j + 1 < len(v) and v[j + 1] > 0 and v[j + 1] < v[j]:
                j += 1
            if j - (i + skip) + 1 >= min_len:
                for t in range(i + skip, j):
                    X.append((v[t] + v[t + 1]) / 2); Y.append(v[t] - v[t + 1])
            i = j
        else:
            i += 1
    return np.array(X), np.array(Y)

X, Y = recession_points(mn["Flow"].dropna())
edges = np.logspace(np.log10(X.min()), np.log10(X.max()), 15)
idx = np.digitize(X, edges)
bx = np.array([np.median(X[idx == i]) for i in range(1, len(edges)) if (idx == i).sum() >= 5])
by = np.array([np.median(Y[idx == i]) for i in range(1, len(edges)) if (idx == i).sum() >= 5])
b, loga = np.polyfit(np.log10(bx), np.log10(by), 1); a = 10 ** loga
r2 = np.corrcoef(np.log10(bx), np.log10(by))[0, 1] ** 2

fig, ax = plt.subplots(figsize=(SINGLE, 0.95 * SINGLE), layout="constrained")
ax.loglog(X, Y, "o", ms=2.5, color="0.6", alpha=0.6, mec="none", label="Recession days")
ax.loglog(bx, by, "s", ms=5, color="black", label="Binned medians")
xx = np.logspace(np.log10(X.min()), np.log10(X.max()), 50)
ax.loglog(xx, a * xx ** b, color=COLOURS[3], lw=1.6, label="Power-law fit")
ax.text(0.04, 0.96, f"$-dQ/dt = {a:.3f}\\,Q^{{{b:.2f}}}$\n$R^2$ = {r2:.2f}", transform=ax.transAxes, va="top", fontsize=9,
        bbox=dict(fc="white", ec="0.7", lw=0.6, boxstyle="round,pad=0.3"))
fmt = FuncFormatter(lambda v, _: f"{v:g}")
ax.xaxis.set_major_formatter(fmt); ax.yaxis.set_major_formatter(fmt)
ax.set_xlabel("Streamflow, Q (mm/day)"); ax.set_ylabel("Recession rate, −dQ/dt (mm/day²)")
ax.legend(loc="lower right", fontsize=8)
plt.show()

# %% [markdown]
# ## 2. Gumbel probability plot with a confidence band
# The x-axis is the Gumbel reduced variate (where Gumbel is a straight line); the **top axis** shows return periods,
# which readers understand. The band comes from a **bootstrap**: refit the distribution to 1000 resampled series.

# %%
ams = k["Rain"].resample("YS").max().values
srt = np.sort(ams)[::-1]; n = len(srt); T_emp = (n + 1) / np.arange(1, n + 1)
yv = lambda T: -np.log(-np.log(1 - 1 / T))
T = np.logspace(np.log10(1.05), np.log10(200), 100)
loc, scale = stats.gumbel_r.fit(ams)
rng = np.random.default_rng(1)
boot = np.array([stats.gumbel_r.ppf(1 - 1 / T, *stats.gumbel_r.fit(rng.choice(ams, n))) for _ in range(1000)])
lo, hi = np.percentile(boot, [2.5, 97.5], axis=0)

fig, ax = plt.subplots(figsize=(SINGLE, 0.95 * SINGLE), layout="constrained")
ax.fill_between(yv(T), lo, hi, color=COLOURS[0], alpha=0.2, lw=0, label="95% bootstrap band")
ax.plot(yv(T), stats.gumbel_r.ppf(1 - 1 / T, loc, scale), color=COLOURS[0], lw=1.5, label="Gumbel fit")
ax.plot(yv(T_emp), srt, "o", ms=4, mfc="white", mec="black", label="Observed (Weibull)")
top = ax.secondary_xaxis("top", functions=(lambda v: v, lambda v: v))
Tt = np.array([2, 5, 10, 25, 50, 100])
top.set_xticks(yv(Tt), [str(t) for t in Tt]); top.set_xlabel("Return period (years)")
ax.set_xlabel("Gumbel reduced variate (-)"); ax.set_ylabel("Annual maximum daily rainfall (mm)")
ax.legend(loc="upper left", fontsize=8)
plt.show()

# %% [markdown]
# ## 3. Trend figure with Mann–Kendall and Sen's slope

# %%
ann = k[["Rain", "Evaporation"]].resample("YS").sum(); ann.index = ann.index.year

def mk_sen(x):
    x = np.asarray(x); n = len(x)
    S = sum(np.sign(x[j] - x[i]) for i in range(n - 1) for j in range(i + 1, n))
    Z = (S - np.sign(S)) / np.sqrt(n * (n - 1) * (2 * n + 5) / 18)
    p = 2 * (1 - stats.norm.cdf(abs(Z)))
    slope = np.median([(x[j] - x[i]) / (j - i) for i in range(n - 1) for j in range(i + 1, n)])
    return p, slope

fig, axes = plt.subplots(2, 1, figsize=(SINGLE, 1.1 * SINGLE), sharex=True, layout="constrained")
for ax, col, c in zip(axes, ["Rain", "Evaporation"], [COLOURS[0], COLOURS[3]]):
    yv_ = ann[col]; p, sl = mk_sen(yv_)
    ax.plot(ann.index, yv_, "-o", ms=3, lw=0.8, color=c)
    mid = np.median(yv_) - sl * np.median(ann.index)
    ax.plot(ann.index, mid + sl * ann.index, "--", color="black", lw=1)
    stars = "***" if p < 0.001 else "**" if p < 0.01 else "*" if p < 0.05 else "(not significant)"
    ax.text(0.13, 0.95, f"Sen's slope {sl:+.1f} mm/year {stars}", transform=ax.transAxes, va="top", fontsize=9)
    ax.set_ylabel(f"{col} (mm/year)", fontsize=10)
    ax.set_ylim(yv_.min() * 0.95, yv_.max() + 0.3 * (yv_.max() - yv_.min()))
axes[1].set_xlabel("Year")
fk.panel_labels(axes)
plt.show()

# %% [markdown]
# Stars are a common shorthand: \* p < 0.05, \*\* p < 0.01, \*\*\* p < 0.001. Explain them in the caption.
#
# ## 4. Raster hydrograph: every day of every year
# Rows are years, columns are days of the year, colour is flow. Seasonal patterns and unusual years jump out.
# This works best with long records (try it with 20+ years of CAMELS-IND data).

# %%
r = k["Rain"].rolling(15, center=True).mean().to_frame("v")
r["year"] = r.index.year; r["doy"] = r.index.dayofyear
grid = r[r["doy"] <= 365].pivot_table(index="year", columns="doy", values="v")
fig, ax = plt.subplots(figsize=(ONE_HALF, 0.6 * ONE_HALF), layout="constrained")
im = ax.pcolormesh(grid.columns, grid.index, grid.values, cmap="YlGnBu", shading="nearest")
ax.set_xticks([1, 32, 60, 91, 121, 152, 182, 213, 244, 274, 305, 335], list("JFMAMJJASOND"))
ax.set_xlabel("Month"); ax.set_ylabel("Year"); ax.invert_yaxis()
fig.colorbar(im, ax=ax, label="15-day mean rainfall (mm/day)")
plt.show()

# %% [markdown]
# ## 5. Taylor diagram: many models in one figure
# A Taylor diagram shows three scores at once for each model: **correlation** (angle), **standard deviation** (distance from the
# origin) and the **centred RMS error** (distance from the "Observed" point). The closest point to "Observed" is the best model.
#
# Here the "models" are simple ones we can make quickly (a smoothed copy, a shifted copy and so on), just to show the diagram.

# %%
obs = fv["Flow"].values
models = {"Smoothed, 3 days": fv["Flow"].rolling(3, min_periods=1).mean().values,
          "Smoothed, 10 days": fv["Flow"].rolling(10, min_periods=1).mean().values,
          "One day late": fv["Flow"].shift(1).bfill().values,
          "Seasonal mean": fv.groupby(fv.index.month)["Flow"].transform("mean").values}

def taylor(ax_fig, obs, models, max_sd=1.6):
    sd_o = obs.std()
    ax = ax_fig.add_subplot(111, projection="polar")
    ax.set_thetalim(0, np.pi / 2); ax.set_rlim(0, max_sd)
    rlocs = np.array([0, 0.2, 0.4, 0.6, 0.7, 0.8, 0.9, 0.95, 0.99, 1])
    ax.set_thetagrids(np.degrees(np.arccos(rlocs)), [f"{v:g}" for v in rlocs])
    ax.text(np.radians(45), max_sd * 1.12, "Correlation", rotation=-45, ha="center", va="center")
    ax.set_ylabel("Normalised standard deviation (-)", labelpad=22)
    th = np.linspace(0, np.pi / 2, 100)
    for rms in [0.25, 0.5, 0.75, 1.0]:                                 # centred RMS error circles around the observed point
        phi = np.linspace(0, np.pi, 200)
        x, y = 1 + rms * np.cos(phi), rms * np.sin(phi)               # a circle of radius rms around (1, 0)
        keep = x >= 0
        ax.plot(np.arctan2(y, x)[keep], np.hypot(x, y)[keep], color="0.7", lw=0.6, ls="--")
    ax.plot(th, np.ones_like(th), color="black", lw=0.8, ls=":")
    ax.plot(0, 1, "*", ms=12, color="black", label="Observed", clip_on=False)
    for (name, m), mk, c in zip(models.items(), "osD^v", COLOURS):
        r = np.corrcoef(obs, m)[0, 1]
        ax.plot(np.arccos(r), m.std() / sd_o, mk, ms=7, color=c, mec="black", mew=0.5, label=name)
    return ax

fig = plt.figure(figsize=(SINGLE * 1.2, SINGLE * 1.15), layout="constrained")
ax = taylor(fig, obs, models)
fig.legend(loc="outside lower center", ncols=2, fontsize=8)
plt.show()

# %% [markdown]
# ## 6. Polar plot of the flow regime
# Months around a circle make the yearly cycle visible: here the April snowmelt peak in Maine against the winter peak in Virginia.

# %%
theta = np.linspace(0, 2 * np.pi, 12, endpoint=False)
fig, ax = plt.subplots(figsize=(SINGLE, SINGLE), subplot_kw=dict(projection="polar"), layout="constrained")
for d, nm, c, ls in [(mn, "Narraguagus, Maine", COLOURS[0], "-"), (fv, "Falling River, Virginia", COLOURS[3], "--")]:
    m = d["Flow"].groupby(d.index.month).mean().values
    ax.plot(np.append(theta, theta[0]), np.append(m, m[0]), ls=ls, color=c, lw=1.6, marker="o", ms=3, label=nm)
ax.set_theta_zero_location("N"); ax.set_theta_direction(-1)
ax.set_xticks(theta, ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])
ax.set_rlabel_position(100); ax.tick_params(axis="y", labelsize=8)
fig.legend(loc="outside lower center", fontsize=8, title="Mean monthly flow (mm/day)", title_fontsize=8)
plt.show()

# %% [markdown]
# ## Exercises
# 1. Make the recession plot for all four catchments in a 2 × 2 grid with the **same axis limits**, so slopes can be compared.
# 2. Add a GEV fit (`stats.genextreme`) to the Gumbel plot as a dashed line.
# 3. Make the raster hydrograph for daily **evaporation**. Which months show the largest change over 40 years?
