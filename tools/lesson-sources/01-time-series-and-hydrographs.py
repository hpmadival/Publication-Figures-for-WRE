# %% [markdown]
# # Lesson 1: Time series and hydrographs
# ## What you will learn
# - Clean date axes (years, months) that never overlap
# - Linear and logarithmic flow axes, and when to use each
# - The classic hydrograph with the rainfall bars hanging from the top (hyetograph)
# - Highlighting an event, shading a period, and labelling a peak
# - Observed against simulated flow, and long records with a moving average and a trend
#
# **Data:** daily CAMELS catchments (USA, the same format as CAMELS-IND) and 40 years of KNMI rainfall.

# %%
fv = pd.read_csv(DATA + "camels-us/basin-02064000.csv", index_col="Date", parse_dates=True).loc["2000":"2002"]
mn = pd.read_csv(DATA + "camels-us/basin-01022500.csv", index_col="Date", parse_dates=True).loc["2000":"2002"]
fv.head(3)

# %% [markdown]
# ## 1. A clean hydrograph
# With `date.converter = "concise"` (set by `pub_style`) Matplotlib chooses short, non-overlapping date labels.
# For a long record you may want one label per year: use `mdates.YearLocator()`.

# %%
import matplotlib.dates as mdates
fig, ax = plt.subplots(figsize=(DOUBLE, 0.35 * DOUBLE), layout="constrained")
ax.plot(fv.index, fv["Discharge"], color=COLOURS[0], lw=0.7)
ax.set_ylabel("Discharge (m³/s)")
ax.set_xlabel("Year")
ax.xaxis.set_major_locator(mdates.YearLocator())
ax.xaxis.set_minor_locator(mdates.MonthLocator())
ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
ax.set_xlim(fv.index[0], fv.index[-1]); ax.set_ylim(bottom=0)
plt.show()

# %% [markdown]
# ## 2. Linear or log axis?
# - **Linear:** good when floods are the message.
# - **Log:** good when low flows, recessions or the whole range matter. Show the decades clearly (0.1, 1, 10).

# %%
from matplotlib.ticker import LogLocator, LogFormatterSciNotation, FuncFormatter
fig, axes = plt.subplots(1, 2, figsize=(DOUBLE, 0.33 * DOUBLE), layout="constrained")
axes[0].plot(fv.index, fv["Flow"], lw=0.7)
axes[0].set_ylabel("Flow (mm/day)")
axes[1].semilogy(fv.index, fv["Flow"], lw=0.7)
axes[1].yaxis.set_major_locator(LogLocator(base=10))
axes[1].yaxis.set_minor_locator(LogLocator(base=10, subs=np.arange(2, 10)))
axes[1].yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))      # 0.01, 0.1, 1, 10 instead of 10⁻²
axes[1].set_ylabel("Flow (mm/day), log scale")
for ax in axes:
    ax.set_xlabel("Year")
    ax.xaxis.set_major_locator(mdates.YearLocator()); ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
fk.panel_labels(axes)
plt.show()

# %% [markdown]
# ## 3. Hydrograph with hyetograph
# This is the figure every hydrology report needs. The trick:
# 1. Draw the flow on the normal axis.
# 2. Make a second y-axis with `ax.twinx()` and draw the rain as bars.
# 3. Flip the rain axis with `invert_yaxis()`, so the bars hang from the top.
# 4. Set the axis limits so the bars and the hydrograph do not overlap.

# %%
def hydrograph_hyetograph(ax, dates, flow, rain, flow_label="Streamflow (mm/day)", rain_label="Rainfall (mm/day)",
                          flow_space=1.8, rain_space=2.6):
    ax.plot(dates, flow, color=COLOURS[0], lw=1.0, label="Streamflow", zorder=3)
    ax.set_ylim(0, np.nanmax(flow) * flow_space)
    ax.set_ylabel(flow_label)
    ax2 = ax.twinx()
    ax2.bar(dates, rain, width=1.0, color=COLOURS[5], edgecolor="none", label="Rainfall")
    ax2.set_ylim(np.nanmax(rain) * rain_space, 0)        # reversed: bars hang from the top
    ax2.set_ylabel(rain_label)
    ax2.tick_params(axis="y", direction="in")
    ax.set_zorder(ax2.get_zorder() + 1); ax.patch.set_visible(False)   # keep the flow line in front
    return ax2

ev = fv.loc["2001-01-01":"2001-12-31"]
fig, ax = plt.subplots(figsize=(DOUBLE, 0.4 * DOUBLE), layout="constrained")
ax2 = hydrograph_hyetograph(ax, ev.index, ev["Flow"], ev["Rain"])
ax.set_xlabel("Date (2001)"); ax.set_xlim(ev.index[0], ev.index[-1])
h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
ax.legend(h1 + h2, l1 + l2, loc="center left")
fk.save(fig, "Figure Hydrograph and hyetograph")
plt.show()

# %% [markdown]
# ## 4. Zoom on one flood event and label it
# `annotate` draws an arrow from a label to a point. Always state the value and the date.

# %%
peak_day = fv["Flow"].idxmax()
win = fv.loc[peak_day - pd.Timedelta(days=12): peak_day + pd.Timedelta(days=25)]
fig, ax = plt.subplots(figsize=(SINGLE, 0.8 * SINGLE), layout="constrained")
ax2 = hydrograph_hyetograph(ax, win.index, win["Discharge"], win["Rain"], flow_label="Discharge (m³/s)")
qp = win.loc[peak_day, "Discharge"]
ax.annotate(f"Peak {qp:.0f} m³/s\n{peak_day:%d %b %Y}", xy=(peak_day, qp), xytext=(peak_day + pd.Timedelta(days=6), qp * 1.15),
            arrowprops=dict(arrowstyle="->", lw=0.8), fontsize=9, va="center")
