# %% [markdown]
# # Lesson 9: The study area map
# ## What you will learn
# - What every study area map must show, and in what order to build it
# - Drawing in a projected coordinate system (UTM) with cartopy, so distances and the scale bar are correct
# - Shaded relief inside the catchment, rivers, the outlet and towns
# - Latitude–longitude labels (graticule), scale bar, north arrow, legend and colour bar
# - A locator inset showing where the catchment is in India
# - The whole map as one reusable function, ready for your thesis or paper
#
# This is usually **Figure 1** of a hydrology paper, and the figure examiners look at first.
#
# Run Lesson 8 first in the same Colab session, or this notebook will make the catchment again (about 2 minutes).

# %% [markdown]
# ## 1. What a study area map must contain
# | Element | Why |
# |---|---|
# | The catchment boundary and the river network | the subject of the study |
# | Elevation (shaded relief) | explains the hydrology (Western Ghats: steep, wet slopes) |
# | Gauges, rain gauges, dams, towns | what you measured and where |
# | Graticule (latitude and longitude labels) | lets readers find the place |
# | Scale bar and north arrow | size and orientation |
# | Locator inset (country and state) | where it is in the world |
# | Legend and colour bar with units | what the symbols and colours mean |
# | Data sources (in the caption) | for example "DEM: Copernicus GLO-90; boundaries: Survey of India" |

# %%
import geopandas as gpd
import rasterio
import cartopy.crs as ccrs
from matplotlib.lines import Line2D

NAME = "Sharavati"
OUTLET_LON, OUTLET_LAT = 74.65, 14.24
WEST, SOUTH, EAST, NORTH = 74.3, 13.7, 75.4, 14.5
UTM_EPSG = 32643                                   # UTM zone 43N: west coast of India from Gujarat to Kerala

# Reuse the files from Lesson 8 if they exist; otherwise make them again.
dem_path = "dem.tif" if os.path.exists("dem.tif") else fk.copernicus_dem(WEST, SOUTH, EAST, NORTH, out="dem.tif")
if not os.path.exists("catchment.geojson"):
    cat, st, outl, area = fk.delineate(dem_path, OUTLET_LON, OUTLET_LAT)
    cat.to_file("catchment.geojson"); st.to_file("streams.geojson")
    gpd.GeoDataFrame(geometry=gpd.points_from_xy([outl[0]], [outl[1]]), crs=4326).to_file("outlet.geojson")
catchment = gpd.read_file("catchment.geojson"); streams = gpd.read_file("streams.geojson"); outlet = gpd.read_file("outlet.geojson")
india = gpd.read_file(DATA + "maps/india-boundary-india-view.geojson")
states = gpd.read_file(DATA + "maps/india-states.geojson")
places = gpd.read_file(DATA + "maps/places-india.geojson")
print(f"Catchment area: {catchment.to_crs(UTM_EPSG).area.iloc[0] / 1e6:,.0f} km²")

# %% [markdown]
# ## 2. Step 1: the DEM in UTM metres
# We **reproject** the DEM from degrees to UTM metres. Then each cell is a square of 90 m, the hillshade is correct, and
# the scale bar is exact. `cartopy` lets us draw in UTM and still label the axes in degrees.

# %%
from rasterio.warp import calculate_default_transform, reproject, Resampling
from rasterio.features import geometry_mask
with rasterio.open(dem_path) as src:
    tr, w, h = calculate_default_transform(src.crs, f"EPSG:{UTM_EPSG}", src.width, src.height, *src.bounds, resolution=90)
    z = np.full((h, w), np.nan, dtype="float32")
    reproject(rasterio.band(src, 1), z, src_transform=src.transform, src_crs=src.crs, dst_transform=tr,
              dst_crs=f"EPSG:{UTM_EPSG}", resampling=Resampling.bilinear, dst_nodata=np.nan)
z[z <= 0] = np.nan
ext = (tr.c, tr.c + tr.a * w, tr.f + tr.e * h, tr.f)              # left, right, bottom, top in metres
hs = fk.hillshade(np.nan_to_num(z), 90, 90)
cat_utm = catchment.to_crs(UTM_EPSG)
inside = ~geometry_mask(cat_utm.geometry, (h, w), tr)              # True for cells inside the catchment
x0, y0, x1, y1 = cat_utm.total_bounds + np.array([-8000, -8000, 8000, 8000])   # map frame: catchment + 8 km
utm = ccrs.epsg(UTM_EPSG)

fig = plt.figure(figsize=(SINGLE * 1.3, SINGLE * 1.3))
ax = fig.add_subplot(projection=utm); ax.set_extent([x0, x1, y0, y1], crs=utm)
ax.imshow(hs, extent=ext, transform=utm, cmap="gray", vmin=0, vmax=1)
ax.set_title("Step 1: shaded relief in UTM", fontsize=10, fontweight="normal")
plt.show()

# %% [markdown]
# ## 3. Step 2: colour inside the catchment, rivers, outlet
# Colour only the catchment and grey out the rest: the eye goes straight to the study area.

