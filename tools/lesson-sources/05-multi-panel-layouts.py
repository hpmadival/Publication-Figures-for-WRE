# %% [markdown]
# # Lesson 5: Multi-panel figures and layouts
# ## What you will learn
# - Grids of panels with shared axes and panel labels
# - `subplot_mosaic`: unequal layouts described with letters
# - GridSpec with different widths and heights
# - One colour bar and one legend for several panels
# - Inset axes that zoom into part of a plot
# - Making sure nothing overlaps (for example one date label per year on narrow panels), and checking the final size in millimetres
#
# Journals often limit the number of figures, so a well-organised multi-panel figure is very valuable.

# %%
names = {"01022500": "Narraguagus", "01547700": "Marsh Creek", "02064000": "Falling River", "03015500": "Brokenstraw"}
D = {nm: pd.read_csv(DATA + f"camels-us/basin-{g}.csv", index_col="Date", parse_dates=True).loc["2000":"2002"] for g, nm in names.items()}

# %% [markdown]
# ## 1. A grid with shared axes
# `sharex` and `sharey` remove repeated tick labels, which saves space and makes comparison fair.
# `layout="constrained"` moves labels so they never overlap.

# %%
fig, axes = plt.subplots(2, 2, figsize=(DOUBLE, 0.55 * DOUBLE), sharex=True, sharey=True, layout="constrained")
for ax, (nm, d) in zip(axes.flat, D.items()):
    ax.semilogy(d.index, d["Flow"], lw=0.6, color=COLOURS[0])
    ax.text(0.98, 0.95, nm, transform=ax.transAxes, ha="right", va="top")
for ax in axes[:, 0]: ax.set_ylabel("Flow (mm/day)")
for ax in axes[1]: ax.set_xlabel("Year")
for ax in axes.flat: fk.year_axis(ax); fk.log_labels(ax, "y")
fk.panel_labels(axes)
plt.show()

# %% [markdown]
# ## 2. `subplot_mosaic`: draw the layout with letters
# Each letter is a panel; repeating a letter makes a bigger panel. This is the easiest way to make a "results figure"
# with one large panel and several small ones.

# %%
layout = """
AAA
BCD
"""
fig, ax = plt.subplot_mosaic(layout, figsize=(DOUBLE, 0.62 * DOUBLE), layout="constrained",
                             gridspec_kw={"height_ratios": [1, 1.1]})
d = D["Falling River"]
ax["A"].plot(d.index, d["Flow"], lw=0.7, color="black"); ax["A"].set_ylabel("Flow (mm/day)"); ax["A"].set_xlabel("Date")
q = np.sort(d["Flow"].values)[::-1]; p = np.arange(1, len(q) + 1) / (len(q) + 1) * 100
ax["B"].semilogy(p, q); ax["B"].set_xlabel("Exceedance (%)"); ax["B"].set_ylabel("Flow (mm/day)")
m = d.resample("MS").sum()
ax["C"].scatter(m["Rain"], m["Flow"], s=12, color=COLOURS[2]); ax["C"].set_xlabel("Monthly rain (mm)"); ax["C"].set_ylabel("Monthly runoff (mm)")
clim = d["Flow"].groupby(d.index.month).mean()
ax["D"].bar(clim.index, clim.values, color=COLOURS[1]); ax["D"].set_xticks(range(1, 13), list("JFMAMJJASOND"))
ax["D"].set_xlabel("Month"); ax["D"].set_ylabel("Mean flow (mm/day)")
fk.panel_labels(ax)
fk.save(fig, "Figure Results layout")
plt.show()

# %% [markdown]
# ## 3. GridSpec: precise control of widths
# Here a map-like panel on the left is twice as wide as two stacked panels on the right.

# %%
fig = plt.figure(figsize=(DOUBLE, 0.5 * DOUBLE), layout="constrained")
gs = fig.add_gridspec(2, 2, width_ratios=[2, 1])
big = fig.add_subplot(gs[:, 0]); top = fig.add_subplot(gs[0, 1]); bot = fig.add_subplot(gs[1, 1], sharex=top)
r = d["Rain"].values[:365].reshape(73, 5).sum(axis=1).reshape(1, -1)
big.imshow(np.tile(r, (10, 1)), aspect="auto", cmap="Blues"); big.set_yticks([]); big.set_xlabel("5-day period of 2000")
big.set_title("Wide panel", fontweight="normal", fontsize=10)
top.plot(d["Tmax"].values[:365], lw=0.6, color=COLOURS[3]); top.set_ylabel("Tmax (°C)")
bot.plot(d["Tmin"].values[:365], lw=0.6, color=COLOURS[0]); bot.set_ylabel("Tmin (°C)"); bot.set_xlabel("Day of 2000")
plt.setp(top.get_xticklabels(), visible=False)
fk.panel_labels([big, top, bot])
plt.show()

