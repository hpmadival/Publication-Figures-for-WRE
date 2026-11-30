# %% [markdown]
# # Lesson 11: Maps of gridded climate data (rainfall, temperature, reanalysis)
# ## What you will learn
# - Opening NetCDF gridded data with `xarray` (the same format as IMD, ERA5, CHIRPS and climate-model output)
# - Mean maps with `pcolormesh`, labelled contour lines and a map projection with cartopy
# - Anomaly maps with a diverging colour map centred on zero
# - Seasonal small multiples with one shared colour bar
# - A time series for one grid cell and for an area average, and a Hovmöller (time–longitude) diagram
# - **IMD gridded rainfall for India** with `imdlib`, on the India boundary, with rainfall classes
#
# **Data:** NCEP reanalysis air temperature over North America, 2013–2014, 4 times a day (NOAA PSL; the xarray tutorial dataset).
# January 2014 had a famous cold-air outbreak (the "polar vortex"), which shows up clearly in the anomaly map.

# %%
import xarray as xr
import geopandas as gpd
import cartopy.crs as ccrs
from cmcrameri import cm as ccm
ds = xr.open_dataset(fk.fetch(DATA + "gridded/ncep-air-temperature-2013-2014.nc"))
ds = ds.assign_coords(lon=ds.lon - 360)                # 200 to 330 °E  →  −160 to −30 (°W is negative)
t = ds["air"] - 273.15                                # Kelvin → °C
t.attrs["units"] = "°C"
print(t)

# %% [markdown]
# **xarray** keeps the coordinates (time, lat, lon) with the data, so `t.mean("time")` or `t.sel(time="2014-01")` just work.
#
# ## 1. A mean map with contour lines

# %%
states = gpd.read_file(DATA + "maps/usa-states.geojson")
world = gpd.read_file(DATA + "maps/world-countries-110m.geojson")
mean = t.mean("time")
fig, ax = plt.subplots(figsize=(ONE_HALF, 0.6 * ONE_HALF), layout="constrained")
im = ax.pcolormesh(mean.lon, mean.lat, mean, cmap=ccm.batlow, shading="nearest", vmin=-25, vmax=30)
cs = ax.contour(mean.lon, mean.lat, mean, levels=range(-20, 31, 10), colors="black", linewidths=0.5)
ax.clabel(cs, fmt="%d °C", fontsize=7)
world.boundary.plot(ax=ax, color="white", lw=0.6)
ax.set_xlim(float(mean.lon.min()), float(mean.lon.max())); ax.set_ylim(float(mean.lat.min()), float(mean.lat.max()))
ax.set_xlabel("Longitude (°)"); ax.set_ylabel("Latitude (°)")
fig.colorbar(im, ax=ax, label="Mean air temperature, 2013–2014 (°C)", shrink=0.85)
plt.show()

# %% [markdown]
# ## 2. A proper map projection
# For large areas, a **Lambert conformal conic** projection (used for India and the USA) looks right; plain lat–lon looks stretched.
# With cartopy you give the data's coordinate system with `transform=ccrs.PlateCarree()`.

# %%
proj = ccrs.LambertConformal(central_longitude=-100, standard_parallels=(33, 45))
pc = ccrs.PlateCarree()
fig = plt.figure(figsize=(ONE_HALF, 0.65 * ONE_HALF), layout="constrained")
ax = fig.add_subplot(projection=proj)
ax.set_extent([-125, -66, 22, 52], crs=pc)
im = ax.pcolormesh(mean.lon, mean.lat, mean, transform=pc, cmap=ccm.batlow, shading="nearest", vmin=-10, vmax=30)
ax.add_geometries(states.geometry, crs=pc, facecolor="none", edgecolor="white", lw=0.4)
ax.add_geometries(world.geometry, crs=pc, facecolor="none", edgecolor="black", lw=0.6)
gl = ax.gridlines(draw_labels=True, x_inline=False, y_inline=False, lw=0.3, color="0.5", ls=":")
fk.tidy_gridlines(gl, (-125, -66), (22, 52), n=4, size=8)
fig.colorbar(im, ax=ax, orientation="horizontal", shrink=0.6, pad=0.03, label="Mean air temperature (°C)", extend="both")
plt.show()

# %% [markdown]
# ## 3. An anomaly map: the January 2014 cold outbreak
# Anomaly = the value for a period minus the normal value. Use a **diverging** colour map with **symmetric** limits (−15 to +15).

# %%
event = t.sel(time=slice("2014-01-05", "2014-01-08")).mean("time")
normal = t.sel(time=t["time.month"] == 1).mean("time")
anom = event - normal
fig = plt.figure(figsize=(ONE_HALF, 0.65 * ONE_HALF), layout="constrained")
ax = fig.add_subplot(projection=proj); ax.set_extent([-125, -66, 22, 52], crs=pc)
im = ax.pcolormesh(anom.lon, anom.lat, anom, transform=pc, cmap=ccm.vik, vmin=-15, vmax=15, shading="nearest")
ax.add_geometries(states.geometry, crs=pc, facecolor="none", edgecolor="0.3", lw=0.3)
ax.add_geometries(world.geometry, crs=pc, facecolor="none", edgecolor="black", lw=0.6)
fig.colorbar(im, ax=ax, orientation="horizontal", shrink=0.6, pad=0.03, extend="both",
             label="Air temperature anomaly, 5–8 January 2014 (°C)")
plt.show()

# %% [markdown]
# ## 4. Seasonal small multiples with one colour bar
# `groupby("time.season")` gives the four seasons. One shared colour scale makes the panels comparable.

