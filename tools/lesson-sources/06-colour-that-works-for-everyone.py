# %% [markdown]
# # Lesson 6: Colour that works for everyone
# ## What you will learn
# - The three kinds of colour maps: sequential, diverging and qualitative, and when to use each
# - Why "jet" and "rainbow" colour maps mislead, shown on real data
# - Scientific colour maps (Crameri's batlow, vik, roma) that are fair and colour-blind friendly
# - Classes (discrete colours) with `BoundaryNorm`, for maps with categories like rainfall classes
# - Testing a figure for colour-vision deficiency and for black-and-white printing
#
# About 1 in 12 men and 1 in 200 women have some colour-vision deficiency. A red–green map hides the message from them.

# %%
import xarray as xr
from cmcrameri import cm as ccm
ds = xr.open_dataset(fk.fetch(DATA + "gridded/ncep-air-temperature-2013-2014.nc"))   # fetch: download once, then reuse
t = ds["air"].mean("time") - 273.15                      # mean air temperature (°C), 2013 to 2014
print(t.shape, float(t.min()), float(t.max()))

# %% [markdown]
# ## 1. Three kinds of colour maps
# | Kind | Use for | Examples |
# |---|---|---|
# | **Sequential** | values from low to high (rainfall, elevation, flow) | viridis, cividis, Blues, batlow |
# | **Diverging** | values above and below a meaningful centre (anomaly, trend, bias, correlation) | RdBu, vik, roma |
# | **Qualitative** | categories with no order (land cover, catchment groups) | Okabe–Ito, tab10 |

# %%
fig, axes = plt.subplots(1, 3, figsize=(DOUBLE, 0.3 * DOUBLE), layout="constrained")
im0 = axes[0].pcolormesh(t.lon, t.lat, t, cmap=ccm.batlow); axes[0].set_title("Sequential: temperature", fontweight="normal", fontsize=10)
anom = t - float(t.mean())
im1 = axes[1].pcolormesh(t.lon, t.lat, anom, cmap=ccm.vik, vmin=-25, vmax=25); axes[1].set_title("Diverging: difference from mean", fontweight="normal", fontsize=10)
cls = np.digitize(t, [-10, 0, 10, 20])
from matplotlib.colors import ListedColormap
im2 = axes[2].pcolormesh(t.lon, t.lat, cls, cmap=ListedColormap(COLOURS[:5])); axes[2].set_title("Qualitative: classes", fontweight="normal", fontsize=10)
for ax, im, lab in zip(axes, [im0, im1, im2], ["Temperature (°C)", "Difference (°C)", "Class"]):
    fig.colorbar(im, ax=ax, orientation="horizontal", label=lab, shrink=0.9)
    ax.set_xticks([]); ax.set_yticks([])
plt.show()

# %% [markdown]
# ## 2. Why not jet (rainbow)?
# Jet's brightness goes up and down, so the eye sees **sharp boundaries that are not in the data** (look at the yellow and cyan bands),
# and it is unreadable in greyscale. Viridis and batlow change brightness smoothly.

# %%
def to_grey(rgb):
    return 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]

fig, axes = plt.subplots(2, 3, figsize=(DOUBLE, 0.45 * DOUBLE), layout="constrained")
norm = mpl.colors.Normalize(float(t.min()), float(t.max()))
for j, (name, cmap) in enumerate([("jet", mpl.colormaps["jet"]), ("viridis", mpl.colormaps["viridis"]), ("batlow", ccm.batlow)]):
    rgb = cmap(norm(t.values))[..., :3]
    axes[0, j].imshow(rgb, aspect="auto"); axes[0, j].set_title(name, fontweight="normal", fontsize=10)
    axes[1, j].imshow(to_grey(rgb), cmap="gray", vmin=0, vmax=1, aspect="auto")
    for ax in axes[:, j]: ax.set_xticks([]); ax.set_yticks([])
axes[0, 0].set_ylabel("Colour"); axes[1, 0].set_ylabel("Printed in grey")
plt.show()

# %% [markdown]
# ## 3. Brightness along the colour map
# A good sequential map gets steadily lighter (or darker). Plotting the lightness shows the problem with jet at once.

# %%
from colorspacious import cspace_convert
x = np.linspace(0, 1, 256)
fig, ax = plt.subplots(figsize=(SINGLE, 0.7 * SINGLE), layout="constrained")
for name, cmap, ls in [("jet", mpl.colormaps["jet"], "-"), ("viridis", mpl.colormaps["viridis"], "--"), ("batlow", ccm.batlow, "-.")]:
    L = cspace_convert(cmap(x)[:, :3], "sRGB1", "CAM02-UCS")[:, 0]
    ax.plot(x, L, ls=ls, label=name)
ax.set_xlabel("Position along the colour map (-)"); ax.set_ylabel("Perceived lightness, J′ (-)")
ax.legend()
plt.show()

