# %% [markdown]
# # Lesson 0: What makes a figure publication-ready?
# **Publication-ready charts, plots and maps for Water Resources Engineering and Hydrology**
#
# ## What you will learn
# - What journals and thesis examiners expect from a figure (size, resolution, fonts, file type)
# - The difference between a default plot and a publication figure, side by side
# - Our small helper module `figkit`, which sets the style used in every lesson
# - A checklist to use before you submit any figure
#
# Run the setup cell first. It installs the mapping tools (in Colab), downloads `figkit.py` and sets the style.

# %% [markdown]
# ## 1. The rules journals give you
# Most hydrology journals (Journal of Hydrology, Water Resources Research, HESS, Hydrological Sciences Journal, ISH Journal of Hydraulic Engineering)
# give similar rules. Always read the "Guide for Authors" of your journal, but these values are safe:
#
# | Item | Typical rule | What we use |
# |---|---|---|
# | Width | 1 column ≈ 84–90 mm, 1.5 columns ≈ 140 mm, 2 columns ≈ 174–190 mm | `SINGLE` = 90 mm, `ONE_HALF` = 140 mm, `DOUBLE` = 190 mm |
# | Resolution | Photos 300 dpi; line art and charts 600–1000 dpi | 600 dpi PNG or TIFF, plus a vector PDF |
# | Font | Arial, Helvetica or Times; 8–12 pt after printing | Times New Roman, 10 pt text, 12 pt bold axis titles |
# | File type | TIFF, EPS or PDF (vector) preferred; PNG often accepted | PNG + PDF (TIFF when asked) |
# | Colour | Must work for colour-blind readers and in black and white | Okabe–Ito colours, different line styles and markers |
#
# **Why size matters:** if you draw a figure 30 cm wide and the journal shrinks it to 9 cm, your 10 pt text becomes 3 pt and nobody can read it.
# So we always draw the figure **at its final printed size**. Then 10 pt on screen is 10 pt on paper.

# %% [markdown]
# ## 2. Before and after
# The same data, plotted twice. On the left, Matplotlib's defaults. On the right, our publication style.

# %%
q = pd.read_csv(DATA + "camels-us/basin-02064000.csv", index_col="Date", parse_dates=True).loc["2001"]

with mpl.rc_context(mpl.rcParamsDefault):           # temporarily go back to the defaults
    fig, ax = plt.subplots(figsize=(6.4, 4.8))
    ax.plot(q.index, q["Flow"])
    ax.set_title("flow_mm_day")
    fig.suptitle("Before: Matplotlib defaults")
    plt.show()

fig, ax = plt.subplots(figsize=(SINGLE, 0.7 * SINGLE), layout="constrained")
ax.semilogy(q.index, q["Flow"], color=COLOURS[0], lw=0.8)
ax.set_xlabel("Date (2001)")
ax.set_ylabel("Streamflow (mm/day)")
ax.text(0.03, 0.95, "Falling River, Virginia", transform=ax.transAxes, va="top", fontsize=9)
fig.suptitle("After: publication style", fontsize=10)
plt.show()

# %% [markdown]
# What changed, and why:
# - **Size:** exactly one journal column (90 mm), so fonts print at their real size.
# - **Axis titles:** plain words with units in brackets, bold. No `flow_mm_day` column names.
# - **Log axis:** streamflow spans many orders of magnitude; the log axis shows low flows and floods together.
# - **Ticks inside, box around the plot, short date labels:** a clean, journal-like look.
# - **No title inside the figure:** journals put the title in the caption below the figure. Use the caption to explain.

# %% [markdown]
# ## 3. Our helper module: `figkit`
# Everything that repeats in every figure is in one small file, `figkit.py`, so each lesson can focus on the plot itself.
# Let us look at the most important function: `pub_style()`.

# %%
import inspect
print(inspect.getsource(fk.pub_style))

# %% [markdown]
# `rcParams` are Matplotlib's settings. Changing them once changes every figure after that.
# - `font.family`, `font.serif`: Times New Roman (installed in Colab by `fk.install_times_new_roman()`).
# - `axes.labelweight: bold`: bold axis titles.
# - `xtick.direction: in`: ticks point inwards.
# - `axes.prop_cycle`: the Okabe–Ito colours, used in order for each new line.
# - `savefig.dpi: 600`: every saved PNG is 600 dpi.
# - `pdf.fonttype: 42`: text stays as real, editable text in the PDF (journals and editors like this).