ax.set_xlabel("Date")
ax.xaxis.set_major_locator(mdates.DayLocator(bymonthday=[1, 15])); ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
plt.show()

# %% [markdown]
# ## 5. Shade a period (for example calibration and validation)

# %%
sim = fv["Flow"].ewm(span=6).mean() * 1.05          # a stand-in "model" (a smoothed copy), just to show the plot
fig, ax = plt.subplots(figsize=(DOUBLE, 0.35 * DOUBLE), layout="constrained")
ax.axvspan(pd.Timestamp("2000-01-01"), pd.Timestamp("2001-12-31"), color="0.92", zorder=0)
ax.text(pd.Timestamp("2000-12-31"), 0.95, "Calibration", transform=ax.get_xaxis_transform(), ha="center", va="top")
ax.text(pd.Timestamp("2002-07-01"), 0.95, "Validation", transform=ax.get_xaxis_transform(), ha="center", va="top")
ax.plot(fv.index, fv["Flow"], color="black", lw=0.8, label="Observed")
ax.plot(fv.index, sim, color=COLOURS[3], lw=0.9, ls="--", label="Simulated")
ax.set_ylabel("Flow (mm/day)"); ax.set_xlabel("Date"); ax.set_xlim(fv.index[0], fv.index[-1]); ax.set_ylim(0, fv["Flow"].max() * 1.25)
ax.legend(loc="upper right", ncols=2, bbox_to_anchor=(1, 0.88))
plt.show()

# %% [markdown]
# **Black for observations, colour for models** is a common convention. A dashed line keeps the figure readable in black and white.
#
# ## 6. Several catchments: stacked panels
# For comparing timing, stack the panels with a **shared x-axis**. Each panel keeps its own y-axis because the flows differ.

# %%
names = {"01022500": "Narraguagus River, Maine", "01547700": "Marsh Creek, Pennsylvania",
         "02064000": "Falling River, Virginia", "03015500": "Brokenstraw Creek, Pennsylvania"}
fig, axes = plt.subplots(4, 1, figsize=(DOUBLE, 0.7 * DOUBLE), sharex=True, layout="constrained")
for ax, (gid, nm) in zip(axes, names.items()):
    d = pd.read_csv(DATA + f"camels-us/basin-{gid}.csv", index_col="Date", parse_dates=True).loc["2000":"2002"]
    ax.fill_between(d.index, d["Flow"], color=COLOURS[5], lw=0)
    ax.plot(d.index, d["Flow"], color=COLOURS[0], lw=0.5)
    ax.set_ylim(0, None); ax.text(0.99, 0.9, nm, transform=ax.transAxes, ha="right", va="top", fontsize=9)
fig.supylabel("Streamflow (mm/day)", fontweight="bold", fontsize=12)
axes[-1].set_xlabel("Date"); axes[-1].set_xlim(d.index[0], d.index[-1])
fk.panel_labels(axes, y=0.9)
plt.show()

# %% [markdown]
# ## 7. A long record: annual totals, moving average and trend

# %%
k = pd.read_csv(DATA + "knmi-debilt/debilt-rain-evaporation-1980-2020.csv", index_col="Date", parse_dates=True).loc[:"2019"]
ann = k["Rain"].resample("YS").sum(); ann.index = ann.index.year
slope, intercept = np.polyfit(ann.index, ann.values, 1)
fig, ax = plt.subplots(figsize=(ONE_HALF, 0.45 * ONE_HALF), layout="constrained")
ax.bar(ann.index, ann.values, color="0.75", width=0.8, label="Annual total")
ax.plot(ann.index, ann.rolling(5, center=True).mean(), color=COLOURS[0], lw=1.8, label="5-year moving average")
ax.plot(ann.index, intercept + slope * ann.index, color=COLOURS[3], ls="--", lw=1.2, label=f"Linear trend ({slope:+.1f} mm/year)")
ax.set_ylabel("Rainfall (mm/year)"); ax.set_xlabel("Year"); ax.set_ylim(0, ann.max() * 1.45)
ax.legend(loc="upper left", ncols=3, fontsize=8)
plt.show()

# %% [markdown]
# ## 8. The average year with its range (climatology band)
# Show the mean monthly flow as a line and the range between the minimum and maximum years as a band.

# %%
m = mn["Flow"].resample("MS").mean()
tab = pd.DataFrame({"flow": m.values, "month": m.index.month, "year": m.index.year})
g = tab.groupby("month")["flow"]
fig, ax = plt.subplots(figsize=(SINGLE, 0.75 * SINGLE), layout="constrained")
ax.fill_between(range(1, 13), g.min(), g.max(), color=COLOURS[5], alpha=0.5, lw=0, label="Range of 3 years")
ax.plot(range(1, 13), g.mean(), color=COLOURS[0], marker="o", ms=4, label="Mean")
ax.set_xticks(range(1, 13), list("JFMAMJJASOND")); ax.set_xlim(0.5, 12.5)
ax.set_xlabel("Month"); ax.set_ylabel("Mean flow (mm/day)")
ax.legend(loc="upper right")
plt.show()

# %% [markdown]
# The spring peak in Maine is **snowmelt**: the flow rises in April even though April is not the wettest month.
#
# ## Exercises
# 1. Make the hydrograph with hyetograph for Maine (`mn`) in 2001 with a **log** flow axis. Hint: after calling the function, use `ax.set_yscale("log")` and set a sensible lower limit.
# 2. In Section 7, add the 1981–2010 mean as a horizontal dotted line with `ax.axhline`.
# 3. Make Section 6 with a shared **log** y-axis (`sharey=True` and `ax.set_yscale("log")`). Which catchment has the steadiest low flow?