# %%
from cmcrameri import cm as ccm
z_in = np.where(inside, z, np.nan)
fig = plt.figure(figsize=(SINGLE * 1.3, SINGLE * 1.3))
ax = fig.add_subplot(projection=utm); ax.set_extent([x0, x1, y0, y1], crs=utm); ax.set_facecolor("#dcecf5")
ax.imshow(hs, extent=ext, transform=utm, cmap="gray", vmin=0, vmax=1, alpha=0.55)
im = ax.imshow(z_in, extent=ext, transform=utm, cmap=ccm.bamako_r, alpha=0.85)
ax.add_geometries(streams.to_crs(UTM_EPSG).geometry, crs=utm, facecolor="none", edgecolor="#1f5fa8", lw=0.7)
ax.add_geometries(cat_utm.geometry, crs=utm, facecolor="none", edgecolor="black", lw=1.4)
ax.plot(outlet.geometry.x, outlet.geometry.y, "^", color="#D55E00", mec="black", ms=9, transform=ccrs.PlateCarree())
ax.set_title("Step 2: catchment, rivers and outlet", fontsize=10, fontweight="normal")
plt.show()

# %% [markdown]
# ## 4. Step 3: graticule, scale bar, north arrow, colour bar and legend

# %%
fig = plt.figure(figsize=(ONE_HALF, ONE_HALF * 0.85), layout="constrained")
ax = fig.add_subplot(projection=utm); ax.set_extent([x0, x1, y0, y1], crs=utm); ax.set_facecolor("#dcecf5")
ax.imshow(hs, extent=ext, transform=utm, cmap="gray", vmin=0, vmax=1, alpha=0.55)
im = ax.imshow(z_in, extent=ext, transform=utm, cmap=ccm.bamako_r, alpha=0.85)
ax.add_geometries(streams.to_crs(UTM_EPSG).geometry, crs=utm, facecolor="none", edgecolor="#1f5fa8", lw=0.7)
ax.add_geometries(cat_utm.geometry, crs=utm, facecolor="none", edgecolor="black", lw=1.4)
ax.plot(outlet.geometry.x, outlet.geometry.y, "^", color="#D55E00", mec="black", ms=9, transform=ccrs.PlateCarree())
gl = ax.gridlines(crs=ccrs.PlateCarree(), draw_labels=True, lw=0.4, color="0.4", ls=":")
fr = catchment.total_bounds                                   # labels only on the left and bottom, at round numbers
fk.tidy_gridlines(gl, (fr[0] - 0.1, fr[2] + 0.1), (fr[1] - 0.1, fr[3] + 0.1))
fk.north_arrow(ax); fk.scale_bar(ax, 20)
fig.colorbar(im, ax=ax, shrink=0.6, label="Elevation (m a.s.l.)")
ax.legend(handles=[Line2D([], [], color="black", lw=1.4, label="Catchment boundary"),
                   Line2D([], [], color="#1f5fa8", label="River network"),
                   Line2D([], [], marker="^", color="#D55E00", mec="black", ls="none", label="Outlet (gauge)")],
          loc="upper left", fontsize=8, frameon=True, framealpha=0.9)
plt.show()

# %% [markdown]
# **Why UTM and degree labels together?** The map is drawn in metres (correct shapes and scale), and `gridlines(crs=PlateCarree())`
# draws lines of latitude and longitude on top. They may look slightly tilted: that is correct, not an error.
#
# ## 5. Step 4: the complete figure with a locator inset
# All of the above, plus an India inset with the state and the map area, is one function in `figkit`: `fk.study_area_map`.
# Read its code with `print(inspect.getsource(fk.study_area_map))` to see every step.

# %%
fig = fk.study_area_map(dem_path, catchment, streams, outlet=(outlet.geometry.x.iloc[0], outlet.geometry.y.iloc[0]),
                        name=f"{NAME} catchment", utm_epsg=UTM_EPSG, india=india, states=states, state_name="Karnataka",
                        places=places, scalebar_km=20)
fk.save(fig, f"Figure 1 Study area {NAME}")
plt.show()

# %% [markdown]
# ## 6. Writing the caption
# A good caption names every element and every data source, for example:
#
# > **Figure 1.** Study area: the Sharavati catchment above Gerusoppa, Karnataka, India. Colours show elevation inside the catchment
# > (Copernicus GLO-90 DEM) over shaded relief; blue lines are the river network derived from the DEM; the triangle is the outlet gauge.
# > The inset shows the location of the catchment in India. Boundaries: Survey of India (state and national).
#
# ## 7. Common mistakes examiners notice
# - A scale bar drawn on a map in degrees (it is wrong away from the equator) – draw in UTM, as here.
# - Missing units on the colour bar, or a rainbow colour map.
# - An India map with an incorrect national boundary (see the note in Lesson 7).
# - Too many labels, or labels on top of rivers. Fewer, well-placed labels are better.
# - A map that is 25 cm wide on screen but printed at 9 cm: all text becomes too small. Draw it at the final size.
#
# ## Exercises
# 1. Add the rain gauges of your study (a table of names, latitudes and longitudes) as blue circles with labels.
# 2. Change the colour map to `ccm.oleron` and the inset state to Kerala, and make the map for a Kerala river.
# 3. Make a two-panel figure: (a) the study area map, (b) the hypsometric curve from Lesson 8 (hint: draw the map with
#    `fig.add_axes` at a chosen position and add a normal axes beside it).
