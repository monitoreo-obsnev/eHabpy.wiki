A **Habitat Functional Type (HFT)** is a type of landscape patch with
homogeneous environmental conditions, as described by the input variables
(vegetation indices, topography, climate, ...). The HFT module of eHabitat+
(`segm_optim` folder):

1. divides each study area, plus a buffer around it, into patches of similar
   conditions (**segments**) at several levels of detail (segmentation
   **thresholds**, by default the nine from 0.1 to 0.9);
2. selects the threshold that best balances the homogeneity inside the
   segments and the differences between neighbouring segments;
3. groups the segments of that threshold into HFTs with a hierarchical
   classification;
4. maps the HFTs and describes them with several plots.

This tutorial covers the HFT module. The similarity of the HFTs in their
ecoregion, the landscape metrics of the similar areas and the THDI
(`similarity.py`, after `run_hft.py`) are in
[Similarity and landscape metrics](Similarity-and-landscape-metrics).

The whole module is two commands, run from the `segm_optim` folder with the
environment activated:

```
python3 setup.py     # once per study area: GRASS project, config.py and palist.csv
python3 run_hft.py   # every step that is needed, in order
```

`run_hft.py` runs these steps, which can also be run one by one:

```
python3 segmentation_pca_par.py  # segments at the thresholds of SEGM_THRESHOLDS (up to the fixed one, if any)
python3 get_mean_median_var.py   # statistics of every segment
python3 moranvar.py              # Moran's I, variance and threshold, then runs
                                 # moranvar_plots.R: HFTs and plots
```

Every step records what it was run with (`run_state.json`), so you never have
to work out which scripts to run again: after changing an option or an input
file, run `python3 run_hft.py` and it runs only the steps affected by the
change and the steps after them. `python3 run_hft.py --status` shows what it
would run and why, without running anything.

