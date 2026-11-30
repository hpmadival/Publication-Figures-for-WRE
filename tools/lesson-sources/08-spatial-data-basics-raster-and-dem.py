# %% [markdown]
# # Lesson 8: Raster data – a DEM, shaded relief and your catchment boundary
# ## What you will learn
# - What raster data are (a grid of cells with a value), and how a GeoTIFF stores its position
# - Downloading a free DEM for any area: the Copernicus GLO-90 DEM (about 90 m), no login needed
# - Plotting a raster in the right place, masking the sea, and making shaded relief (hillshade)
# - Slope, a hypsometric curve and an elevation histogram
# - **Delineating a catchment and its river network from the DEM** with `pysheds`, and saving them for the study area map
#
# **Study area:** the Sharavati river in the Western Ghats of Karnataka, with the outlet near Gerusoppa.
# Change the settings cell to use your own catchment.

# %%
import rasterio
from rasterio.plot import plotting_extent
import geopandas as gpd

# ---- SETTINGS: change these for your own catchment -------------------------------------------
NAME = "Sharavati"
OUTLET_LON, OUTLET_LAT = 74.65, 14.24            # approximate outlet (near Gerusoppa)
WEST, SOUTH, EAST, NORTH = 74.3, 13.7, 75.4, 14.5  # a box that surely contains the whole catchment
# -----------------------------------------------------------------------------------------------

# %% [markdown]
# ## 1. Download the DEM
# `fk.copernicus_dem` downloads the 1° × 1° tiles that cover the box from the public copy of the Copernicus DEM on
# Amazon Web Services and joins them into one GeoTIFF. It takes about a minute.
#
# Data: Copernicus DEM GLO-90 © DLR e.V. 2010–2014 and © Airbus Defence and Space GmbH 2014–2018, provided under COPERNICUS by the
# European Union and ESA. Free to use with this credit line.

# %%
dem_path = fk.copernicus_dem(WEST, SOUTH, EAST, NORTH, out="dem.tif")
src = rasterio.open(dem_path)
print("CRS:", src.crs, "| size:", src.width, "×", src.height, "| cell size (degrees):", src.res)
print("Bounds:", src.bounds)

# %% [markdown]
# **What is in a GeoTIFF?** The values, plus a **transform** (where the top-left corner is and how big each cell is) and a **CRS**.
# That is how GIS software knows where the grid lies on Earth.

# %%
z = src.read(1).astype(float)
if src.nodata is not None:
    z[z == src.nodata] = np.nan
z[z <= 0] = np.nan                                    # sea and no-data cells
extent = plotting_extent(src)
fig, ax = plt.subplots(figsize=(SINGLE, 0.85 * SINGLE), layout="constrained")
im = ax.imshow(z, extent=extent, cmap="terrain", vmin=-200, vmax=1200)
fig.colorbar(im, ax=ax, label="Elevation (m)", shrink=0.85)
ax.set_xlabel("Longitude (°E)"); ax.set_ylabel("Latitude (°N)")
plt.show()

# %% [markdown]
# `extent` puts the image at its real coordinates, so vector layers will line up with it.
#
# ## 2. Shaded relief (hillshade)
# Hillshade imitates sunlight from the north-west. Combined with a colour layer it gives the classic relief look.
# The cell size must be in **metres** for a correct hillshade, so we convert degrees to metres at this latitude.

# %%
lat0 = (SOUTH + NORTH) / 2
dx = src.res[0] * 111_320 * np.cos(np.radians(lat0)); dy = src.res[1] * 110_574
hs = fk.hillshade(np.nan_to_num(z, nan=0), dx, dy)
from cmcrameri import cm as ccm
fig, ax = plt.subplots(figsize=(SINGLE, 0.85 * SINGLE), layout="constrained")
ax.set_facecolor("#dcecf5")
ax.imshow(hs, extent=extent, cmap="gray", vmin=0, vmax=1)
im = ax.imshow(z, extent=extent, cmap=ccm.bamako_r, vmin=0, vmax=1200, alpha=0.6)
fig.colorbar(im, ax=ax, label="Elevation (m)", shrink=0.85)
ax.set_xlabel("Longitude (°E)"); ax.set_ylabel("Latitude (°N)")
plt.show()

# %% [markdown]
# ## 3. Slope and elevation statistics

