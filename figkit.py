"""figkit: small helpers for publication-ready hydrology figures and maps.

Used by every notebook of the Publication-Figures-for-WRE course. Lesson 0 explains each part.
"""
import math
import os
import sys

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np

# ------------------------------------------------------------------ sizes and colours
MM = 1 / 25.4                      # one millimetre in inches
SINGLE = 90 * MM                   # one journal column (Elsevier, Springer, Wiley: about 84 to 90 mm)
ONE_HALF = 140 * MM                # one and a half columns
DOUBLE = 190 * MM                  # full page width

# Okabe–Ito: a colour set that people with colour-vision deficiency can tell apart
OKABE_ITO = {"blue": "#0072B2", "orange": "#E69F00", "green": "#009E73", "vermillion": "#D55E00",
             "purple": "#CC79A7", "sky": "#56B4E9", "yellow": "#F0E442", "black": "#000000"}
COLOURS = list(OKABE_ITO.values())


def install_times_new_roman():
    """In Colab, install Microsoft core fonts so Times New Roman is available."""
    if "google.colab" in sys.modules:
        os.system("apt-get -qq install -y ttf-mscorefonts-installer > /dev/null 2>&1")
        from matplotlib import font_manager
        font_manager._load_fontmanager(try_read_cache=False)


def pub_style(font="Times New Roman", base=10):
    """Set a publication style for every figure that follows."""
    mpl.rcParams.update({
        "font.family": "serif" if font in ("Times New Roman", "Times") else "sans-serif",
        "font.serif": [font, "Times", "DejaVu Serif"],
        "font.sans-serif": [font, "Arial", "Helvetica", "DejaVu Sans"],
        "mathtext.fontset": "stix",
        "font.size": base,
        "axes.labelsize": base + 2, "axes.labelweight": "bold",
        "axes.titlesize": base + 2, "axes.titleweight": "bold",
        "xtick.labelsize": base, "ytick.labelsize": base, "legend.fontsize": base,
        "xtick.direction": "in", "ytick.direction": "in", "xtick.top": True, "ytick.right": True,
        "xtick.minor.visible": False, "ytick.minor.visible": False,
        "axes.linewidth": 0.8, "lines.linewidth": 1.2,
        "axes.prop_cycle": mpl.cycler(color=COLOURS),
        "legend.frameon": False,
        "figure.dpi": 110,
        "savefig.dpi": 600, "savefig.bbox": "tight", "savefig.facecolor": "white", "savefig.pad_inches": 0.03,
        "date.converter": "concise",
        "pdf.fonttype": 42, "ps.fonttype": 42, "svg.fonttype": "none",   # keep text editable in PDF, EPS and SVG
    })


def panel_labels(axes, x=0.02, y=0.97, style="({})", size=12, inside=True, **kw):
    """Write (a), (b), (c)... in the top-left corner of each axes."""
    axes = np.atleast_1d(axes).ravel() if not isinstance(axes, dict) else list(axes.values())
    for i, ax in enumerate(axes):
        ax.text(x, y, style.format(chr(97 + i)), transform=ax.transAxes, fontsize=size, fontweight="bold",
                va="top", ha="left", **kw)


def save(fig, name, formats=("png", "pdf")):
    """Save a figure in several formats. Use a plain name, e.g. 'Figure 3 Study area'."""
    for f in formats:
        kw = {"pil_kwargs": {"compression": "tiff_lzw"}} if f in ("tif", "tiff") else {}
        fig.savefig(f"{name}.{f}", **kw)
    print("Saved:", ", ".join(f"{name}.{f}" for f in formats))


def one_to_one(ax, x, y, pad=0.05, **kw):
    """Square axes with equal limits and a dashed 1:1 line (for observed against predicted)."""
    lo = min(np.nanmin(x), np.nanmin(y)); hi = max(np.nanmax(x), np.nanmax(y))
    span = hi - lo; lo, hi = lo - pad * span, hi + pad * span
    ax.plot([lo, hi], [lo, hi], ls="--", color="grey", lw=0.8, zorder=0, **kw)
    ax.set_xlim(lo, hi); ax.set_ylim(lo, hi); ax.set_aspect("equal")


# ------------------------------------------------------------------ maps
def north_arrow(ax, x=0.93, y=0.90, size=0.08, text="N", fontsize=12):
    """A simple north arrow in axes coordinates (for maps where north is up)."""
    ax.annotate(text, xy=(x, y), xytext=(x, y - size), xycoords="axes fraction", ha="center", va="center",
                fontsize=fontsize, fontweight="bold",
                arrowprops=dict(facecolor="black", edgecolor="black", width=3, headwidth=9, headlength=9))


