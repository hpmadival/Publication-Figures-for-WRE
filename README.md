# Publication-Figures-for-WRE: publication-ready charts, plots and maps for Water Resources Engineering and Hydrology

An A-to-Z Google Colab course that teaches you how to make the figures a hydrology paper or thesis needs: hydrographs, flow duration curves, recession plots, frequency plots, Taylor diagrams, multi-panel results figures, **study area maps**, maps of many catchments, and maps of gridded climate data. Everything is ready for a journal or an examiner without any editing afterwards.

Every lesson uses **real data**, explains each step in plain English, and follows the same rules: figures drawn at their final printed size (90, 140 or 190 mm), Times New Roman, bold axis titles with units, colour-blind-safe colours, no overlapping text, and saved as 600 dpi PNG and vector PDF.

<p>
<img src="docs/hydrograph-and-hyetograph.png" height="170"> <img src="docs/observed-and-predicted.png" height="170"> <img src="docs/recession-plot.png" height="170"> <img src="docs/gumbel-plot.png" height="170">
</p>
<p>
<img src="docs/results-layout.png" height="190"> <img src="docs/taylor-diagram.png" height="190"> <img src="docs/flow-duration-curves.png" height="190">
</p>
<p>
<img src="docs/baseflow-index-map.png" height="190"> <img src="docs/temperature-anomaly-map.png" height="190">
</p>

## Lessons

| No. | Lesson | You will learn | Open |
|---|---|---|---|
| 0 | What makes a figure publication-ready? | journal rules (size, dpi, fonts, formats), before and after, the `figkit` helpers, a checklist | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/hpmadival/Publication-Figures-for-WRE/blob/main/notebooks/00-what-makes-a-figure-publication-ready.ipynb) |
| 1 | Time series and hydrographs | date axes, log axes, hydrograph with hyetograph, flood events, calibration and validation periods, long-term trends | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/hpmadival/Publication-Figures-for-WRE/blob/main/notebooks/01-time-series-and-hydrographs.ipynb) |
| 2 | Distributions and comparisons | histograms, box and violin plots with n, flow duration curves, ECDF, bars with error bars | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/hpmadival/Publication-Figures-for-WRE/blob/main/notebooks/02-distributions-and-comparisons.ipynb) |
| 3 | Relationships, scatter and regression | observed against predicted with scores, confidence bands, hexbin density, Budyko plot, correlation matrix | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/hpmadival/Publication-Figures-for-WRE/blob/main/notebooks/03-relationships-scatter-and-regression.ipynb) |
| 4 | Special plots used in hydrology | recession plot with binned medians, Gumbel plot with bootstrap band, trend figure, raster hydrograph, Taylor diagram, polar regime plot | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/hpmadival/Publication-Figures-for-WRE/blob/main/notebooks/04-hydrology-special-plots.ipynb) |
| 5 | Multi-panel figures and layouts | shared axes, `subplot_mosaic`, GridSpec, one colour bar and one legend for many panels, insets, size check | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/hpmadival/Publication-Figures-for-WRE/blob/main/notebooks/05-multi-panel-layouts.ipynb) |
| 6 | Colour that works for everyone | sequential, diverging and qualitative colour maps, why not jet, Crameri colour maps, colour-blind simulation, greyscale test | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/hpmadival/Publication-Figures-for-WRE/blob/main/notebooks/06-colour-that-works-for-everyone.ipynb) |
| 7 | Spatial data basics: vector | GeoPandas, coordinate systems and UTM, points from a table, clip, buffer, spatial join, a map of Karnataka | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/hpmadival/Publication-Figures-for-WRE/blob/main/notebooks/07-spatial-data-basics-vector.ipynb) |
| 8 | Raster data, DEM and catchment delineation | download the Copernicus DEM, hillshade, slope, delineate a catchment and its rivers with pysheds, hypsometric curve | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/hpmadival/Publication-Figures-for-WRE/blob/main/notebooks/08-spatial-data-basics-raster-and-dem.ipynb) |
| 9 | **The study area map** | shaded relief in UTM, catchment, rivers, outlet, graticule, scale bar, north arrow, legend, India locator inset, caption | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/hpmadival/Publication-Figures-for-WRE/blob/main/notebooks/09-the-study-area-map.ipynb) |
| 10 | Thematic maps of many catchments | equal-area projections, continuous and classified colours, proportional symbols, small multiples, error maps, cluster maps | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/hpmadival/Publication-Figures-for-WRE/blob/main/notebooks/10-thematic-maps-of-catchment-attributes.ipynb) |
| 11 | Maps of gridded climate data | xarray and NetCDF, projections with cartopy, anomaly maps, seasonal panels, area averages, Hovmöller diagram, IMD rainfall map of India | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/hpmadival/Publication-Figures-for-WRE/blob/main/notebooks/11-gridded-climate-maps.ipynb) |
| 12 | Interactive figures, slides and posters | Plotly, Folium web maps, one figure for paper, slide and poster, PNG, TIFF, PDF, SVG, EPS, graphical abstracts | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/hpmadival/Publication-Figures-for-WRE/blob/main/notebooks/12-interactive-figures-slides-and-posters.ipynb) |
| 13 | **Template: your own study area map** | type your outlet (or upload your boundary) and get a finished study area map, boundary files and catchment facts | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/hpmadival/Publication-Figures-for-WRE/blob/main/notebooks/13-template-your-own-study-area.ipynb) |