# %% [markdown]
# ## 4. One colour bar for several panels
# If panels share a colour scale, use the **same `vmin` and `vmax`** and one colour bar. Two different scales side by side mislead readers.

# %%
fig, axes = plt.subplots(1, 4, figsize=(DOUBLE, 0.36 * DOUBLE), sharey=True, layout="constrained")
for ax, (nm, dd) in zip(axes, D.items()):
    t = dd["Flow"].iloc[:1092].values.reshape(-1, 7).mean(axis=1)            # weekly means
    im = ax.imshow(np.log10(t[:156].reshape(3, 52)), aspect="auto", cmap="viridis", vmin=-1.5, vmax=1)
    ax.set_title(nm, fontweight="normal", fontsize=9); ax.set_xlabel("Week")
    ax.set_yticks([0, 1, 2], ["2000", "2001", "2002"])
cb = fig.colorbar(im, ax=axes, shrink=0.9, label="log₁₀ weekly flow (mm/day)")
fk.panel_labels(axes, color="white")
plt.show()

# %% [markdown]
# ## 5. One legend for the whole figure
# `fig.legend(..., loc="outside lower center")` puts a single legend under all panels, outside the data.

# %%
fig, axes = plt.subplots(1, 3, figsize=(DOUBLE, 0.34 * DOUBLE), layout="constrained")
for ax, var, lab in zip(axes, ["Rain", "Flow", "Tmax"], ["Rainfall (mm/month)", "Runoff (mm/month)", "Mean Tmax (°C)"]):
    for (nm, dd), ls in zip(D.items(), ["-", "--", "-.", ":"]):
        s = dd[var].resample("MS").mean() if var == "Tmax" else dd[var].resample("MS").sum()
        ax.plot(s.index, s.values, ls=ls, lw=1, label=nm)
    ax.set_ylabel(lab); ax.set_xlabel("Year"); fk.year_axis(ax)
fig.legend(*axes[0].get_legend_handles_labels(), loc="outside lower center", ncols=4)
fk.panel_labels(axes)
plt.show()

# %% [markdown]
# ## 6. Inset axes: zoom into an event
# `inset_axes` places a small plot inside a bigger one; `indicate_inset_zoom` draws the box and connecting lines.

# %%
fig, ax = plt.subplots(figsize=(ONE_HALF, 0.5 * ONE_HALF), layout="constrained")
ax.plot(d.index, d["Flow"], lw=0.7, color=COLOURS[0]); ax.set_ylabel("Flow (mm/day)"); ax.set_xlabel("Date")
ins = ax.inset_axes([0.38, 0.45, 0.33, 0.5])
z0, z1 = pd.Timestamp("2001-03-15"), pd.Timestamp("2001-04-20")
ins.plot(d.index, d["Flow"], lw=1, color=COLOURS[0]); ins.set_xlim(z0, z1); ins.set_ylim(0, d.loc[z0:z1, "Flow"].max() * 1.1)
ins.tick_params(labelsize=7); ins.xaxis.set_major_locator(mpl.dates.DayLocator(bymonthday=[1, 15]))
ins.xaxis.set_major_formatter(mpl.dates.DateFormatter("%d %b"))
ax.indicate_inset_zoom(ins, edgecolor="black", lw=0.6)
plt.show()

# %% [markdown]
# ## 7. Check the size and the fonts before you save
# The printed size must match the journal width. This little check prints the size in millimetres and the smallest font.

# %%
def check_figure(fig):
    w, h = fig.get_size_inches() * 25.4
    sizes = [t.get_fontsize() for t in fig.findobj(mpl.text.Text) if t.get_text().strip()]
    print(f"Size: {w:.0f} mm × {h:.0f} mm.  Smallest text: {min(sizes):.1f} pt.  Largest text: {max(sizes):.1f} pt.")
    if min(sizes) < 7:
        print("Warning: some text is smaller than 7 pt and may be unreadable in print.")

check_figure(fig)

# %% [markdown]
# ## Exercises
# 1. Use `subplot_mosaic` to make the layout `"AB" / "AC"`: a tall hydrograph on the left and the FDC and monthly bars on the right.
# 2. In Section 4 change the colour bar to be horizontal under the panels (`location="bottom"`).
# 3. Run `check_figure` on every figure in Lessons 1 and 2. Do any have text smaller than 8 pt?