def scale_bar(ax, length_km, x=0.06, y=0.06, crs_is_metres=True, lat=None, height=0.012, fontsize=9):
    """A black-and-white scale bar. Works on axes in metres (UTM) or degrees (give lat)."""
    x0, x1 = ax.get_xlim(); y0, y1 = ax.get_ylim()
    if crs_is_metres:
        width = length_km * 1000
    else:
        width = length_km / (111.32 * math.cos(math.radians(lat)))
    bx = x0 + x * (x1 - x0); by = y0 + y * (y1 - y0); h = height * (y1 - y0)
    half = width / 2
    ax.add_patch(mpl.patches.Rectangle((bx, by), half, h, facecolor="black", edgecolor="black", lw=0.6, zorder=20))
    ax.add_patch(mpl.patches.Rectangle((bx + half, by), half, h, facecolor="white", edgecolor="black", lw=0.6, zorder=20))
    for xx, lab in [(bx, "0"), (bx + width, f"{length_km:g} km")]:
        ax.text(xx, by + 1.8 * h, lab, ha="center", va="bottom", fontsize=fontsize, zorder=20)


def nice_ticks(lo, hi, n=4):
    """About n round-numbered tick positions between lo and hi (for map graticules)."""
    span = hi - lo
    for step in [0.05, 0.1, 0.2, 0.25, 0.5, 1, 2, 5, 10, 20]:
        if span / step <= n:
            break
    return list(np.arange(math.ceil(lo / step) * step, hi + 1e-9, step).round(6))


def tidy_gridlines(gl, lon_range, lat_range, n=4, size=9):
    """Fewer, round-numbered graticule labels on the left and bottom only."""
    import matplotlib.ticker as mticker
    gl.xlocator = mticker.FixedLocator(nice_ticks(*lon_range, n))
    gl.ylocator = mticker.FixedLocator(nice_ticks(*lat_range, n))
    gl.top_labels = gl.right_labels = False
    gl.xlabel_style = {"size": size, "rotation": 0}
    gl.ylabel_style = {"size": size, "rotation": 0}


def hillshade(z, dx, dy, azimuth=315, altitude=45):
    """Shaded relief (0 to 1) from an elevation array. dx, dy: cell size in metres."""
    gy, gx = np.gradient(z, dy, dx)
    slope = np.pi / 2 - np.arctan(np.hypot(gx, gy))
    aspect = np.arctan2(-gx, gy)
    az, alt = np.radians(360 - azimuth + 90), np.radians(altitude)
    shade = np.sin(alt) * np.sin(slope) + np.cos(alt) * np.cos(slope) * np.cos(az - aspect)
    return np.clip(shade, 0, 1)


def copernicus_dem(west, south, east, north, out="dem.tif"):
    """Download the Copernicus GLO-90 DEM (about 90 m) for a box and save one GeoTIFF.

    Tiles come from the free public copy on Amazon Web Services (no login needed).
    For testing without internet, set the environment variable COURSE_DEM to a local GeoTIFF.
    """
    import rasterio
    from rasterio.merge import merge
    if os.environ.get("COURSE_DEM"):
        return os.environ["COURSE_DEM"]
    srcs = []
    for lat in range(math.floor(south), math.ceil(north)):
        for lon in range(math.floor(west), math.ceil(east)):
            ns, ew = ("N" if lat >= 0 else "S"), ("E" if lon >= 0 else "W")
            name = f"Copernicus_DSM_COG_30_{ns}{abs(lat):02d}_00_{ew}{abs(lon):03d}_00_DEM"
            url = f"https://copernicus-dem-90m.s3.amazonaws.com/{name}/{name}.tif"
            try:
                srcs.append(rasterio.open(url))
            except Exception:
                print("No tile (sea or outside coverage):", name)
    mosaic, transform = merge(srcs, bounds=(west, south, east, north))
    meta = srcs[0].meta.copy()
    meta.update(height=mosaic.shape[1], width=mosaic.shape[2], transform=transform, driver="GTiff", compress="deflate")
    with rasterio.open(out, "w", **meta) as dst:
        dst.write(mosaic)
    for s in srcs:
        s.close()
    print(f"DEM saved: {out} ({mosaic.shape[2]} × {mosaic.shape[1]} cells)")
    return out


