# %% [markdown]
# # Lesson 2: Distributions and comparisons
# ## What you will learn
# - Histograms and density curves that compare groups fairly
# - Box plots and violin plots with the number of values shown
# - Flow duration curves for several catchments, with Q95 and Q5 marked
# - Empirical cumulative distribution (ECDF) plots
# - Bar charts with error bars, and when NOT to use a bar chart

# %%
import seaborn as sns
names = {"01022500": "Narraguagus", "01547700": "Marsh Creek", "02064000": "Falling River", "03015500": "Brokenstraw"}
frames = []
for gid, nm in names.items():
    d = pd.read_csv(DATA + f"camels-us/basin-{gid}.csv", index_col="Date", parse_dates=True).loc["2000":"2002"]
    d["Catchment"] = nm
    frames.append(d)
allq = pd.concat(frames).dropna(subset=["Flow"])
allq["Month"] = allq.index.month
allq.groupby("Catchment")[["Rain", "Flow"]].describe().round(2).iloc[:, :6]

# %% [markdown]
# ## 1. Histograms: use the same bins and a density scale
# Daily rainfall is very skewed (many dry days). Compare **wet days only** and use **the same bins** for every group,
# otherwise the shapes cannot be compared. `density=True` makes groups of different size comparable.

# %%
wet = allq[allq["Rain"] >= 1]
bins = np.arange(1, 61, 2)
fig, ax = plt.subplots(figsize=(SINGLE, 0.8 * SINGLE), layout="constrained")
styles = ["-", "--", "-.", ":"]
for (nm, grp), ls in zip(wet.groupby("Catchment"), styles):
    ax.hist(grp["Rain"], bins=bins, density=True, histtype="step", lw=1.3, ls=ls, label=nm)
ax.set_xlabel("Daily rainfall on wet days (mm)"); ax.set_ylabel("Probability density (1/mm)")
ax.set_yscale("log"); ax.legend(fontsize=8)
plt.show()

# %% [markdown]
# `histtype="step"` draws outlines, so four groups can overlap without hiding each other. Line styles keep it readable in black and white.
#
# ## 2. Box plots with the sample size
# Reviewers often ask "how many values are in each box?". Write `n` under each group name.

# %%
fig, ax = plt.subplots(figsize=(SINGLE, 0.85 * SINGLE), layout="constrained")
order = allq.groupby("Catchment")["Flow"].median().sort_values().index      # sort by median: easier to read
data = [allq.loc[allq["Catchment"] == c, "Flow"] for c in order]
bp = ax.boxplot(data, tick_labels=[f"{c}\n(n = {len(d)})" for c, d in zip(order, data)], widths=0.55, showfliers=True, patch_artist=True,
                medianprops=dict(color="black", lw=1.4), flierprops=dict(marker=".", ms=2, alpha=0.4),
                boxprops=dict(facecolor=COLOURS[5], alpha=0.8))
ax.set_yscale("log"); ax.set_ylabel("Daily flow (mm/day)")
ax.tick_params(axis="x", labelsize=8)
plt.show()

# %% [markdown]
# **How to read a box plot:** the line is the median, the box holds the middle 50 % (25th to 75th percentile),
# the whiskers reach the furthest point within 1.5 × the box height, and dots are values beyond that. Say this in the caption.
#
# ## 3. Violin plots: the whole shape
# A violin shows the full distribution. Seaborn makes it easy, and `inner="quart"` adds the quartiles.

# %%
mon = allq.groupby(["Catchment", pd.Grouper(freq="MS")])["Flow"].mean().reset_index()
fig, ax = plt.subplots(figsize=(SINGLE, 0.85 * SINGLE), layout="constrained")
sns.violinplot(data=mon, x="Catchment", y="Flow", order=order, inner="quart", cut=0, color=COLOURS[5], linewidth=0.8, ax=ax)
ax.set_xlabel(""); ax.set_ylabel("Monthly mean flow (mm/day)")
ax.tick_params(axis="x", rotation=20)
plt.show()

