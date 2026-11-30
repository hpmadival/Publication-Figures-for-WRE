# %% [markdown]
# # Lesson 7: Spatial data basics – points, lines and polygons
# ## What you will learn
# - What vector data are: points (gauges), lines (rivers) and polygons (catchments, states)
# - Reading GeoJSON and shapefiles with GeoPandas, and looking at their attribute tables
# - Coordinate reference systems (CRS): latitude–longitude against UTM metres, and reprojecting
# - Making points from a table of latitudes and longitudes
# - Clip, buffer, dissolve and spatial join – the everyday GIS tools, in Python
# - A first clean map of Karnataka with rivers, cities and gauges
#
# **Data:** Natural Earth (public domain). The India boundary uses Natural Earth's **India point-of-view** version,
# which follows the boundary claimed by India.

# %% [markdown]
# > **Important for publishing in India.** Maps showing India's external boundary that are published in India must follow the boundary of the
# > **Survey of India**. For a thesis or an Indian journal, use the official boundary from the Survey of India (for example the
# > Survey of India's online maps portal or the data from Bharatmaps / NRSC Bhuvan), and add the note your institution or journal asks for.
# > The Natural Earth India-view layer used here is good for learning, but check it against the official map before you publish.

# %%
import geopandas as gpd
from shapely.geometry import Point, box
states = gpd.read_file(DATA + "maps/india-states.geojson")
india = gpd.read_file(DATA + "maps/india-boundary-india-view.geojson")
rivers = gpd.read_file(DATA + "maps/rivers-south-asia.geojson")
places = gpd.read_file(DATA + "maps/places-india.geojson")
print(states.crs)
states.head()

# %% [markdown]
# ## 1. A GeoDataFrame is a table with a geometry column
# Every row is one feature; the `geometry` column holds its shape. You can filter it like any pandas table.

# %%
kar = states[states["Name"] == "Karnataka"]
print(type(kar.geometry.iloc[0]).__name__, "with bounds", [round(v, 2) for v in kar.total_bounds])
fig, ax = plt.subplots(figsize=(SINGLE, SINGLE), layout="constrained")
states.plot(ax=ax, color="0.92", edgecolor="0.6", lw=0.3)
kar.plot(ax=ax, color=COLOURS[1], edgecolor="black", lw=0.6)
ax.set_xlabel("Longitude (°E)"); ax.set_ylabel("Latitude (°N)")
plt.show()

# %% [markdown]
# ## 2. Coordinate reference systems (CRS)
# - **EPSG:4326** (WGS 84): longitude and latitude in **degrees**. Good for storing data, bad for measuring: one degree of longitude
#   is 111 km at the equator but less further north.
# - **UTM** (for example **EPSG:32643**, UTM zone 43N, which covers Karnataka and most of the west coast): coordinates in **metres**.
#   Use it to measure areas, lengths and distances, and to draw scale bars.
#
# Always reproject (`to_crs`) before measuring.

# %%
print("Area in 'square degrees' (meaningless):", round(float(kar.area.iloc[0]), 2))
kar_utm = kar.to_crs(32643)
print(f"Area of Karnataka in UTM 43N: {kar_utm.area.iloc[0] / 1e6:,.0f} km²  (official figure: 191,791 km²)")

# %% [markdown]
# ## 3. Points from a table of coordinates
# Gauge lists usually come as a table with latitude and longitude. `gpd.points_from_xy` turns them into points.
# (These coordinates are approximate, for teaching.)

# %%
gauges = pd.DataFrame({"Gauge": ["Gerusoppa (Sharavati)", "Bantwal (Netravati)", "Supa (Kali)", "Honnali (Tungabhadra)", "Kollegal (Cauvery)"],
                       "Longitude": [74.65, 75.03, 74.53, 75.65, 77.10], "Latitude": [14.24, 12.89, 15.27, 14.25, 12.15]})
g = gpd.GeoDataFrame(gauges, geometry=gpd.points_from_xy(gauges["Longitude"], gauges["Latitude"]), crs="EPSG:4326")
g