The [workflow diagram](How-the-HFT-model-works#a1-workflow-diagram) of the annex shows how the steps
are connected and which files each one reads and writes.

> **Names in the code.** eHabitat was first written for protected areas of the
> WDPA, so in the scripts and file names an area ID is often called `park`,
> `pa` or `wdpaid`, and the threshold index `k` (the position of the threshold
> in `SEGM_THRESHOLDS`: 1 to 9 for 0.1 to 0.9) is sometimes called
> `ecoregion`. They mean the same as *area ID* and *threshold index* in this
> tutorial.

## Folder layout

```
eHabpy/
├── inVars/                        <- your input variables (GeoTIFF)
│   └── <INVARS_FOLDER>/           <- optional: other sets of variables, one subfolder each
│       └── ecoregion/             <- variables of the ecoregions (get_vars_gee.py)
└── segm_optim/                    <- run every command from here
    ├── config.py                  options of the model
    ├── get_vars_gee.py            optional, step 1: variables from Google Earth Engine
    ├── gee_vars.yaml              its recipe
    ├── setup.py                   step 3
    ├── palist.csv                 IDs to process (written by setup.py, step 5)
    ├── run_hft.py                 step 6: runs the steps 7 to 9 that are needed
    ├── segmentation_pca_par.py    step 7
    ├── get_mean_median_var.py     step 8 (uses ehab_segm_core.py)
    ├── moranvar.py                step 9 (runs moranvar_plots.R, which uses CreateRadialPlot.R)
    ├── similarity.py              after step 9: similarity in the ecoregion (runs ../thdi.R and similarity_plots.R)
    ├── hft_compare.R              after step 9: compares the HFTs of several runs (the tables in comparison/)
    ├── comparison/                the hft_means_*.csv tables to compare, and results/ (written by hft_compare.R)
    ├── hft_state.py               records what each step was run with
    ├── run_state.json             that record (written by the scripts)
    ├── pa/                        <- the vector file of your study area
    ├── csv/  shp/  tiffs/         intermediate files (only of the last study area processed)
    └── results/<STUDY_AREA>/      final results, one folder per study area
        ├── <SCENARIO>/            one folder per scenario (base, or the name of INVARS_FOLDER, by default)
        │   └── <cut>/similarity_<pixel size>m/   runs of similarity.py
        └── <SCENARIO>_previous/   results of the run of the scenario before the last one

~/grassdata/                       GRASS database (GRASSDB in config.py)
└── <STUDY_AREA>/                  GRASS project created by setup.py
    ├── PERMANENT/                 imported variables and study area
    └── m1, m2, ...                temporary mapsets of the parallel workers (removed when done)
```

## Step 1. Prepare the input data

### Environmental variables (`inVars`)

Each variable is one GeoTIFF file in the `inVars` folder (next to
`segm_optim`). Any continuous variable that describes the environment can be
used: spectral indices (NDVI, NDWI, ...), topography (slope, TWI, ...),
climate (temperature, precipitation, ...), soil properties, etc.
The variables must:

- have **the same CRS and the same square pixel size** (`setup.py` stops
  otherwise);
- be in a **projected CRS in metres** (e.g. UTM); `setup.py` stops with a
  geographic CRS (longitude and latitude in degrees). `RESOLUTION` and
  `PA_BUFFER` are in map units, and in degrees the pixels are neither square
  on the ground nor of the same area everywhere;
- have a **NoData value** set in the file for the pixels without data. Without
  it every pixel counts as data (e.g. `-9999` or `0` in the sea), and
  `setup.py` warns about it;
- be on **aligned grids**: same pixel size and pixel edges at the same
  coordinates, ideally with the same extent. The model works on the grid of
  the first variable, and the others are read pixel by pixel on that grid.
  Only the first band is used;
- **cover the study area plus `PA_BUFFER`** on every side;
- be **at least 3**: the segmentation uses the first three principal
  components of the variables.

A simple way to get identical grids is to warp every variable with the same
CRS, pixel size and extent (with extent coordinates that are multiples of the
pixel size), for example:

```
gdalwarp -t_srs EPSG:32630 -tr 10 10 -te 430000 4070000 460000 4090000 \
         -r bilinear -dstnodata -9999 -co COMPRESS=DEFLATE slope_raw.tif ../inVars/2_slope.tif
```

Things to keep in mind when preparing them:

- **The first variable defines the analysed pixels.** Pixels where it is
  NoData are left out of the segmentation and therefore of the HFTs. To leave
  out water, urban areas, crops, etc., set them to NoData in the first
  variable (better in all of them, as in the Guajares example, whose file
  names end in `sinAguaUrbanoCultivos`: without water, urban areas and crops).
- **Order of the variables.** `setup.py` takes them in the order of the
  `variables_order.txt` of the folder (written by the desktop app when the
  variables are moved with ↑ ↓ in **Input variables**; one file name a line),
  then in that of `ENV_VARS` in `config.py` (its last run), then in
  alphabetical order of their file names (capitals first). A numeric prefix
  (`1_ndvi.tif`, `2_slope.tif`, ...) also sets which one is first and the order
  of the axes in the plots.
- **Map names.** The GRASS map name of a variable is its file name with every
  character other than letters, digits and `_` changed to `_` (and `v_` added
  in front if it starts with a digit): `Pendiente_grados-DEM.tif` becomes
  `Pendiente_grados_DEM`. The parts of the name shared by all variables (e.g.
  a common prefix or suffix) are left out of the plot labels.
- **Units.** Variables with different units and ranges can be mixed: the
  segmentation works on standardised principal components, and the
  classification rescales every statistic to 0-1.
- **Redundant variables.** In the classification every variable counts with
  its mean (and its variance with `CLASS_METHOD = 'ward'`), so two strongly
  correlated variables give twice the weight to the same gradient. Leave out
  variables that repeat the information of another one.

### Several sets of variables (`INVARS_FOLDER`)

To try another set of variables (e.g. without TWI, or with other indices)
without removing or moving the files of `inVars`, copy the GeoTIFFs of the
new set to a subfolder of `inVars`, with the same requirements as above, and
set `INVARS_FOLDER` in `config.py` to its name:

```
inVars/
├── 1_ndvi.tif  2_slope.tif  3_temp.tif  4_twi.tif     INVARS_FOLDER = ''
└── sin_twi/
    └── 1_ndvi.tif  2_slope.tif  3_temp.tif           INVARS_FOLDER = 'sin_twi'
```

Then run `python3 run_hft.py`. Seeing that `INVARS_FOLDER` changed, it first
runs `setup.py`, which imports the variables of the subfolder into the GRASS
project with the name of the folder in front of the map names
(`sin_twi_1_ndvi`, so they do not replace those of other folders) and fills
`ENV_VARS0`, `ENV_VARS` (with the files as `sin_twi/1_ndvi.tif`) and
`RESOLUTION` with them. Then it runs every step again. With `SCENARIO = ''`
(the default) the results go to the scenario named after the folder,
`results/<STUDY_AREA>/sin_twi`, next to those of the other sets (`base` for
the files directly in `inVars`). Characters other than letters, digits, `-`
and `_` in the folder name become `_` in the scenario name. Setting `SCENARIO`
gives the results another name, e.g. to run the same set of variables with
other options.

To go back, set `INVARS_FOLDER = ''` (or the name of another folder) and run
`python3 run_hft.py` again: `setup.py` fills `config.py` with those variables
again, importing only the files that changed since they were imported. Only
the GeoTIFFs directly in the chosen folder are used; the other subfolders of
`inVars` are ignored. The intermediate files (`csv`, `shp`, `tiffs`) only hold
the last run, so every change of folder repeats the segmentation.

### Study area (`segm_optim/pa`)

- One vector file (`.gpkg`, `.shp` with its `.dbf`, `.shx` and `.prj`, or
  `.geojson`) with the polygons of the study area, in any CRS: it is
  reprojected to the CRS of the variables when imported. If it has several
  layers, choose one with `--layer`.
- **Its file name is the name of the study area**, of the GRASS project and
  of the results folder: `pa/guajares.gpkg` gives `guajares` and
  `results/guajares`. Rename the file to change it.
- **Each ID is processed separately**, with its own working region, PCA
  (unless `SEGM_PCA = False`), segmentation, threshold and HFTs. The IDs are the values of the column
  `COL_ID` (by default `cat`: one ID per polygon). To classify several
  polygons together, give them the same value in an integer column and choose
  it with `--col-id` (or dissolve them into one feature).
- **The HFTs cover the bounding box of each ID grown by `PA_BUFFER`**, not
  only the inside of its polygons (unless `CLIP_TO_PA = True`). The outline of
  the study area is drawn on the maps for reference.

### Variables from Google Earth Engine (`get_vars_gee.py`)

Instead of preparing the GeoTIFFs yourself, `get_vars_gee.py` can compute and
download them with Google Earth Engine, using the catalog of variables of
[MonitorEO](https://ee-ugr-default-project.projects.earthengine.app/view/monitoreo-obsnev)
(OBSNEV): NDVI, EVI, NDWI, LSWI, NDSI, NDCI, albedo, land surface temperature,
evapotranspiration, LAI, ... of Sentinel-2, Landsat and MODIS, and any other
collection or image of Earth Engine (e.g. a DEM and its slope, or climate).
You choose the variables, the period, the season and one or several metrics
for each variable. It writes them, ready for `setup.py`, on two grids:

- the **study area**: the polygons of `pa/` grown by `PA_BUFFER`, with a fine
  pixel size, in `inVars/<folder>` (set `INVARS_FOLDER` to that folder);
- the **ecoregions** of RESOLVE Ecoregions 2017 (the Ecoregions2017 layer)
  that the study area touches (their union if it is in several), with a
  coarser pixel size, in `inVars/<folder>/ecoregion`, with the polygons of the
  ecoregions in `ecoregions.gpkg`. The pixels outside the ecoregions are
  NoData. `setup.py` does not read this subfolder.

Instead of the ecoregions, the second grid can be a **comparison area** of your own: a vector file whose polygons
(another mountain range, a protected area, a region...) replace the RESOLVE ecoregions, inside or outside the study
area (`comparison_area` in the recipe, or `--area FILE` and `--area-layer LAYER`; in the app, *A comparison area*
in the tab *Download from MonitorEO*, which can also make it with **From MonitorEO…**: the unburned ring around a
burned area, protected areas of WDPA or administrative units of GAUL, see
[Areas from MonitorEO](Desktop-app#areas-from-monitoreo)). Its polygons are saved in `ecoregion/ecoregions.gpkg` as `ECO_ID` -1, -2, ...
with `BIOME_NAME` *Comparison area*, and `ecoregion/gee_vars.json` records the file and a signature of its
geometry: with another area the files are downloaded again. Download it to a new folder with `--only ecoregion`
(e.g. `--folder gee_snevada --only ecoregion --area sierra.gpkg`) to keep the ecoregions of the study area and
compare the HFTs with both; such a folder has no study GeoTIFFs, so it cannot be the variables of the HFT model, only
an area of the similarity (`ECOSIM_AREA = 'gee_snevada/ecoregion'`, see
[Comparison areas](Similarity-and-landscape-metrics#comparison-areas)).

When the polygons of the ecoregion grid (ecoregions or comparison area) do not contain the whole rectangle of the
study area, `get_vars_gee.py` also downloads **the study area at the pixel and in the CRS of the ecoregion grid**, to
`ecoregion/study_area`: the same variables on the same grid lines (always directly, it is small; 149 × 89 pixels for
Guajares at 100 m). `similarity.py` takes the statistics of the HFTs from it, so that they are measured with the same
pixel and product as the area they are compared with.

An ecoregion is usually thousands of times bigger than the study area: the
Guajares study area has 54 km² and its ecoregion (Iberian sclerophyllous and
semi-deciduous forests) 297 956 km², so a variable of the ecoregion takes
12 GB at 10 m, 120 MB at 100 m and 1.2 MB at 1 km. Hence the two pixel sizes.

**Earth Engine account.** Without a project, `get_vars_gee.py` computes with
the shared account of MonitorEO (the research EECUs of each month of each
user), which only downloads directly, in tiles: it cannot export to Google
Drive, so its grids need `drive: false` in the recipe. With your own account
you need a Google Cloud project registered in Earth Engine (free for
non-commercial use, see
https://developers.google.com/earth-engine/guides/access) and to sign in once:

```
earthengine authenticate
```

The project goes in `project:` of the recipe, in `--project` or in the
environment variable `EE_PROJECT`. The `ehabpy` environment includes
`earthengine-api` and `pyyaml`; in an environment created before, add them
with `conda install -c conda-forge earthengine-api pyyaml`. The package of
MonitorEO, `monitoreo`, is installed by `get_vars_gee.py` itself (see below).

**The recipe** is `segm_optim/gee_vars.yaml` (its comments are in Spanish,
like those of `config.py`; `--recipe` reads another one):

```yaml
project: my-earth-engine-project
folder: gee                        # inVars/gee and inVars/gee/ecoregion
drive_folder: eHabitat_GEE         # folder of Google Drive for the grids with drive: true
drive_dir: null                    # null = that folder in Google Drive for desktop
crs: auto                          # WGS 84 / UTM of the study area, or e.g. 'EPSG:25830'
study:
  resolution: 10                   # pixel size (m)
  buffer: null                     # null = PA_BUFFER of config.py
  drive: false                     # direct download
ecoregion:
  resolution: 100                  # null = no ecoregion
  crs: null                        # null = that of the study area
  drive: true                      # export to Google Drive
period: ['2018-01-01', '2021-12-31']
season: null                       # e.g. ['06-01', '09-30']: only those days of each year
quality: {clouds: true, water: true, snow: true, aerosols: true, cloud_score: 0.6, scene_clouds: null}
where: null                        # land cover mask, e.g. {landcover: CORINE, year: 2018, exclude: [water, built]}
rgb: null                          # true colour, e.g. {index: NDVI, sensor: Sentinel-2, metric: median}
variables:
  - {index: NDVI, sensor: Sentinel-2, metric: [p95, p5]}
  - {index: LSWI, sensor: Sentinel-2, metric: median}
  - {index: LST, sensor: Modis, temporal: annual, metric: max, interannual: median}
  - {name: slope, image: COPERNICUS/DEM/GLO30_2024_1, band: DEM, terrain: slope}
  - {name: precip, image: WORLDCLIM/V1/BIO, band: bio12}
```

`period`, `season`, `quality` and `where` apply to every variable
unless the variable gives its own. Each variable is one of:

| Keys | Variable |
|---|---|
| `index`, `sensor` | a variable of the catalog of MonitorEO (`python3 get_vars_gee.py --list`); `collection` chooses one when the catalog has several for that variable and sensor (e.g. `MODIS/061/MYD13Q1`, Aqua, instead of MOD13Q1, Terra) |
| `collection`, `band` | another image collection of Earth Engine, e.g. `IDAHO_EPSCOR/TERRACLIMATE` and `pr`; optional `scale` and `offset` of the band and `unit` of its values (in UDUNITS, e.g. `mm`, `degC`, `g kg-1`) |
| `image`, `band` | a fixed image, or a collection of tiles that are mosaicked (e.g. `COPERNICUS/DEM/GLO30_2024_1`); optional `scale`, `offset`, `unit` and `terrain: slope` or `aspect` (degrees) |

Some variables of the catalog take only some options: the fixed layers (`ELEVATION` and `SLOPE` of `Copernicus`, the
`BIO01` to `BIO19` of `WorldClim`) have no dates, so no `metric`, `period` or `temporal`; the snow and cloud
frequencies (`SCF`, `CF`) take only `metric: mean` (any `interannual`); and the `RBR` and `RdNBR` compare a period
before and a period after a fire, so they are not variables of a recipe (the app delimits the burned area with them).
`python3 get_vars_gee.py --dry-run` (or the app, while the recipe is edited) says which variable of the recipe fails
and why.

With `collection` or `image`, `band` can be a list of bands with `band_reducer: sum` or `mean`, which combines them
into one value on each pixel (monitoreo 0.3.50 or later), e.g. the annual precipitation of OpenLandMap (about 1 km, a
climatology of 2007–2018 that averages WorldClim, CHELSA Climate, IMERG and SM2RAIN-ASCAT), the sum of its 12 monthly
bands: `{name: PRECIP_OLM, image: OpenLandMap/CLM/CLM_PRECIPITATION_SM2RAIN_M/v01, band: [jan, feb, mar, apr, may, jun,
jul, aug, sep, oct, nov, dec], band_reducer: sum, unit: mm}`. Its coarser sources smooth the relief: in Sierra Nevada
(Spain) it goes from 379 to 706 mm, and BIO12 of WorldClim from 349 to 1308 mm.

The images and collections of the [GEE Community Catalog](https://gee-community-catalog.org) go in the same way, by
their ID, e.g. `{image: projects/soilgrids-isric/soc_mean, band: soc_0-5cm_mean, scale: 0.1, unit: g kg-1}` (organic
carbon of the topsoil of SoilGrids, in g/kg). `monitoreo community` lists them by theme and `monitoreo asset ID` shows
the bands of one; the catalog does not give their units or scale: read them in the page of each dataset.

and these options:

| Option | Use |
|---|---|
| `metric` | `mean`, `median`, `mode`, `min`, `max`, `sum`, `std`, `count` or `pN` (percentile N, e.g. `p5`, `p95`). A list gives one file per metric |
| `temporal` | `period` (default): the metric over all the images of the period. `annual`: the metric of each year (or season of each year) and then `interannual` between the years. `monthly` or `16-day`: the metric of each month (or 16 days), `interannual` between the years of each month of the year, and the mean of the months (the *interannual mean* of MonitorEO) |
| `interannual` | metric between the years (default `mean`) |
| `quality` | the pixel filters of MonitorEO, all on by default: `clouds` (clouds and shadows), `water`, `snow` and `aerosols` (high aerosol content) remove from every image the pixels flagged by the QA bands of the catalog of MonitorEO: `SCL` for Sentinel-2 (except its clouds, see `cloud_score`), `QA_PIXEL` and `SR_QA_AEROSOL` (Landsat 8 and 9) for Landsat and the QA bands of each MODIS product. Sentinel-2 has no aerosol band. `true`, `false` or `auto` (on, except for the variables that measure what the filter removes: NDWI, Chl-a and NDCI for `water`, NDSI for `snow`, ARSL for `aerosols`; `get_vars_gee.py` warns when one of these filters is on). `cloud_score` (default 0.6) is the minimum Cloud Score+ (`cs_cdf`) of a clear Sentinel-2 pixel; `null` uses the cloud classes of `SCL` instead, as MonitorEO. In the Guajares example Cloud Score+ gave a p5 of NDVI closer to the reference (r = 0.981 against 0.953 with `SCL`), and the same for p95 of NDVI and the median of LSWI (0.954 and 0.946 against 0.955 and 0.950). `scene_clouds` leaves out the Sentinel-2 and Landsat scenes with more cloud cover (%) |
| `where` | the land cover mask of MonitorEO: the pixels of some land covers set to NoData after a land cover map of a year, `{landcover: CORINE, year: 2018, exclude: [water, built]}`, like the mask of water, urban areas and crops of the Guajares variables. `landcover` is `WorldCover` (ESA WorldCover, 10 m, 2020 and 2021), `DynamicWorld` (Dynamic World, 10 m, every year since 2016: the most frequent class of the year), `CORINE` (CORINE Land Cover, 100 m, Europe: 1990, 2000, 2006, 2012, 2018) or `MODIS` (MCD12Q1, 500 m, 2001–2025); `year` one of its years (default its last); `exclude` the land covers to leave out, the same for every map: `water`, `trees`, `grassland`, `wetland`, `cropland`, `shrubland`, `built`, `bare`, `snow` (`monitoreo landcover --map CORINE` lists the classes of a map in each one). A pixel is left out when those land covers cover half of it or more, and where the map has no data (CORINE outside Europe). `where` can also be a list with conditions on variables of the catalog, e.g. `{variable: ELEVATION, sensor: Copernicus, min: 1500}`. The option of before, `exclude_landcover: [40, 50, 80]` (classes of ESA WorldCover 2021), still works |
| `resample` | `auto` (default: bilinear when the pixels of the data are bigger than the output pixels, e.g. MODIS at 10 m), `nearest`, `bilinear` or `bicubic` |
| `aggregate` | for fixed images on output pixels more than twice as big as theirs: `auto` or `mean` (default: mean of the pixels of the data inside each output pixel, e.g. the mean of the 30 m slopes in 100 m) or `none` |
| `name` | name of the file (default `<index>_<sensor>_<metric>`, e.g. `NDVI_S2_p95`) |

With `rgb: {index: NDVI, sensor: Sentinel-2, metric: median}` (a variable of the catalog of Sentinel-2 or Landsat, or
the cloud frequency of MODIS), `get_vars_gee.py` also downloads the **true colour** of the study area: the red, green
and blue surface reflectance of the same images and pixels as that variable (the period, season, `quality` and `where`
of the first variable of the recipe with that index and sensor), with the `metric` of `rgb` (`median` by default; also
`mean`, `min` and `max`, the colour of the image where the variable is lowest or highest, or `pN`), on the study grid,
to `inVars/<folder>/rgb/<name>_RGB.tif` (three bands, `setup.py` does not read the subfolder). It is only to look at
the study area; it is downloaded again only when its variable or grid change (`rgb/gee_vars.json`).

**Running it**, from `segm_optim`:

```
python3 get_vars_gee.py --list      # variables of the catalog of MonitorEO
python3 get_vars_gee.py --dry-run   # grids, sizes, ecoregions, number of images and total size
python3 get_vars_gee.py --use       # download, and set INVARS_FOLDER in config.py
python3 run_hft.py
python3 get_vars_gee.py --folder gee_snevada --only ecoregion --area ~/gis/sierra.gpkg   # a comparison area
```

Every run first checks that the installed `monitoreo` package (see below) is
the last version in GitHub and, if it is not (or it is not installed),
installs that version with pip in the active environment. Without internet it
warns and goes on with the installed version; `--no-update` skips the check.

The files are numbered in the order of the recipe (`1_NDVI_S2_p95.tif`,
`2_NDVI_S2_p5.tif`, ...; `01_`, `02_`, ... with ten or more), so the first
variable of the recipe is the first variable of the model and defines the
analysed pixels. They are float32 GeoTIFFs with NoData -9999, in the same CRS
and on grids whose edges are multiples of the pixel size. `gee_vars.json`, in
each folder, records what every file was made with (recipe, grid, collection,
formula and number of images): running `get_vars_gee.py` again only downloads
the files whose recipe or grid changed (`--overwrite` downloads all of them),
`--only study` or `--only ecoregion` downloads one grid.

Each grid is downloaded in one of two ways:

- **Directly** (`drive: false`, the default): Earth Engine computes the image
  on demand in tiles of `--tile` pixels (512), `--workers` (8) at a time, and
  the script writes them into the GeoTIFF. Each request is limited to about
  48 MB and a few minutes of computation, so a tile that is too big or too slow
  is split into four. It is fast for small grids such as the study area, but
  slow for big ones: 4 years of Sentinel-2 on the Guajares ecoregion at 100 m
  took more than an hour per variable.
- **Exported to Google Drive** (`drive: true`, or `--drive` for every grid):
  each variable is an export task of Earth Engine (`Export.image.toDrive`) to
  the folder `drive_folder` of the Drive of the Earth Engine account, with no
  limit of size or time per tile; Earth Engine splits files bigger than
  16384 pixels into pieces. The tasks run in Earth Engine, also with the
  computer switched off; they are listed in the Tasks tab of the Code Editor.
  The script waits for them and imports the files from the local copy of
  [Google Drive for desktop](https://www.google.com/drive/download/)
  (`My Drive/<drive_folder>`), joining the pieces onto the grid. When several
  tasks start before the folder exists, Earth Engine creates one folder of the
  same name for each of them, shown as `<drive_folder> (1)`, `(2)`, ... by
  Google Drive for desktop: the script looks in all of them. Without it,
  download the folder from Drive and give it with `--drive-dir`. Ctrl+C (or
  `--no-wait`) only stops waiting: running the same command again does not
  start the tasks again, it waits for them and imports their files. The files
  stay in Drive: delete them there when they are no longer needed.

Both use the monthly Earth Engine quota of the project (free for
noncommercial use, see
[the noncommercial tiers](https://developers.google.com/earth-engine/guides/noncommercial_tiers)).

How the variables are computed:

- Variables of the catalog: the collection, formula, scale and offset of the
  catalog of MonitorEO, with its pixel filters (in the app they are switched off). The scale and offset are
  applied to the bands before the formula, so EVI and albedo are computed from
  reflectances.
- On pixels bigger than those of the sensor (e.g. Sentinel-2 at 1 km), Earth
  Engine reads the bands from its pyramids, i.e. averaged over the output
  pixel: the NDVI of a 1 km pixel is the NDVI of its mean reflectances, not the
  mean of its 10 m NDVI.
- The topographic wetness index is in the catalog of MonitorEO since monitoreo
  0.3.50 (`index: TWI`, `sensor: MERIT Hydro`, 90 m, a fixed layer). For a finer
  one, download the DEM (`image: COPERNICUS/DEM/GLO30_2024_1`, `band: DEM`) and
  compute it in GRASS (`r.topidx`).

The code that computes and downloads the variables is the Python package of
MonitorEO, `monitoreo`
([github.com/monitoreo-obsnev/monitoreo](https://github.com/monitoreo-obsnev/monitoreo);
the recipe is its module `monitoreo.recipe`), the same code as the MonitorEO
plugin of QGIS, its R package and its MCP server for language models, so a
variable is computed the same way by all of them. `get_vars_gee.py` only adds
what is particular to eHabitat+: the study area of `pa/`, `PA_BUFFER`, the
folders of `inVars` and `--use`. The catalog of variables of the package is
that of the MonitorEO app, read from its source, with some corrections (e.g.
the scale of LAI is 0.1, not 0.01); see the README of the package. To work on
the package itself, install a clone of it with `pip install -e <folder>`:
`get_vars_gee.py` then uses that copy and only warns when it is behind GitHub.

## Step 2. Activate the environment and create the GRASS database

Install the environment as explained in [OS setup](Installation) (on Windows,
inside WSL2). Then, in a terminal:

```
cd ~/eHabpy/segm_optim
conda activate ehabpy
mkdir -p ~/grassdata
```

`~/grassdata` is the **GRASS database**: an empty folder that will hold the
GRASS projects. It is not the GRASS installation folder (`grass --config
path`), which the scripts find by themselves.

## Step 3. Create the GRASS project and config.py (setup.py)

```
python3 setup.py
```

`setup.py`:

1. reads the CRS, pixel size and NoData value of every `../inVars/*.tif`
   (`../inVars/<INVARS_FOLDER>/*.tif` with `INVARS_FOLDER`) and checks that
   the CRS is projected and that the CRS and the pixel size are the same for
   all of them;
2. creates the GRASS project `GRASSDB/<study area>` with the CRS of the
   variables (if it does not exist yet; an existing project must have the same
   CRS);
3. imports the variables and the study area into its `PERMANENT` mapset
   (`r.import`, `v.import`);
4. writes `palist.csv` with every ID of the study area (if it does not exist
   or is empty);
5. fills the options `GRASSDB`, `GRASSLOC`, `ENV_VARS0`, `STUDY_AREA`,
   `COL_ID`, `RESOLUTION` and `ENV_VARS` of `config.py`. The other options
   and the comments are kept;
6. records the size and date of every file it imported in `run_state.json`,
   so the other steps know when an input file changes (also those of other
   folders of `inVars` imported before, so it knows when their maps are up to
   date).

Its options (`python3 setup.py --help`):

| Option | Default | Use |
|---|---|---|
| `--grassdb FOLDER` | `GRASSDB` of `config.py` (`~/grassdata`) | GRASS database folder |
| `--study-area FILE` | the only vector file in `pa/` | vector file of the study area, when `pa/` has several |
| `--layer NAME` | the only layer of the file | layer of the study area file, when it has several |
| `--col-id COLUMN` | `COL_ID` of `config.py` (`cat`) | integer column with the IDs of the study areas |
| `--overwrite` | off | import again all the maps that are already in the project |

It prints what it does, for example:

```
Variables in /home/user/eHabpy/inVars: v_1_ndvi, v_2_slope, v_3_temp
Resolution: 10 | CRS: WGS 84 / UTM zone 30N
Creating GRASS project /home/user/grassdata/guajares
  v_1_ndvi: importing 1_ndvi.tif
  ...
  guajares: importing guajares.gpkg
palist.csv written with the 1 IDs of guajares (cat)
config.py: GRASSDB = '~/grassdata'
...
Setup done. Check the other options in config.py and run: python3 run_hft.py
```

Running it again only imports what is not in the project yet and the files
that changed since it imported them (e.g. a GeoTIFF replaced by a new version),
and keeps an existing `palist.csv` (it warns if `palist.csv` has IDs that are
not in the study area). `run_hft.py` runs it by itself, with the same options,
when an input file or `INVARS_FOLDER` changes. If you were given a ready-made GRASS project, copy
its whole folder into your GRASS database: it is used when its name is that of
the study area file.

## Step 4. Review config.py

`config.py` holds all the options of the model. The comments inside the file
are in Spanish; this table explains each option in English. The options marked
*setup* are filled by `setup.py` and normally do not need to be edited.

| Option | Set by | Value in the repository | Meaning |
|---|---|---|---|
| `GRASSDB` | setup | `'~/grassdata'` | GRASS database folder. |
| `GRASSLOC` | setup | study area name | GRASS project (location) with the data. |
| `STUDY_AREA` | setup | study area name | Name of the study area map in GRASS and of its results folder, `results/<STUDY_AREA>`. |
| `COL_ID` | setup | `'cat'` | Integer column of the study area with the IDs processed separately. |
| `RESOLUTION` | setup | `10` | Pixel size of the variables, in map units. Also the pixel size of the segmentation. |
| `ENV_VARS0` | setup | all variables | Variables of the segmentation (of its PCA with `SEGM_PCA = True`), as one comma-separated string in a list. **Its first variable defines the analysed pixels.** |
| `ENV_VARS` | setup | all variables | For each variable (GRASS map name): its file in `../inVars` (`<INVARS_FOLDER>/<file>` for a subfolder) and its NoData value. Used for the statistics, the classification and the plots. |
| `CLIP_TO_PA` | you | `False` | `False`: segments and HFTs cover the whole bounding box plus `PA_BUFFER`. `True`: only the pixels inside the polygons of each ID. |
| `PA_BUFFER` | you | `500` | Distance (map units, rounded up to whole pixels) by which the bounding box of each ID is grown. `0`: the bounding box only. |
| `SEGM_PCA` | you | `True` | Input of the segmentation. `True`: axes of a standardised PCA of the variables of `ENV_VARS0`, the first three or those of `SEGM_PCA_AXES` or `SEGM_PCA_VARIANCE`. `False`: the variables of `ENV_VARS0` themselves, without PCA (default `True` when the option is missing). |
| `SEGM_PCA_VARIANCE` | you | `0` | Axes of the PCA segmented (with `SEGM_PCA = True`). `0`: the first three. A % from `50` to `100`: the fewest first axes that together explain at least that % of the variance (`100`: all). The log of the segmentation, `processing_metadata.txt` and `pca_axes_<id>.csv` in the results say which axes were used and how much of the variance they explain (also with the three by default). Changing it runs the segmentation again (default `0` when the option is missing). Before segmenting, `python3 pca_preview.py --variance 90` says how many axes each study area needs. A number of axes (`SEGM_PCA_AXES`) overrides it. |
| `SEGM_PCA_AXES` | you | `0` | A number of axes of the PCA segmented (with `SEGM_PCA = True`): the first N in every area (all of them if an area has fewer), whatever `SEGM_PCA_VARIANCE` is. `0`: those of `SEGM_PCA_VARIANCE`. Changing it runs the segmentation again (default `0` when the option is missing). To choose it, `python3 pca_preview.py --axes 4` (or **See the PCA in the study area** in the app) gives how much each variable loads on each axis and how much of each variable the first N axes take. |
| `CLIP_PERCENTILE` | you | `0` | Clipping of the extreme values before the segmentation and the classification: every layer of `i.segment` (the components of the PCA, or the variables with `SEGM_PCA = False`) and every variable of the classification is clipped to its percentiles `CLIP_PERCENTILE` and `100 - CLIP_PERCENTILE` (e.g. `0.5`: 0.5 to 99.5 %). `0`: no clipping. The plots and the statistics of the HFTs always use the original values. |
| `SEGM_THRESHOLDS` | you | `[0.1, 0.2, ..., 0.9]` | Thresholds of the segmentation, greater than 0 and smaller than 1, at most 99, written from the lowest to the highest without repeating any (otherwise the scripts stop with an error; the app sorts them). Each one is known by its position `k` in the list, which names its files. Lower thresholds give smaller segments, e.g. `[0.02, 0.04, 0.06, 0.08, 0.1]` for very small habitats, with a smaller `MIN_SEGM_SIZE` (default the nine of 0.1 to 0.9 when the option is missing). See below. |
| `MIN_SEGM_SIZE` | you | `0` | Minimum size of a segment, in pixels: `0` = automatic (the square root of the analysed pixels of each area), a number = the same in every area (e.g. `100` = 1 ha with 10 m pixels). |
| `SMALL_SEGM_RADIUS` | you | `10` | Radius, in pixels, used to merge the segments smaller than the minimum size into a neighbouring segment (default `5` when the option is missing). |
| `SMALL_SEGM_MERGE` | you | `'frequent'` | Which larger segment within that radius a small segment joins: `'frequent'` the most frequent within the radius (the rule of eHabpy up to now), `'similar'` the most similar (closest means in the layers of the segmentation) (default `'frequent'` when the option is missing). |
| `THRESHOLD_METHOD` | you | `'f'` | How the segmentation threshold is chosen among those of `SEGM_THRESHOLDS`: `'f'`, `'gs'`, `'gs_fixed'`, `'crossing'`, `'crossing_first'`, or a number for a fixed threshold, one of `SEGM_THRESHOLDS` (e.g. `0.5`, which also stops the segmentation at that threshold and shows only its results, saving time). See below and [A5](How-the-HFT-model-works#a5-optimal-segmentation-threshold). |
| `THRESHOLD_ALPHA` | you | `0.5` | Only with `'f'`: weight of the variance inside the segments against Moran's I (`1` the same, `0.5` half, `2` double). |
| `MORAN_NEIGHBOURS` | you | `'rook'` | Neighbours of a segment for Moran's I: `'rook'` the segments that share an edge with it, `'queen'` also those that only touch a corner. |
| `CLASS_METHOD` | you | `'ward_area'` | How the segments are classified into HFTs: `'ward_area'` (Ward weighted by area on standardised means), `'ward_area_kmeans'` (the same and then weighted k-means) or `'ward'` (the original method). See below and [A6](How-the-HFT-model-works#a6-classification-of-the-segments-into-hfts). |
| `SIMIL` | you | `3` | How the classification tree is cut into HFTs: `1`, `2` or `3` (see below). |
| `SIMIL_CUTS` | you | `[10, 25, 50, 75, 90]` | With `SIMIL = 3`: the percentages of the height of the tree where it is cut, whole numbers from 1 to 99; each gives a folder `p<N>` (e.g. `[15, 40, 60]`: `p15`, `p40`, `p60`). |
| `HFT_SUBCLASSES` | you | `False` | `True`: the pixels of each HFT are also divided into subclasses by k-means, as many as the variability of the HFTs of each cut gives (no number to choose), for what changes inside the segments (e.g. small wet meadows). See [Subclasses of the pixels of the HFTs](How-the-HFT-model-works#subclasses-of-the-pixels-of-the-hfts-hft_subclasses). |
| `STAT_AGG` | you | `'mean'` | Statistic of each variable in each segment: `'mean'` or `'median'`. |
| `INVARS_FOLDER` | you | `''` | Subfolder of `../inVars` with the variables to use, to keep several sets of variables (see [Several sets of variables](#several-sets-of-variables-invars_folder)). `''`: the GeoTIFFs directly in `../inVars`. Changing it runs `setup.py` and every step again. |
| `SCENARIO` | you (or `run_hft.py`) | `''` | Name of the scenario: the results are written to `results/<STUDY_AREA>/<SCENARIO>`. Letters, digits, `-` and `_`. Empty: the name of `INVARS_FOLDER`, or `base` when it is empty. |
| `FORCE_RESTART` | you | `False` | `False`: the segmentation resumes an interrupted run (skipping the IDs in `csv/segm_done.csv`) only if nothing it depends on changed; otherwise it starts from scratch. `True`: always start the segmentation from scratch, deleting `csv`, `shp` and `tiffs`. |

Choosing the options:

- **`CLIP_PERCENTILE`**: `i.segment` scales every layer to its range (minimum
  to maximum) and the classification standardises every variable with its
  standard deviation, so a few extreme pixels set how much each layer weighs:
  a variable with a long tail (e.g. TWI, whose range is 13 standard
  deviations in the Guajares example, against 5 to 8 for the others) is
  squeezed into a small part of its range and hardly counts. Clipping every
  layer to its percentiles (e.g. `0.5`, the 0.5 and 99.5 % percentiles of the
  working region for the segmentation and of the pixels of the segments for
  the classification) makes the weights follow the spread of the bulk of the
  values. Only the segmentation and the classification tree use the clipped
  values: the statistics of the segments, the threshold selection, the R² and
  all the plots use the original ones. In a test with the Guajares example,
  `0.5` gave a few more segments at every threshold, a little more
  homogeneous for the same number of segments (part of the pixel variance
  between segments 0.511 instead of 0.501 at threshold 0.5, mostly slope: 0.33
  instead of 0.27), but the selected threshold moved from 0.5 to 0.6 and the
  map of the HFTs of `p25` changed a lot (adjusted Rand index 0.38), without
  better HFTs overall (R² 0.37 instead of 0.38, mean Jeffries-Matusita
  distance 1.63 instead of 1.59, minimum 0.58 instead of 0.78). In the
  classification alone it hardly changed the HFTs (same R² with the same
  number of HFTs), only the heights of the tree and so the number of HFTs of
  some cuts. So it is left at `0` by default; use it to check how sensitive
  the results are to the extreme values.
- **`PA_BUFFER`** adds context around each study area: the PCA, the
  segmentation and the classification then describe the landscape around it
  too, and the HFTs inside are compared with those around. A larger buffer
  takes longer. With `CLIP_TO_PA = True` the buffer only enlarges the
  working region.
- **`SEGM_PCA`**: with `True` (the original behaviour) the segments are
  delimited on the first three principal components, which sum up correlated
  variables (e.g. two vegetation indices) so that each environmental gradient
  counts about once, but leave out the variance of the other components. With
  `False` every variable of `ENV_VARS0` is a layer of the segmentation with
  the same weight: no variance is left out and the segments follow each
  variable directly, but a group of correlated variables weighs more than a
  variable that is alone, and the segmentation needs more memory and time
  with many variables. The statistics and the classification into HFTs do
  not change. In both cases `i.segment` scales each layer to
  its range in the working region of the ID, so the units of the variables do
  not matter, and the same thresholds (`SEGM_THRESHOLDS`) are evaluated. With fewer
  than three variables use `False`. See
  [A3](How-the-HFT-model-works#a3-segmentation-segmentation_pca_parpy).
- **`MIN_SEGM_SIZE`**, **`SMALL_SEGM_RADIUS`** and **`SMALL_SEGM_MERGE`**: by
  default (`MIN_SEGM_SIZE = 0`) the minimum size of a segment is the square
  root of the number of analysed pixels (`minarea`, e.g. 1180 pixels = 11.8 ha
  in the Guajares example), so it grows with the size of each area; a number
  sets the same minimum, in pixels, in every area (with 3000 the Guajares
  example gave 185 segments at 0.2 instead of 341). `i.segment` merges smaller
  segments into their most similar neighbour; the fragments still smaller,
  isolated by NoData pixels or cut by the outline, join the most frequent larger segment
  within this radius, whether it is similar or not, or, with
  `SMALL_SEGM_MERGE = 'similar'`, the most similar one (that of closest means
  in the components of the PCA, or in the variables with `SEGM_PCA = False`). A larger radius
  gathers more nearby fragments into the same segment, so a segment may be
  made of several close patches. See
  [A3](How-the-HFT-model-works#a3-segmentation-segmentation_pca_parpy).
- **`SEGM_THRESHOLDS`**: the nine thresholds of 0.1 to 0.9 suit most study
  areas. When the habitats are small compared with the segments of 0.1 (e.g.
  narrow riparian strips or small wetlands), a lower list such as
  `[0.02, 0.04, 0.06, 0.08, 0.1]` gives smaller segments, but none smaller
  than the minimum size (`minarea`, 11.8 ha in the Guajares example), whatever
  the thresholds: lower `MIN_SEGM_SIZE` too. Each threshold
  starts from the segments of the previous one, so the list itself changes
  the segments, and the threshold chosen by `THRESHOLD_METHOD` depends on the
  thresholds tested. Every threshold adds time, and the classification into
  HFTs compares every pair of segments of every threshold tested: a threshold
  with up to 7,500 segments needs about 70 bytes × (number of segments)²
  (3.9 GB with 7,500), and one with more is classified with little memory and
  the same results (`ward_lowmem.py`: about 0.5 GB with 55,000 segments), in a
  time that grows with (number of segments)²: about a minute per threshold
  with 55,000 segments and four with 166,000 (the segmentation says so when an
  area has more than 7,500).
  Changing it repeats the segmentation. See
  [A3](How-the-HFT-model-works#a3-segmentation-segmentation_pca_parpy) and
  [A5](How-the-HFT-model-works#a5-optimal-segmentation-threshold).
- **`THRESHOLD_METHOD`**: every method looks for the threshold whose
  segments are homogeneous inside (low variance) and different from their
  neighbours (low Moran's I); they differ in how they weigh both measures.
  `'f'` (the default, with `THRESHOLD_ALPHA = 0.5`) was the most stable in a
  test with the Guajares data, and with its threshold (0.5) up to about 8
  HFTs explain as much of the variance of the pixels as with finer
  thresholds, from fewer segments (144 against 354 at 0.1). `'gs'` is the classical Global Score and `'gs_fixed'` a
  version that does not depend on the thresholds tested. `'crossing'` is the
  original method of eHabitat+, which tends to choose coarse thresholds. A
  number fixes the threshold (e.g. `0.5`, one of `SEGM_THRESHOLDS`), for
  example to compare scenarios.
  [A5](How-the-HFT-model-works#a5-optimal-segmentation-threshold) explains each method, the test and
  when to use each one. Changing a method repeats only the last two steps;
  setting or changing a fixed threshold also repeats the segmentation.
- **`THRESHOLD_ALPHA`** (only with `'f'`): below 1 the threshold moves up
  (fewer, larger segments), above 1 it moves down (more, smaller segments).
- **`MORAN_NEIGHBOURS`**: when many pixels have no data (e.g. masked water,
  urban areas or crops), large segments often touch others only at a corner,
  and with `'rook'` they are left without neighbours, which makes Moran's I of
  the high thresholds unreliable (in Guajares 23 of the 39 segments of 0.9).
  `'queen'` counts those corners as neighbours. Each ID writes the number of
  segments without neighbours in `<id>_optim_thresholds.csv`.
- **`CLASS_METHOD`**: `'ward_area'` groups the segments by their typical
  conditions (mean or median of every variable), weighting each segment by
  its area, so that the HFTs are as homogeneous as possible pixel by pixel. In
  a test with the Guajares data its HFTs were more separable than those of the
  original method (`'ward'`) at every threshold and number of HFTs. The
  original method also groups the segments by their internal heterogeneity
  (variances) and weighs every segment the same. `'ward_area_kmeans'` refines
  the HFTs a little more, but the HFTs of the cuts of `SIMIL = 3` are then not
  exactly nested. The tree of `'ward_area'` has its highest joins at the top,
  so with `SIMIL = 3` the same cuts give fewer HFTs (in the example 29, 9, 3,
  2 and 2 instead of 88, 19, 8, 3 and 2). [A6](How-the-HFT-model-works#a6-classification-of-the-segments-into-hfts)
  explains each method and the test. Changing it repeats only the last step.
- **`SIMIL`** (read by `moranvar_plots.R`):
  - `3` (recommended to explore the results): the tree is cut at 10, 25, 50,
    75 and 90 % of its height, giving five classifications from detailed
    (`p10`, more HFTs) to broad (`p90`, fewer HFTs), saved in
    `results/<STUDY_AREA>/<SCENARIO>/p10`, `p25`, `p50`, `p75` and `p90`, so
    that you can take more or fewer HFTs than `p50` without running the model
    again. The percentages can be changed with `SIMIL_CUTS` (e.g. `[15, 40, 60]`),
    also after a run: `python3 run_hft.py --from plots` repeats only the
    classification (seconds) and replaces the results of the scenario, the
    previous ones going to `<SCENARIO>_previous`. The HFTs are coloured by the hierarchy of the tree, so the same
    colour family marks the same group in the five cuts. Two cuts give the
    same HFTs when the tree has no join between them (`p75` and `p90` in the
    example, with 2 HFTs). The model **suggests one of the cuts**, whose
    files carry `_optim` in their names: the one whose number of HFTs is
    closest to the bend of the curve of `r2_<id>_hfts.png`, beyond which more
    HFTs add little information (see
    [Variance explained by the HFTs](Interpreting-the-outputs#variance-explained-by-the-hfts-r2_id_hftspng)).
  - `1`: one cut at the first quartile of the merging heights of the tree,
    with at most `ceiling(log6(number of pixels))` HFTs and at most the number
    of variables - 1.
  - `2`: as many HFTs as those two limits allow (e.g. 6 with 7 variables and
    1.4 million pixels, whose first limit is 8).
- **`STAT_AGG`**: `'median'` is more robust when the segments contain
  extreme pixels or skewed variables; `'mean'` is the original behaviour.
- **`FORCE_RESTART`** is rarely needed: the segmentation already starts from
  scratch whenever something it depends on changed. Use it to repeat a
  segmentation that is up to date (or `python3 run_hft.py --from segm`).
- **`SCENARIO`** keeps apart the results of different options: e.g. run once
  with `PA_BUFFER = 500` as scenario `buffer500` and once with `PA_BUFFER =
  5000` as `buffer5k`, and both sets of results stay in
  `results/<STUDY_AREA>/buffer500` and `results/<STUDY_AREA>/buffer5k`.
  Left empty, it is the name of `INVARS_FOLDER` (or `base`), so each set of
  variables gets its own scenario.
  `run_hft.py` shows the scenario before starting and lets you type another
  name (Enter keeps it), or takes it from `--scenario NAME` without asking;
  the name is saved in `config.py`. Changing only the name runs only the last
  step (classification and plots), which writes the results to the new folder.
  The intermediate files (`csv`, `shp`, `tiffs`) are shared, so going back to
  a scenario whose segmentation options differ from the last run repeats the
  segmentation.
- **Previous results.** Each time the results of a scenario are written, its
  previous ones are moved to `results/<STUDY_AREA>/<SCENARIO>_previous`
  (replacing the ones that were there). If the scenario already has results
  made with other options, `run_hft.py` warns and lists the options that
  differ; in a terminal, it lets you type another scenario name instead (Enter
  replaces them). Without a terminal (e.g. `nohup`) it only warns and goes on.

One more option is set at the top of `moranvar_plots.R` (the option `optim`,
which chose the threshold there, is now `THRESHOLD_METHOD`):

| Option | Default | Meaning |
|---|---|---|
| `upper` | `2` | Maximum number of HFTs with `SIMIL` 1 and 2: `1` `ceiling(log10(pixels))`; `2` `ceiling(log6(pixels))`. |

And some environment variables change the defaults of
`segmentation_pca_par.py` without editing any file: `EHAB_NPROC` (number of
parallel workers, default the number of CPU cores - 1), `EHAB_FORCE_RESTART=1`
(as `FORCE_RESTART = True`), `GRASSDBASE` and `GRASSLOC` (GRASS database and
project), e.g. `EHAB_NPROC=2 python3 run_hft.py`.

All the options used are written to
`results/<STUDY_AREA>/<SCENARIO>/processing_metadata.txt` with the results.

## Step 5. Choose the IDs to process (palist.csv)

`palist.csv` has one ID (value of `COL_ID`) per line. `setup.py` writes all
the IDs of the study area; delete the lines of the IDs you do not want to
process. Each ID is a separate analysis with its own HFTs.

## Step 6. Run the model (run_hft.py)

```
python3 run_hft.py --status             # what would run, and why
python3 run_hft.py                      # run it (asks the scenario first)
python3 run_hft.py --scenario buffer5k  # run it with this scenario, without asking
```

First, `run_hft.py` runs `setup.py` if an input file or `INVARS_FOLDER`
changed since it was last run. Then it shows the scenario (`SCENARIO` in
`config.py`, or the name of `INVARS_FOLDER` if empty) and, when
it runs in a terminal, lets you type another name (Enter keeps it); the name
is saved in `config.py` and the results go to
`results/<STUDY_AREA>/<SCENARIO>`. If that scenario already has results made
with other options, it warns and lets you choose another name, because
running again moves those results to `<SCENARIO>_previous`:

```
Scenario: buffer5k (results in results/Guajares_zona_quemada_dNBR2022_10m/buffer5k)
Press Enter to keep it, or type another scenario name:

WARNING: results/Guajares_zona_quemada_dNBR2022_10m/buffer5k already has results made with other options (SIMIL changed (3 -> 2)).
Running again moves them to results/Guajares_zona_quemada_dNBR2022_10m/buffer5k_previous (replacing what is there).
Press Enter to replace them, or type another scenario name: simil2
```

Then it runs steps 7 to 9 in order, but only those that are needed: a
step runs when it was never run, did not finish, or when something it depends
on changed since it ran (table below), and then every step after it runs too.
It also sets `ulimit -n 8192` and `PYTHONNOUSERSITE=1` for the scripts. For
example, after changing only `SIMIL`:

```
Study area: Guajares_zona_quemada_dNBR2022_10m | variables: inVars | scenario: simil2 (results in results/Guajares_zona_quemada_dNBR2022_10m/simil2)
  1. segmentation                               up to date
  2. statistics of the segments                 up to date
  3. Moran's I, variance and threshold          up to date
  4. HFTs and plots                             to run: SCENARIO changed ('buffer5k' -> 'simil2'); SIMIL changed (3 -> 2)

To run: Rscript moranvar_plots.R
```

Without a terminal (e.g. with `nohup` or in a batch job) it does not ask: it
uses `--scenario` or the scenario of `config.py`, and only prints the
warning.

| Step | Runs again when this changed (or a step before it ran again) |
|---|---|
| 7. Segmentation | `GRASSDB`, `GRASSLOC`, `STUDY_AREA`, `COL_ID`, `RESOLUTION`, `ENV_VARS0`, `CLIP_TO_PA`, `PA_BUFFER`, `SEGM_PCA`, `SEGM_PCA_AXES` (when not `0`), else `SEGM_PCA_VARIANCE` (when not `0`), `SEGM_THRESHOLDS`, `SMALL_SEGM_RADIUS`, `SMALL_SEGM_MERGE`, `MIN_SEGM_SIZE`, `CLIP_PERCENTILE`, a fixed `THRESHOLD_METHOD`, `palist.csv`, the data imported by `setup.py`, `segmentation_pca_par.py`, `pca_axes.py` |
| 8. Statistics of the segments | `STAT_AGG`, `RESOLUTION`, `ENV_VARS`, the files of `../inVars`, `get_mean_median_var.py`, `ehab_segm_core.py` |
| 9. Moran's I, variance and threshold | `THRESHOLD_METHOD`, `THRESHOLD_ALPHA`, `MORAN_NEIGHBOURS`, `moranvar.py` |
| 9. HFTs and plots | `SIMIL`, `SIMIL_CUTS`, `CLASS_METHOD`, `CLIP_PERCENTILE`, `HFT_SUBCLASSES` (when `True`), `SCENARIO`, `moranvar_plots.R` (e.g. its option `upper`), `CreateRadialPlot.R`, `subclasses.R` |

When an input file (in `../inVars`, or the study area in `pa/`) changed since
`setup.py` imported it, or `INVARS_FOLDER` changed, `run_hft.py` first runs
`setup.py` again with the same options, which imports the files that changed
(or those of the new folder) and fills `config.py` with them. The other options of
`config.py` (e.g. `FORCE_RESTART`) do not make any step run. To run again from
a step even if it is up to date, use `--from` with `segm`, `stats`,
`moranvar` or `plots`, e.g. `python3 run_hft.py --from stats`.

The steps can also be run by hand (steps 7 to 9 below). Each script first
checks the steps before it and, if one of them is out of date, stops without
doing anything and says what to run, for example:

```
ERROR: run the segmentation first (PA_BUFFER changed (5000 -> 500)).
Run 'python3 run_hft.py' to run every step that is needed, or 'python3 segmentation_pca_par.py'.
```

Every step can be run again safely: it replaces its previous files instead of
adding to them.

## Step 7. Segmentation (segmentation_pca_par.py)

To run it alone:

```
ulimit -n 8192            # allow many open files
export PYTHONNOUSERSITE=1 # ignore Python packages installed in ~/.local
python3 segmentation_pca_par.py
```

For every ID of `palist.csv` (see [A3](How-the-HFT-model-works#a3-segmentation-segmentation_pca_parpy)
for the details) it:

1. extracts its polygons and sets the working region to their bounding box
   grown by `PA_BUFFER`, on the grid of the first variable;
2. computes a standardised PCA of the variables of `ENV_VARS0` and keeps the
   first three components, the first `SEGM_PCA_AXES`, or those that explain
   `SEGM_PCA_VARIANCE` % of the variance (with `SEGM_PCA = False` it skips the
   PCA and uses the variables themselves);
3. segments the components (or the variables) with region growing (`i.segment`) at the
   thresholds of `SEGM_THRESHOLDS` (by default 0.1, 0.2, ..., 0.9), each one
   starting from the segments of the previous one: low thresholds give many
   small segments, high thresholds a few large ones;
4. merges the segments smaller than the minimum size into a neighbouring one;
5. saves every segmentation as `shp/park_segm_<id>_<k>.shp` (`k` = 1, 2, ...:
   the position of the threshold in `SEGM_THRESHOLDS`, 1 to 9 for 0.1 to 0.9)
   and as a raster of its segments, `tiffs/segm_<id>_<k>.tif`, and the value of
   every `k` in `csv/segm_thresholds.csv`.

The IDs are processed in parallel, one per worker (`EHAB_NPROC`, by default
the number of CPU cores - 1), each in its own temporary GRASS mapset. With a
single ID only one core is used. `i.segment` may use up to 10 GB of memory
per worker: with several IDs and limited RAM, reduce `EHAB_NPROC`.

When it finishes, `csv/segm_done.csv` lists the IDs done and `shp/` has one
segmentation per threshold and ID (nine by default). Opening them in QGIS shows how the segments grow with
the threshold. If it is interrupted, running it again resumes it: the IDs
already done are skipped and an interrupted ID starts again from scratch. If
something it depends on changed in the meantime (or with `FORCE_RESTART =
True`) it starts from scratch instead, and if it is up to date it does
nothing.

## Step 8. Statistics of the segments (get_mean_median_var.py)

To run it alone:

```
python3 get_mean_median_var.py
```

or, as in the quick start, from a Python session (`run_park(<id>)` processes
a single ID):

```
python3
from get_mean_median_var import *
run_batch_all()
exit()
```

For every threshold it reads the raster of the segments and, one variable of
`../inVars` after the other, computes for all the segments at once the mean
(or median, `STAT_AGG`), the variance and the number of pixels of each one
(seconds, also with tens of thousands of segments). The results are
saved in `csv/park_<id>_hri_results<k>.csv`, one row per segment (see
[A4](How-the-HFT-model-works#a4-statistics-of-the-segments)). Running it again replaces these files.

## Step 9. Threshold, HFTs and plots (moranvar.py)

To run it alone:

```
python3 moranvar.py
```

For every ID it:

1. computes, for every variable and threshold, the Moran's I of the segment
   means (how similar neighbouring segments are) and the area-weighted mean
   of the segment variances (how heterogeneous the segments are);
2. chooses the threshold with `THRESHOLD_METHOD` and writes the scores of
   every threshold and the one chosen to `csv/<id>_threshold.csv` (see
   [A5](How-the-HFT-model-works#a5-optimal-segmentation-threshold));
3. runs `Rscript moranvar_plots.R`, which classifies the segments of that
   threshold into HFTs and writes all the maps, plots and tables to
   `results/<STUDY_AREA>/<SCENARIO>` (see
   [A6](How-the-HFT-model-works#a6-classification-of-the-segments-into-hfts)).

To redo only the classification and the plots, for example after changing
`SIMIL` or `upper`, `run_hft.py` runs the R script alone; by hand:

```
Rscript moranvar_plots.R
```

Running `moranvar.py` again replaces its csv files.

## Step 10. Check the results

Look first at `results/<STUDY_AREA>/<SCENARIO>/<id>_moran_var_mean.png` (the selected
threshold) and `r2_<id>_hfts.png` (how much of the variance the HFTs explain)
and then, for each cut, at the map, the heatmap and the boxplots.
[Interpreting the outputs](Interpreting-the-outputs) explains every file.
`python3 run_hft.py --status` tells whether the results are up to date with
`config.py` and the input data.

### Comparing the HFTs of several runs

To see how similar the HFTs of other study areas or scenarios are, copy their `hft_means_*.csv` tables (in the folder of each
scenario, or of each cut with `SIMIL = 3`; their names have the study area, the scenario, the ID, the threshold and the
cut, so they do not replace each other) into `segm_optim/comparison` and run, from `segm_optim`:

```bash
Rscript hft_compare.R               # or --dir=<folder> --out=<folder of the results>
```

It writes the common table `hfts_all.csv` and the NMDS, tree, profiles, PCA and similarity plots to `comparison/results`.
The desktop app does the same in the tab *HFT comparator* ([Desktop app](Desktop-app#7-hft-comparator)).

## Processing another study area

1. Move the vector file of the previous study area out of `pa/` (or choose the
   new one with `--study-area`) and copy the new one there.
2. Replace the files in `../inVars` with the variables of the new study area
   (`setup.py` uses every GeoTIFF it finds there).
3. Delete `palist.csv` so that `setup.py` lists the IDs of the new study
   area, and run `python3 setup.py`.
4. Run `python3 run_hft.py`. The intermediate folders `csv`, `shp` and
   `tiffs` are started from scratch, and the results of the previous study
   area are kept in `results/<previous study area>`.

## Troubleshooting

| Message | Cause and solution |
|---|---|
| `No module named 'grass'` | The environment is not active (`conda activate ehabpy`), or GRASS is not found: see [Before running](Installation#before-running). |
| `ERROR: GRASS project not found: ...` | `GRASSDB` / `GRASSLOC` in `config.py` do not point to the project: run `python3 setup.py`. `GRASSDB` is the GRASS database, not the GRASS installation folder. |
| `ERROR: no GeoTIFF files (.tif) found in .../inVars` | The variables must be in `inVars` next to `segm_optim` (`../inVars` seen from `segm_optim`), or in its subfolder `INVARS_FOLDER`. |
| `INVARS_FOLDER = '...' in config.py: folder ... not found` | `INVARS_FOLDER` must be the name of a subfolder of `../inVars` (`''` for the files directly in it). |
| `... has a geographic CRS` | Reproject the variables to a projected CRS in metres, e.g. `gdalwarp -t_srs EPSG:32630` (step 1). |
| `... have different CRS` / `pixel size of ...` | Reproject or resample the variables to the same CRS and pixel size (e.g. with `gdalwarp`, step 1). |
| `several vector files in .../pa` / `has several layers` | Choose the study area with `--study-area` or the layer with `--layer`. |
| `column ... not found` / `... but the IDs must be integers` | Choose an integer ID column with `--col-id` (`cat` for one ID per polygon). |
| `ERROR: run the ... first (...)` | A step before the one you ran is out of date; the message says why. Run `python3 run_hft.py`, or the command given in the message. |
| `ERROR: the input data changed since setup.py imported them` | A file of `../inVars` or the study area file changed, or `INVARS_FOLDER` changed: run `python3 run_hft.py` (it runs `setup.py`) or `python3 setup.py`. |
| `The segmentation is up to date ...: nothing to do` | Not an error. To repeat it anyway: `python3 run_hft.py --from segm`. |
| `... is not a valid scenario name` | Use only letters, digits, `-` and `_` in `SCENARIO` (or `--scenario`), and do not end it in `_previous` (nor the name of `INVARS_FOLDER` when `SCENARIO` is empty). |
| `WARNING: results/.../<SCENARIO> already has results made with other options` | Not an error: the scenario name was used before with the options listed. Type another name, or let them be moved to `<SCENARIO>_previous`. |
| `module 'numpy' has no attribute ...` or other errors importing numpy / scipy | Python packages of `~/.local` are loaded instead of those of the environment: `export PYTHONNOUSERSITE=1` (`run_hft.py` does it by itself). |
| `Too many open files` | `run_hft.py` raises the limit by itself; to run the scripts by hand, run `ulimit -n 8192` first in the same terminal. |
| The computer runs out of memory | Reduce the parallel workers, e.g. `EHAB_NPROC=1 python3 run_hft.py`. |
| `Sin coincidencias entre ...` (no matches) | The segments of the csv files and of the shapefiles do not match: run `python3 run_hft.py --from segm`. |
| `WARNING: HRI file not found, park skipped` | Step 8 did not produce the statistics of that ID: see its messages. |
| `WARNING: variable files of config.py (ENV_VARS) not found in ../inVars, boxplots skipped` | The files of `ENV_VARS` are not in `../inVars`: run `python3 setup.py` again. The boxplots, heatmap and PCA biplot are skipped. |
| `there is no package called '...'` (R) | Update the environment: `conda env update -f environment.yml`. |