# %% [markdown]
# ### The other helpers

# %%
for name in ["panel_labels", "save", "one_to_one", "north_arrow", "scale_bar", "hillshade", "copernicus_dem", "delineate"]:
    print(f"{name:15s}", inspect.getdoc(getattr(fk, name)).splitlines()[0])

# %% [markdown]
# ## 4. A first complete publication figure
# Two panels, panel labels, shared x-axis, a legend that does not cover the data, and saved as PNG and PDF.

# %%
four = {"01022500": "Narraguagus River", "02064000": "Falling River"}
fig, axes = plt.subplots(2, 1, figsize=(DOUBLE, 0.45 * DOUBLE), sharex=True, layout="constrained")
for ax, (gid, name) in zip(axes, four.items()):
    d = pd.read_csv(DATA + f"camels-us/basin-{gid}.csv", index_col="Date", parse_dates=True).loc["2000":"2002"]
    ax.plot(d.index, d["Flow"], color=COLOURS[0], lw=0.7, label="Streamflow")
    ax.plot(d.index, d["Flow"].rolling(30, center=True).mean(), color=COLOURS[3], lw=1.4, ls="--", label="30-day mean")
    ax.set_ylabel("Flow (mm/day)")
    ax.text(0.99, 0.93, name, transform=ax.transAxes, ha="right", va="top")
axes[1].set_xlabel("Date")
fig.legend(*axes[0].get_legend_handles_labels(), loc="outside upper center", ncols=2)
fk.panel_labels(axes)
fk.save(fig, "Figure 1 Two catchments")
plt.show()

# %% [markdown]
# ## 5. The checklist (use it for every figure)
# 1. Is the figure drawn at its **final size** (90, 140 or 190 mm wide)?
# 2. Does **every axis have a title with units**? (Streamflow (m³/s), Rainfall (mm/day), Elevation (m a.s.l.))
# 3. Is **any text smaller than 8 pt** after printing? Is any text **overlapping** or **cut off**?
# 4. Are there **underscores or code names** (q_mean, gauge_id) anywhere? Replace them with plain words.
# 5. Can it be read by a **colour-blind** reader and in **black and white**? (Lesson 6 shows how to test.)
# 6. Are panels labelled **(a), (b), (c)** and are those labels used in the caption?
# 7. Is it saved as **600 dpi PNG or TIFF** and as **PDF**?
# 8. For maps: **north arrow, scale bar, coordinates, legend, data sources** (Lessons 7 to 10).
# 9. Does the figure show **one clear message**? Could you remove anything without losing that message?
#
# ## Exercise
# Remake Figure 1 for all four catchments (`01022500`, `01547700`, `02064000`, `03015500`) in a 2 × 2 layout, 190 mm wide.
# Use `sharex=True, sharey=True` and put the legend once, below all panels with `fig.legend(..., loc="outside lower center")`.
#
# <details><summary>Show the answer</summary>
#
# ```python
# ids = {"01022500": "Narraguagus River", "01547700": "Marsh Creek", "02064000": "Falling River", "03015500": "Brokenstraw Creek"}
# fig, axes = plt.subplots(2, 2, figsize=(DOUBLE, 0.6 * DOUBLE), sharex=True, sharey=True, layout="constrained")
# for ax, (gid, name) in zip(axes.flat, ids.items()):
#     d = pd.read_csv(DATA + f"camels-us/basin-{gid}.csv", index_col="Date", parse_dates=True).loc["2000":"2002"]
#     ax.semilogy(d.index, d["Flow"], lw=0.7, label="Streamflow")
#     ax.text(0.98, 0.95, name, transform=ax.transAxes, ha="right", va="top")
# for ax in axes[:, 0]: ax.set_ylabel("Flow (mm/day)")
# for ax in axes[1]: ax.set_xlabel("Date")
# fk.panel_labels(axes)
# fig.legend(*axes[0, 0].get_legend_handles_labels(), loc="outside lower center")
# plt.show()
# ```
# </details>
