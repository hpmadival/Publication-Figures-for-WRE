# Course data

Small, open datasets used by the notebooks. They are loaded straight from this GitHub folder.

## maps/ (Natural Earth, public domain)

From [Natural Earth](https://www.naturalearthdata.com) (1:10 million, via the natural-earth-vector repository). Natural Earth is in the public domain.

| File | Content |
|---|---|
| `india-boundary-india-view.geojson` | India's boundary from Natural Earth's **India point-of-view** layer (the boundary as claimed by India) |
| `south-asia-countries-india-view.geojson` | Countries of South Asia, India point of view |
| `india-states.geojson` | States and union territories of India |
| `rivers-south-asia.geojson`, `lakes-south-asia.geojson` | Major rivers and lakes |
| `places-india.geojson` | Cities and towns of India with population |
| `usa-states.geojson` | The 48 conterminous US states (for the CAMELS maps) |
| `world-countries-110m.geojson` | World countries, 1:110 million |

**Maps of India for publication:** maps published in India must show the external boundary of India as given by the **Survey of India**.
Natural Earth is fine for learning, but use the official Survey of India boundary in a thesis or paper, and check your journal's rules.

## camels-us/

Four CAMELS catchments (daily data, 2000 to 2003) and the attributes of all 671 CAMELS catchments.
Newman et al. (2015) and Addor et al. (2017), Hydrology and Earth System Sciences; subset from the NeuralHydrology test data (BSD 3-Clause).
Columns: Date, Rain (mm/day), Tmax and Tmin (°C), Solar (W/m²), VapourPressure (Pa), DayLength (s), Discharge (m³/s), Flow (mm/day).

## knmi-debilt/

Daily rainfall and reference evaporation (mm) at De Bilt, the Netherlands (KNMI station 260), 1980 to 2020, via the Pastas example data (MIT).

## gridded/

`ncep-air-temperature-2013-2014.nc`: NCEP/NCAR reanalysis air temperature (K) over North America, 2.5° grid, 4 times a day, 2013–2014.
Source: NOAA Physical Sciences Laboratory, distributed as the xarray tutorial dataset (pydata/xarray-data).

## Downloaded by the notebooks (not stored here)

- **Copernicus DEM GLO-90** (Lessons 8, 9, 13), from the public Amazon Web Services copy. © DLR e.V. 2010–2014 and © Airbus Defence and Space GmbH 2014–2018, provided under COPERNICUS by the European Union and ESA.
- **IMD gridded rainfall** (Lesson 11, optional), from the India Meteorological Department through the `imdlib` package.