def delineate(dem_path, outlet_lon, outlet_lat, snap_threshold=1000, stream_threshold=2000):
    """Catchment boundary and river network upstream of an outlet, from a DEM (uses pysheds).

    Returns (catchment GeoDataFrame, rivers GeoDataFrame, snapped outlet (lon, lat), upstream area km²).
    """
    import geopandas as gpd
    from shapely.geometry import shape
    if not hasattr(np, "in1d"):           # pysheds still calls np.in1d, which NumPy 2.4 removed
        np.in1d = lambda a, b, **kw: np.isin(np.ravel(a), b, **kw)
    from pysheds.grid import Grid
    grid = Grid.from_raster(dem_path)
    dem = grid.read_raster(dem_path)
    filled = grid.resolve_flats(grid.fill_depressions(grid.fill_pits(dem)))
    fdir = grid.flowdir(filled)
    acc = grid.accumulation(fdir)
    x, y = grid.snap_to_mask(acc > snap_threshold, (outlet_lon, outlet_lat))
    catch = grid.catchment(x=x, y=y, fdir=fdir, xytype="coordinate")
    grid.clip_to(catch)
    shapes = [shape(geom) for geom, val in grid.polygonize(grid.view(catch).astype(np.uint8)) if val == 1]
    basin = gpd.GeoDataFrame({"Name": ["Catchment"]}, geometry=[max(shapes, key=lambda s: s.area)], crs="EPSG:4326")
    net = grid.extract_river_network(fdir, grid.view(acc) > stream_threshold)
    rivers = gpd.GeoDataFrame.from_features(net["features"], crs="EPSG:4326")
    area_km2 = float(basin.to_crs(basin.estimate_utm_crs()).area.iloc[0] / 1e6)
    return basin, rivers, (float(x), float(y)), area_km2


def fetch(path, folder="downloads"):
    """Return a local copy of a file: downloads it once if `path` is a web address."""
    if not str(path).startswith("http"):
        return path
    import urllib.request
    os.makedirs(folder, exist_ok=True)
    local = os.path.join(folder, os.path.basename(path))
    if not os.path.exists(local):
        urllib.request.urlretrieve(path, local)
    return local


def year_axis(ax, minor_months=True):
    """One tick label per year (best for narrow panels with several years of daily data)."""
    import matplotlib.dates as mdates
    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    if minor_months:
        ax.xaxis.set_minor_locator(mdates.MonthLocator(bymonth=[4, 7, 10]))


def log_labels(ax, axis="both"):
    """Plain numbers (0.01, 0.1, 1, 10) on log axes, and no crowded minor labels."""
    from matplotlib.ticker import FuncFormatter, NullFormatter
    axes = [ax.xaxis, ax.yaxis] if axis == "both" else [ax.xaxis] if axis == "x" else [ax.yaxis]
    for a in axes:
        a.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
        a.set_minor_formatter(NullFormatter())


