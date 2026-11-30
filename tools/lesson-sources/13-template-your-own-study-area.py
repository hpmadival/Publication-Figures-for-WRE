# %% [markdown]
# # Lesson 13: Template – the study area map for your own catchment
# Fill in the settings cell and run everything (**Runtime → Run all**). You get:
# - a study area map (PNG at 600 dpi and PDF), ready for your thesis or paper
# - the catchment boundary, river network and outlet as GeoJSON files (they open in QGIS and ArcGIS)
# - a small table of catchment facts (area, elevation, relief)
#
# You can either let the notebook **delineate** the catchment from the DEM (give the outlet), or **upload your own boundary**
# (a shapefile or GeoJSON, for example from CAMELS-IND, India-WRIS or your GIS work).

# %% [markdown]
# ## 1. Settings: change these

# %%
NAME = "Sharavati"                      # name shown on the map and in the file names
OUTLET_LON, OUTLET_LAT = 74.65, 14.24   # outlet (gauge) in decimal degrees
MY_BOUNDARY = None                      # or the path of your boundary file, for example "my_catchment.shp" (then no delineation)
BOX_MARGIN_DEG = 0.8                    # if delineating: how far around the outlet to download the DEM (degrees)
STATE = "Karnataka"                     # state to highlight in the India inset (or None)
UTM_EPSG = 32643                        # UTM zone: 32642 (zone 42N, Gujarat coast), 32643 (43N), 32644 (44N), 32645 (45N), 32646 (46N)
SCALEBAR_KM = 20
EXTRA_POINTS = None                     # optional: a CSV with columns Name, Longitude, Latitude (rain gauges, dams...)

# %% [markdown]
# **Which UTM zone?** Zone = floor((longitude + 180) / 6) + 1. For India: west coast 43, central India 44, east coast 44–45, north-east 46.

# %%
import geopandas as gpd
print("UTM zone for your outlet:", int((OUTLET_LON + 180) // 6) + 1, "→ EPSG", 32600 + int((OUTLET_LON + 180) // 6) + 1)

# %% [markdown]
# ## 2. Catchment boundary and DEM

# %%
if MY_BOUNDARY:
    catchment = gpd.read_file(MY_BOUNDARY).to_crs(4326).dissolve()
    w, s, e, n = catchment.total_bounds + np.array([-0.1, -0.1, 0.1, 0.1])
    dem_path = fk.copernicus_dem(w, s, e, n, out=f"dem-{NAME}.tif")
    streams, outlet = None, (OUTLET_LON, OUTLET_LAT)
else:
    w, s, e, n = OUTLET_LON - BOX_MARGIN_DEG, OUTLET_LAT - BOX_MARGIN_DEG, OUTLET_LON + BOX_MARGIN_DEG, OUTLET_LAT + BOX_MARGIN_DEG
    dem_path = fk.copernicus_dem(w, s, e, n, out=f"dem-{NAME}.tif")
    catchment, streams, outlet, _ = fk.delineate(dem_path, OUTLET_LON, OUTLET_LAT)
area_km2 = catchment.to_crs(UTM_EPSG).area.iloc[0] / 1e6
print(f"Catchment area: {area_km2:,.0f} km²")

# %% [markdown]
# **Check:** does the area agree with the published value for your gauge? If the delineated catchment touches the edge of the DEM box,
# make `BOX_MARGIN_DEG` larger and run again.

# %%
cb = catchment.total_bounds
touches = cb[0] <= w + 0.01 or cb[1] <= s + 0.01 or cb[2] >= e - 0.01 or cb[3] >= n - 0.01
print("Warning: the catchment touches the edge of the DEM box. Increase BOX_MARGIN_DEG." if touches else "The catchment fits inside the DEM box.")

# %% [markdown]
# ## 3. The map

# %%
india = gpd.read_file(DATA + "maps/india-boundary-india-view.geojson")
states = gpd.read_file(DATA + "maps/india-states.geojson")
places = gpd.read_file(DATA + "maps/places-india.geojson")
fig = fk.study_area_map(dem_path, catchment, streams, outlet=outlet, name=f"{NAME} catchment", utm_epsg=UTM_EPSG,
                        india=india, states=states, state_name=STATE, places=places, scalebar_km=SCALEBAR_KM)
if EXTRA_POINTS:
    import cartopy.crs as ccrs
    extra = pd.read_csv(EXTRA_POINTS)
    ax = fig.axes[0]
    ax.plot(extra["Longitude"], extra["Latitude"], "o", color="#0072B2", mec="black", ms=5, transform=ccrs.PlateCarree(), zorder=8)
    for _, r in extra.iterrows():
        ax.text(r["Longitude"] + 0.01, r["Latitude"] + 0.01, r["Name"], fontsize=7, transform=ccrs.PlateCarree(), zorder=8)
fk.save(fig, f"Figure Study area {NAME}")
plt.show()

# %% [markdown]
# ## 4. Catchment facts and files

# %%
import rasterio
from rasterio.mask import mask as rio_mask
with rasterio.open(dem_path) as src:
    clip, _ = rio_mask(src, catchment.geometry, crop=True, nodata=-9999)
zc = clip[0].astype(float); zc = zc[(zc > -9999) & (zc > 0)]
facts = pd.Series({"Area (km²)": round(area_km2, 1), "Mean elevation (m)": round(zc.mean()), "Minimum elevation (m)": round(zc.min()),
                   "Maximum elevation (m)": round(zc.max()), "Relief (m)": round(zc.max() - zc.min()),
                   "Outlet longitude (°E)": round(outlet[0], 4), "Outlet latitude (°N)": round(outlet[1], 4)}, name=NAME)
facts.to_csv(f"Catchment facts {NAME}.csv")
catchment.to_file(f"catchment-{NAME}.geojson", driver="GeoJSON")
if streams is not None:
    streams.to_file(f"streams-{NAME}.geojson", driver="GeoJSON")
print(facts.to_string())

# %% [markdown]
# ## 5. Download everything
# In Colab, run the next cell to download the map and the files to your computer (or copy them to Google Drive).

# %%
if "google.colab" in sys.modules:
    from google.colab import files
    for f in [f"Figure Study area {NAME}.png", f"Figure Study area {NAME}.pdf", f"catchment-{NAME}.geojson", f"Catchment facts {NAME}.csv"]:
        files.download(f)