# %% [markdown]
# ## 4. Everyday GIS tools
# - **clip**: cut one layer to the shape of another (rivers inside Karnataka)
# - **buffer**: a zone around features (10 km around each gauge; buffer in metres, so in UTM)
# - **spatial join**: which state is each gauge in?
# - **dissolve**: merge polygons that share a value (here, all southern states into one region)

# %%
riv_k = gpd.clip(rivers, kar)
buf = g.to_crs(32643).buffer(10_000).to_crs(4326)
joined = gpd.sjoin(g, states[["Name", "geometry"]], how="left", predicate="within")
print(joined[["Gauge", "Name"]].rename(columns={"Name": "State"}).to_string(index=False))
south = states[states["Name"].isin(["Karnataka", "Kerala", "Tamil Nadu", "Andhra Pradesh", "Telangana", "Goa"])].assign(Region="South").dissolve("Region")
print("Rivers inside Karnataka:", sorted(riv_k["Name"].dropna().unique()))

# %% [markdown]
# ## 5. A first clean map of Karnataka
# Layers are drawn in order: background first, then polygons, lines, points, and finally labels.

# %%
fig, ax = plt.subplots(figsize=(SINGLE, 1.15 * SINGLE), layout="constrained")
ax.set_facecolor("#dcecf5")                                          # the sea
gpd.read_file(DATA + "maps/south-asia-countries-india-view.geojson").plot(ax=ax, color="#f2efe9", edgecolor="0.5", lw=0.4)
states.plot(ax=ax, facecolor="none", edgecolor="0.6", lw=0.4)
kar.plot(ax=ax, facecolor="#fbf6e9", edgecolor="black", lw=0.9)
riv_k.plot(ax=ax, color=COLOURS[0], lw=0.9)
buf.plot(ax=ax, facecolor="none", edgecolor=COLOURS[3], lw=0.6, ls="--")
g.plot(ax=ax, marker="^", color=COLOURS[3], edgecolor="black", markersize=28, zorder=5, label="Gauge (approximate)")
big = places[(places["State"] == "Karnataka") & (places["Population"] > 400_000)]
big.plot(ax=ax, marker="o", color="black", markersize=8, zorder=5)
for _, r in big.iterrows():
    ax.annotate(r["Name"], (r.geometry.x, r.geometry.y), xytext=(3, 3), textcoords="offset points", fontsize=7)
xmin, ymin, xmax, ymax = kar.total_bounds
ax.set_xlim(xmin - 0.3, xmax + 0.3); ax.set_ylim(ymin - 0.3, ymax + 0.3)
ax.set_xlabel("Longitude (°E)"); ax.set_ylabel("Latitude (°N)")
fk.north_arrow(ax, x=0.92, y=0.93)
fk.scale_bar(ax, 100, crs_is_metres=False, lat=15, x=0.68, y=0.04)
ax.legend(loc="lower left", fontsize=7, frameon=True)
plt.show()

# %% [markdown]
# Notice the scale bar uses `crs_is_metres=False` and a latitude: in degree coordinates, one km is a different number of
# degrees at different latitudes. In Lesson 9 we draw the study area map in UTM metres, which is more accurate.
#
# ## 6. Saving vector data
# GeoPackage (`.gpkg`) is a modern single-file format; shapefiles are still common. Column names in shapefiles are limited to 10 characters.

# %%
g.to_file("gauges.gpkg", driver="GPKG")
g.to_file("gauges.geojson", driver="GeoJSON")
riv_k.to_file("rivers_karnataka.shp")
print("Saved gauges.gpkg, gauges.geojson and rivers_karnataka.shp")

# %% [markdown]
# ## 7. Your own shapefile
# Upload all the parts of a shapefile (`.shp`, `.shx`, `.dbf`, `.prj`) to Colab, or zip them, and read with `gpd.read_file("my_catchment.shp")`.
# If the `.prj` file is missing, GeoPandas does not know the CRS; set it with `gdf.set_crs(4326)` only if you are **sure** what it is.
#
# ## Exercises
# 1. Make the same map for **Kerala**, with its rivers and cities above 200 000 people.
# 2. Which gauge is closest to Mangaluru? (Hint: reproject both to UTM and use `.distance()`.)
# 3. Compute the length (km) of each river inside Karnataka and show it as a horizontal bar chart.