# %%
gy, gx = np.gradient(np.nan_to_num(z), dy, dx)
slope = np.degrees(np.arctan(np.hypot(gx, gy)))
slope[np.isnan(z)] = np.nan
fig, axes = plt.subplots(1, 2, figsize=(DOUBLE, 0.4 * DOUBLE), layout="constrained")
im = axes[0].imshow(slope, extent=extent, cmap="magma_r", vmin=0, vmax=30)
fig.colorbar(im, ax=axes[0], label="Slope (degrees)", shrink=0.9)
axes[0].set_xlabel("Longitude (°E)"); axes[0].set_ylabel("Latitude (°N)")
axes[1].hist(z[np.isfinite(z)], bins=60, color=COLOURS[2], edgecolor="white", lw=0.3)
axes[1].set_xlabel("Elevation (m)"); axes[1].set_ylabel("Number of cells")
fk.panel_labels(axes, color="black", bbox=dict(fc="white", ec="none", pad=1))
plt.show()

# %% [markdown]
# ## 4. Delineate the catchment from the DEM
# `fk.delineate` follows the standard GIS steps (the same as ArcGIS or QGIS "watershed" tools):
# 1. **Fill pits and depressions** so water can always flow downhill.
# 2. **Flow direction** (D8): each cell drains to its steepest neighbour.
# 3. **Flow accumulation**: how many cells drain through each cell.
# 4. **Snap the outlet** to the nearest cell with a large accumulation (the river), because a typed coordinate is rarely exactly on the river.
# 5. **Catchment**: all cells that drain to the outlet, turned into a polygon.
# 6. **River network**: cells with an accumulation above a threshold.

# %%
catchment, streams, snapped, area_km2 = fk.delineate(dem_path, OUTLET_LON, OUTLET_LAT, snap_threshold=1000, stream_threshold=2000)
print(f"Snapped outlet: {snapped[0]:.4f} °E, {snapped[1]:.4f} °N")
print(f"Catchment area: {area_km2:,.0f} km²")
print(f"River segments: {len(streams)}")

# %% [markdown]
# **Always check the result.** Compare the area with a published value (CWC, India-WRIS or CAMELS-IND), and look at the map.
# If the area is far off, move the outlet a little or change `snap_threshold`.

# %%
fig, ax = plt.subplots(figsize=(SINGLE, 0.85 * SINGLE), layout="constrained")
ax.imshow(hs, extent=extent, cmap="gray", vmin=0, vmax=1)
streams.plot(ax=ax, color=COLOURS[0], lw=0.6)
catchment.boundary.plot(ax=ax, color=COLOURS[3], lw=1.4)
ax.plot(*snapped, "^", color="black", ms=7)
ax.set_xlabel("Longitude (°E)"); ax.set_ylabel("Latitude (°N)")
plt.show()

# %% [markdown]
# ## 5. Hypsometric curve of the catchment
# The share of the catchment above each elevation: a standard figure in catchment descriptions.

# %%
from rasterio.mask import mask as rio_mask
clip, _ = rio_mask(src, catchment.geometry, crop=True, nodata=-9999)
zc = clip[0].astype(float); zc = zc[zc > -9999]
zs = np.sort(zc)[::-1]; share = np.arange(1, len(zs) + 1) / len(zs) * 100
fig, ax = plt.subplots(figsize=(SINGLE, 0.75 * SINGLE), layout="constrained")
ax.plot(share, zs, color=COLOURS[0], lw=1.6)
ax.set_xlabel("Share of catchment area above (%)"); ax.set_ylabel("Elevation (m)")
ax.text(0.97, 0.95, f"Mean elevation {zc.mean():.0f} m\nRange {zc.min():.0f}–{zc.max():.0f} m", transform=ax.transAxes, ha="right", va="top", fontsize=9)
plt.show()

# %% [markdown]
# ## 6. Save the results for the study area map (Lesson 9)

# %%
catchment.to_file("catchment.geojson", driver="GeoJSON")
streams.to_file("streams.geojson", driver="GeoJSON")
gpd.GeoDataFrame({"Name": ["Outlet"]}, geometry=gpd.points_from_xy([snapped[0]], [snapped[1]]), crs=4326).to_file("outlet.geojson", driver="GeoJSON")
print("Saved catchment.geojson, streams.geojson, outlet.geojson and dem.tif")

# %% [markdown]
# **Tip:** download them (folder icon on the left) or copy them to Google Drive. They also open in QGIS and ArcGIS.
#
# ## Exercises
# 1. Change `stream_threshold` to 500 and to 10 000. How does the drainage network change? Which looks right for a 1:250 000 map?
# 2. Delineate the Netravati at Bantwal (75.03 °E, 12.89 °N). Choose a box that contains its whole catchment first.
# 3. Compute the catchment's mean slope from the `slope` array (hint: mask it with the catchment, as in Section 5).