# %% [markdown]
# ## 4. What colour-blind readers see
# We simulate deuteranopia (the most common type) for two line-colour sets. Matplotlib's default "tab10" puts red and green
# next to each other; Okabe–Ito stays distinct.

# %%
def simulate(rgb, kind="deuteranomaly", severity=100):
    return np.clip(cspace_convert(rgb, {"name": "sRGB1+CVD", "cvd_type": kind, "severity": severity}, "sRGB1"), 0, 1)

sets = {"Matplotlib tab10": [mpl.colormaps["tab10"](i)[:3] for i in range(6)], "Okabe–Ito": [mpl.colors.to_rgb(c) for c in COLOURS[:6]]}
fig, axes = plt.subplots(2, 2, figsize=(DOUBLE, 0.35 * DOUBLE), layout="constrained")
for i, (name, cols) in enumerate(sets.items()):
    arr = np.array(cols)[None, :, :]
    axes[i, 0].imshow(arr, aspect="auto"); axes[i, 1].imshow(simulate(arr), aspect="auto")
    axes[i, 0].set_ylabel(name, rotation=0, ha="right", va="center", fontsize=9)
for ax in axes.flat: ax.set_xticks([]); ax.set_yticks([])
axes[0, 0].set_title("Normal vision", fontweight="normal", fontsize=10); axes[0, 1].set_title("Deuteranopia (simulated)", fontweight="normal", fontsize=10)
plt.show()

# %% [markdown]
# ### Test your own figure
# This function shows any saved figure as seen with three kinds of colour-vision deficiency and in grey.

# %%
def cvd_check(png):
    img = plt.imread(png)[..., :3]
    views = {"Original": img, "Deuteranopia": simulate(img), "Protanopia": simulate(img, "protanomaly"),
             "Tritanopia": simulate(img, "tritanomaly"), "Greyscale": np.repeat(to_grey(img)[..., None], 3, axis=2)}
    fig, axes = plt.subplots(1, 5, figsize=(DOUBLE, 0.25 * DOUBLE), layout="constrained")
    for ax, (k, v) in zip(axes, views.items()):
        ax.imshow(v); ax.set_title(k, fontweight="normal", fontsize=9); ax.axis("off")
    plt.show()

fig, ax = plt.subplots(figsize=(SINGLE, 0.6 * SINGLE), layout="constrained")
xx = np.arange(12)
for i, (c, ls) in enumerate(zip(["tab:red", "tab:green", "tab:blue"], ["-", "-", "-"])):
    ax.plot(xx, np.sin(xx / 2 + i), color=c, ls=ls, lw=2, label=f"Model {i+1}")
ax.legend(); ax.set_xlabel("Month"); ax.set_ylabel("Anomaly (-)")
fig.savefig("red-green-example.png", dpi=150); plt.close(fig)
cvd_check("red-green-example.png")

# %% [markdown]
# Red and green become almost the same colour, and in grey all three lines look alike. **Fix:** use Okabe–Ito colours **and** different line styles or markers.
#
# ## 5. Classes with `BoundaryNorm`
# For maps of rainfall classes (like IMD categories), use a few clear classes with chosen boundaries instead of a smooth scale.

# %%
from matplotlib.colors import BoundaryNorm
bounds = [-30, -10, 0, 5, 10, 15, 20, 25, 30]
cmap = ccm.roma_r.resampled(len(bounds) - 1)
fig, ax = plt.subplots(figsize=(SINGLE, 0.75 * SINGLE), layout="constrained")
im = ax.pcolormesh(t.lon - 360, t.lat, t, cmap=cmap, norm=BoundaryNorm(bounds, cmap.N))
fig.colorbar(im, ax=ax, ticks=bounds, label="Mean air temperature (°C)", spacing="uniform")
ax.set_xlabel("Longitude (°)"); ax.set_ylabel("Latitude (°)"); ax.set_aspect(1.3)
plt.show()

# %% [markdown]
# ## Rules to remember
# - Sequential data → sequential map; data with a centre → diverging map with the centre at the middle (`vmin = −vmax`).
# - Never use jet or rainbow. Use viridis, cividis or Crameri's batlow (sequential), vik or roma (diverging).
# - Lines: Okabe–Ito colours plus line styles or markers. Never rely on red against green.
# - Test every figure with `cvd_check`.
#
# ## Exercises
# 1. Run `cvd_check` on a figure you saved in Lesson 1 or 2.
# 2. Remake Section 5 with the IMD-style classes 0, 2.5, 15.6, 64.5, 115.6, 204.5 mm on any rainfall field (you will use this in Lesson 11).
# 3. Find two Crameri colour maps suitable for a map of trend (mm/year) and one for elevation (hint: `vik`, `bam`, `oleron` or `bukavu` for land and sea).