# %% [markdown]
# ## 4. Flow duration curves (FDC)
# An FDC is the most common way to compare the flow regimes of catchments. Mark the low-flow index Q95 (exceeded 95 % of the time).

# %%
from matplotlib.ticker import FuncFormatter
fig, ax = plt.subplots(figsize=(SINGLE, 0.85 * SINGLE), layout="constrained")
for (nm, grp), ls in zip(allq.groupby("Catchment"), styles):
    q = np.sort(grp["Flow"].values)[::-1]
    p = np.arange(1, len(q) + 1) / (len(q) + 1) * 100
    line, = ax.semilogy(p, q, ls=ls, lw=1.3, label=nm)
    q95 = np.percentile(q, 5)
    ax.plot(95, q95, "o", ms=4, color=line.get_color())
ax.axvline(95, color="grey", lw=0.6, ls=":"); ax.text(94, 0.03, "Q95", transform=ax.get_xaxis_transform(), ha="right", va="bottom", fontsize=8)
ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
ax.set_xlim(0, 100); ax.set_xlabel("Exceedance probability (%)"); ax.set_ylabel("Daily flow (mm/day)")
ax.legend(fontsize=8, loc="upper right")
plt.show()

# %% [markdown]
# ## 5. ECDF: the cumulative view
# The empirical cumulative distribution needs no bins. Reading it is simple: the y-value is the share of days at or below that flow.

# %%
fig, ax = plt.subplots(figsize=(SINGLE, 0.8 * SINGLE), layout="constrained")
for (nm, grp), ls in zip(allq.groupby("Catchment"), styles):
    ax.ecdf(grp["Flow"], ls=ls, label=nm)
ax.set_xscale("log"); ax.set_xlabel("Daily flow (mm/day)"); ax.set_ylabel("Cumulative probability (-)")
ax.legend(fontsize=8, loc="upper left")
plt.show()

# %% [markdown]
# ## 6. Bars with error bars: monthly rainfall
# A bar chart is right for **totals** (like monthly rainfall). The error bar shows the spread between years.
# Always say in the caption what the error bar is (standard deviation, standard error or a confidence interval).

# %%
k = pd.read_csv(DATA + "knmi-debilt/debilt-rain-evaporation-1980-2020.csv", index_col="Date", parse_dates=True).loc[:"2019"]
mt = k["Rain"].resample("MS").sum()
stats_m = mt.groupby(mt.index.month).agg(["mean", "std"])
fig, ax = plt.subplots(figsize=(SINGLE, 0.75 * SINGLE), layout="constrained")
ax.bar(stats_m.index, stats_m["mean"], yerr=stats_m["std"], color=COLOURS[0], alpha=0.85,
       error_kw=dict(ecolor="black", elinewidth=0.8, capsize=2.5))
ax.set_xticks(range(1, 13), list("JFMAMJJASOND")); ax.set_xlabel("Month"); ax.set_ylabel("Rainfall (mm/month)")
ax.set_ylim(0, (stats_m["mean"] + stats_m["std"]).max() * 1.2)
ax.text(0.02, 0.97, "Mean ± 1 standard deviation, 1980–2019", transform=ax.transAxes, va="top", fontsize=8)
plt.show()

# %% [markdown]
# **When not to use bars:** for averages of skewed data (like daily flow) a bar hides the spread. Use a box plot or points with error bars.
#
# ## Exercises
# 1. Repeat Section 2 for **rainfall on wet days** instead of flow. Which catchment has the heaviest rain?
# 2. Make the FDC with the exceedance axis on a **normal-probability scale** (hint: plot against `scipy.stats.norm.ppf(p/100)` and relabel the ticks). This makes both tails easier to read.
# 3. Turn Section 6 into a **grouped** bar chart of rainfall and evaporation side by side for each month.