def study_area_map(dem_path, catchment, streams=None, outlet=None, name="Study catchment", utm_epsg=32643,
                   india=None, states=None, state_name="Karnataka", places=None, pad_km=8, scalebar_km=20,
                   width=None, cmap=None):
    """A complete study area map: shaded DEM, catchment, rivers, outlet, graticule, scale bar, north arrow,
    and two locator insets (India and the state). Returns the figure. All vector layers in EPSG:4326."""
    import cartopy.crs as ccrs
    import geopandas as gpd
    import rasterio
    from rasterio.features import geometry_mask
    from rasterio.warp import calculate_default_transform, reproject, Resampling
    from matplotlib.lines import Line2D
    width = width or DOUBLE
    if cmap is None:
        from cmcrameri import cm as ccm
        cmap = ccm.bamako_r
    utm = ccrs.epsg(utm_epsg)
    cat_utm = catchment.to_crs(utm_epsg)
    x0, y0, x1, y1 = cat_utm.total_bounds
    p = pad_km * 1000; x0, y0, x1, y1 = x0 - p, y0 - p, x1 + p, y1 + p
    # reproject the DEM to UTM so the map, the hillshade and the scale bar are in metres
    with rasterio.open(dem_path) as src:
        res = 90.0
        tr, w, h = calculate_default_transform(src.crs, f"EPSG:{utm_epsg}", src.width, src.height, *src.bounds, resolution=res)
        z = np.full((h, w), np.nan, dtype="float32")
        reproject(rasterio.band(src, 1), z, src_transform=src.transform, src_crs=src.crs, dst_transform=tr,
                  dst_crs=f"EPSG:{utm_epsg}", resampling=Resampling.bilinear, dst_nodata=np.nan)
    z[z <= 0] = np.nan
    ext = (tr.c, tr.c + tr.a * w, tr.f + tr.e * h, tr.f)
    hs = hillshade(np.nan_to_num(z, nan=0), res, res)
    inside = ~geometry_mask(cat_utm.geometry, (h, w), tr)
    z_in = np.where(inside, z, np.nan)

    fig = plt.figure(figsize=(width, 0.72 * width))
    ax = fig.add_axes([0.06, 0.08, 0.60, 0.86], projection=utm)
    ax.set_extent([x0, x1, y0, y1], crs=utm)
    ax.set_facecolor("#dcecf5")
    ax.imshow(hs, extent=ext, origin="upper", transform=utm, cmap="gray", vmin=0, vmax=1, alpha=0.55, zorder=1)
    im = ax.imshow(z_in, extent=ext, origin="upper", transform=utm, cmap=cmap, vmin=np.nanpercentile(z_in, 1),
                   vmax=np.nanpercentile(z_in, 99), alpha=0.85, zorder=2)
    ax.imshow(np.where(inside, np.nan, hs), extent=ext, origin="upper", transform=utm, cmap="gray", vmin=-0.4, vmax=1.4, alpha=0.6, zorder=2)
    if streams is not None and len(streams):
        ax.add_geometries(streams.to_crs(utm_epsg).geometry, crs=utm, facecolor="none", edgecolor="#1f5fa8", lw=0.7, zorder=4)
    ax.add_geometries(cat_utm.geometry, crs=utm, facecolor="none", edgecolor="black", lw=1.4, zorder=5)
    handles = [Line2D([], [], color="black", lw=1.4, label="Catchment boundary"),
               Line2D([], [], color="#1f5fa8", lw=1.0, label="River network")]
    if outlet is not None:
        ax.plot(*outlet, marker="^", color="#D55E00", mec="black", ms=9, transform=ccrs.PlateCarree(), zorder=6)
        handles.append(Line2D([], [], marker="^", color="#D55E00", mec="black", ls="none", ms=8, label="Outlet (gauge)"))
    if places is not None and len(places):
        pl = places.to_crs(utm_epsg).cx[x0:x1, y0:y1]
        for _, r in pl.iterrows():
            ax.plot(r.geometry.x, r.geometry.y, "o", color="black", ms=3.5, transform=utm, zorder=6)
            ax.text(r.geometry.x + 1200, r.geometry.y + 1200, r["Name"], fontsize=8, transform=utm, zorder=6,
                    bbox=dict(fc="white", ec="none", alpha=0.6, pad=0.5))
        if len(pl):
            handles.append(Line2D([], [], marker="o", color="black", ls="none", ms=4, label="Town"))
    gl = ax.gridlines(crs=ccrs.PlateCarree(), draw_labels=True, lw=0.4, color="0.4", ls=":", zorder=7)
    fr = gpd.GeoSeries([__import__("shapely.geometry", fromlist=["box"]).box(x0, y0, x1, y1)], crs=utm_epsg).to_crs(4326).total_bounds
    tidy_gridlines(gl, (fr[0], fr[2]), (fr[1], fr[3]))
    north_arrow(ax, x=0.93, y=0.92)
    scale_bar(ax, scalebar_km, x=0.05, y=0.05)
    cax = fig.add_axes([0.69, 0.10, 0.018, 0.30])
    cb = fig.colorbar(im, cax=cax); cb.set_label("Elevation (m a.s.l.)", fontsize=10); cb.ax.tick_params(labelsize=9)
    fig.legend(handles=handles, loc="lower left", bbox_to_anchor=(0.785, 0.10), fontsize=9, frameon=False)
    # inset 1: India with the state
    pc = ccrs.PlateCarree()
    if india is not None:
        a1 = fig.add_axes([0.70, 0.56, 0.27, 0.40], projection=pc)
        a1.set_extent([67, 98, 6, 37.5], crs=pc); a1.set_facecolor("#dcecf5")
        a1.add_geometries(india.geometry, crs=pc, facecolor="#f2efe9", edgecolor="black", lw=0.5)
        if states is not None:
            a1.add_geometries(states.geometry, crs=pc, facecolor="none", edgecolor="0.6", lw=0.2)
            st = states[states["Name"] == state_name]
            a1.add_geometries(st.geometry, crs=pc, facecolor="#E69F00", edgecolor="black", lw=0.4)
        a1.add_geometries(catchment.geometry, crs=pc, facecolor="#D55E00", edgecolor="#D55E00", lw=0.8)
        from shapely.geometry import box as sbox
        frame = gpd.GeoSeries([sbox(x0, y0, x1, y1)], crs=utm_epsg).to_crs(4326)       # the main map area
        a1.add_geometries(frame.geometry, crs=pc, facecolor="none", edgecolor="#D55E00", lw=1.0)
        a1.text(0.04, 0.05, "India", transform=a1.transAxes, fontsize=9, fontweight="bold")
        a1.set_xticks([]); a1.set_yticks([])
        from matplotlib.patches import Patch
        a1.legend(handles=[Patch(fc="#E69F00", ec="black", lw=0.4, label=state_name or "State"),
                           Patch(fc="#D55E00", ec="#D55E00", label="Catchment")],
                  loc="lower right", fontsize=7, frameon=True, framealpha=0.9, borderpad=0.3, handlelength=1)
    ax.set_title(name, fontsize=12, fontweight="bold", loc="left")
    return fig