# %%
seas = t.groupby("time.season").mean("time").sel(season=["DJF", "MAM", "JJA", "SON"])
names = {"DJF": "December–February", "MAM": "March–May", "JJA": "June–August", "SON": "September–November"}
fig, axes = plt.subplots(2, 2, figsize=(DOUBLE, 0.55 * DOUBLE), subplot_kw=dict(projection=proj), layout="constrained")
for ax, s in zip(axes.flat, seas.season.values):
    ax.set_extent([-125, -66, 22, 52], crs=pc)
    im = ax.pcolormesh(seas.lon, seas.lat, seas.sel(season=s), transform=pc, cmap=ccm.batlow, vmin=-20, vmax=35, shading="nearest")
    ax.add_geometries(world.geometry, crs=pc, facecolor="none", edgecolor="black", lw=0.5)
    ax.set_title(names[s], fontsize=10, fontweight="normal")
fig.colorbar(im, ax=axes, shrink=0.7, label="Mean air temperature (°C)", extend="both")
fk.panel_labels(axes, color="white")
plt.show()

# %% [markdown]
# ## 5. Time series: one cell and an area average
# For an **area average** on a lat–lon grid, weight each row by cos(latitude), because cells near the pole are smaller.

# %%
cell = t.sel(lat=40, lon=-105, method="nearest").resample(time="1D").mean()
box = t.sel(lat=slice(50, 30), lon=slice(-110, -80))
w = np.cos(np.deg2rad(box.lat))
area_mean = box.weighted(w).mean(("lat", "lon")).resample(time="1D").mean()
fig, ax = plt.subplots(figsize=(DOUBLE, 0.3 * DOUBLE), layout="constrained")
ax.plot(cell.time, cell, lw=0.7, color="0.5", label="One cell (40 °N, 105 °W)")
ax.plot(area_mean.time, area_mean, lw=1.2, color=COLOURS[0], label="Area average, 30–50 °N, 80–110 °W (area-weighted)")
ax.set_ylabel("Daily air temperature (°C)"); ax.set_xlabel("Date"); ax.legend(loc="lower center", fontsize=8, ncols=2)
plt.show()

# %% [markdown]
# ## 6. Hovmöller diagram: time against longitude
# Average over a band of latitude and plot time on one axis and longitude on the other. Moving weather systems appear as diagonal stripes.

# %%
band = t.sel(lat=slice(45, 35), time=slice("2014-01-01", "2014-02-28")).mean("lat")
fig, ax = plt.subplots(figsize=(SINGLE, 1.1 * SINGLE), layout="constrained")
im = ax.pcolormesh(band.lon, band.time, band, cmap=ccm.vik, shading="nearest", vmin=-25, vmax=25)
ax.set_xlabel("Longitude (°)"); ax.set_ylabel("Date (2014)")
ax.yaxis.set_major_locator(mpl.dates.DayLocator(bymonthday=[1, 15])); ax.yaxis.set_major_formatter(mpl.dates.DateFormatter("%d %b"))
fig.colorbar(im, ax=ax, label="Air temperature, 35–45 °N (°C)", orientation="horizontal", pad=0.02)
plt.show()

# %% [markdown]
# ## 7. India: IMD gridded rainfall with imdlib
# IMD gives daily rainfall on a 0.25° grid from 1901. This section downloads one year (about 20 MB) from the IMD server,
# so it is **switched off by default**. Set `RUN_IMD = True` in Colab to run it.
#
# The map uses the IMD **annual** rainfall classes (you can change them) and the India boundary.

# %%
RUN_IMD = False
YEAR = 2023
india = gpd.read_file(DATA + "maps/india-boundary-india-view.geojson")
india_states = gpd.read_file(DATA + "maps/india-states.geojson")
if RUN_IMD:
    os.system("pip -q install imdlib")
    import imdlib as imd
    rain = imd.get_data("rain", YEAR, YEAR, fn_format="yearwise", file_dir="imd").get_xarray()["rain"]
    rain = rain.where(rain >= 0)                               # −999 = no data
    annual = rain.sum("time", min_count=300)
    from matplotlib.colors import BoundaryNorm
    bounds = [0, 250, 500, 750, 1000, 1500, 2000, 3000, 4000, 6000]
    cmap = ccm.batlow_r.resampled(len(bounds) - 1)
    fig, ax = plt.subplots(figsize=(SINGLE * 1.2, SINGLE * 1.35), layout="constrained")
    im = ax.pcolormesh(annual.lon, annual.lat, annual, cmap=cmap, norm=BoundaryNorm(bounds, cmap.N), shading="nearest")
    india_states.boundary.plot(ax=ax, color="white", lw=0.3)
    india.boundary.plot(ax=ax, color="black", lw=0.7)
    ax.set_xlim(66, 98); ax.set_ylim(6, 38); ax.set_aspect("equal")
    ax.set_xlabel("Longitude (°E)"); ax.set_ylabel("Latitude (°N)")
    fk.north_arrow(ax, x=0.9, y=0.93); fk.scale_bar(ax, 500, crs_is_metres=False, lat=20, x=0.55, y=0.05)
    fig.colorbar(im, ax=ax, shrink=0.75, ticks=bounds, label=f"Annual rainfall {YEAR} (mm)")
    fk.save(fig, f"Figure IMD annual rainfall {YEAR}")
    plt.show()
else:
    print("IMD section switched off. Set RUN_IMD = True to download and map IMD rainfall.")

# %% [markdown]
# ## Exercises
# 1. Make the anomaly map for 1–4 July 2013 against the July mean.
# 2. Add contour lines of the anomaly at −10, −5, 5 and 10 °C to Section 3.
# 3. (With IMD data) map the June–September (monsoon) rainfall as a percentage of the annual total.