## How to take the course

1. Click **Open in Colab** for a lesson, then **File → Save a copy in Drive**.
2. Run the **setup cell** first. In Colab it installs the mapping tools (cartopy, rasterio, pysheds and others), installs Times New Roman, and downloads `figkit.py`.
3. Read each text cell and run each code cell with **Shift + Enter**. Try the exercises at the end.

## `figkit.py`: the helper module

All lessons share one small file of helpers, explained in Lesson 0. You can also use it in your own work:

| Function | What it does |
|---|---|
| `pub_style()` | sets the publication style (fonts, sizes, ticks, colours, 600 dpi) for every figure |
| `SINGLE`, `ONE_HALF`, `DOUBLE` | journal widths of 90, 140 and 190 mm, in inches |
| `panel_labels(axes)` | writes (a), (b), (c) on the panels |
| `save(fig, "Figure 3 Name")` | saves PNG and PDF (or TIFF, SVG, EPS) |
| `one_to_one(ax, x, y)` | square axes with equal limits and a 1:1 line |
| `north_arrow(ax)`, `scale_bar(ax, km)` | map furniture |
| `copernicus_dem(w, s, e, n)` | downloads and joins Copernicus GLO-90 DEM tiles for any box |
| `delineate(dem, lon, lat)` | catchment boundary, river network and snapped outlet from a DEM |
| `study_area_map(...)` | the complete study area map with an India inset |

## Maps of India

The India boundary in `data/maps` comes from Natural Earth's **India point-of-view** layer. **Maps published in India must show India's external boundary as given by the Survey of India.** Use the official boundary for a thesis or paper; the lessons show where to swap it in.

## Repository layout

```
notebooks/   the 14 Colab notebooks
figkit.py    helper functions used by every notebook
data/        maps, CAMELS and KNMI data, gridded data (sources in data/README.md)
docs/        example figures shown on this page
tools/       lesson source files and the script that builds the notebooks
```

## Tested

All 14 notebooks were run from top to bottom (Python 3.13, Matplotlib 3.11, GeoPandas 1.2, cartopy 0.26, pysheds 0.5). Two downloads cannot be reached from the test machine and were replaced there by a stand-in: the **Copernicus DEM tiles** (Lessons 8, 9 and 13) and the optional **IMD download** (Lesson 11, switched off by default). Both download normally in Colab. When you first run Lesson 8, check the delineated catchment area against the published area for your gauge, as the lesson explains.

## The course series

Five free, A-to-Z courses for Water Resources Engineering and Hydrology students, all on real data:

| Repository | Course | Runs in |
|---|---|---|
| [Excel-for-WRE](https://github.com/hpmadival/Excel-for-WRE) | Microsoft Excel for hydrology (12 workbooks) | Excel |
| [Python-ML-for-WRE](https://github.com/hpmadival/Python-ML-for-WRE) | Python and Machine Learning for hydrology (14 notebooks) | Google Colab |
| [Statistics-for-WRE](https://github.com/hpmadival/Statistics-for-WRE) | Statistics for hydrology, explained and applied in Python (14 notebooks) | Google Colab |
| [GEE-for-WRE](https://github.com/hpmadival/GEE-for-WRE) | JavaScript for Google Earth Engine (16 scripts) | Earth Engine Code Editor |
| [Publication-Figures-for-WRE](https://github.com/hpmadival/Publication-Figures-for-WRE) | Publication-ready charts, plots and maps (14 notebooks) | Google Colab |

## Author

Harshit Prakash Madival, M.Tech. (Water Resources Engineering and Management), Department of Water Resources and Ocean Engineering, NITK Surathkal.
Suggestions and corrections are welcome as GitHub issues.

## Licence

Code, notebooks and teaching text: MIT (see LICENSE). The data keep their original licences, listed in `data/README.md`.
