The eHabitat+ desktop app is a window over the scripts of `segm_optim` to use eHabitat+ without the terminal: the
input variables at the plot and ecoregion scales, the download of input variables from the catalog of
[MonitorEO](https://github.com/monitoreo-obsnev/monitoreo), every option of the HFT model with its default value, the
run of the model and all its plots, with an interactive map of the HFTs over a basemap. It runs the same scripts
(`setup.py`, `run_hft.py`, `get_vars_gee.py`...), so it does exactly what the command line does, and both can be used
on the same folder.

It has five tabs: **Input variables**, **Download from MonitorEO**, **HFT mapping**, **Results** and **Similarity &
landscape** (the similarity of the HFTs in their ecoregion, the landscape metrics and the THDI).

![The Results tab: interactive map of the HFTs of the cut p25 over a satellite basemap](images/app_results.jpg)

## Installation

The installer creates, without administrator rights, the whole conda environment of eHabitat+ (Python, GDAL, GRASS
GIS, R and its packages, Google Earth Engine, the package `monitoreo` of GitHub and pywebview, from the
`environment.yml` of the repository) with [micromamba](https://mamba.readthedocs.io), without installing Anaconda. It
downloads about 0.6 GB and takes about 2.5 GB on disk, only the first time. Then it puts a shortcut **eHabitat+** on
the Desktop that opens the app. There are installers for macOS, Windows and Ubuntu (Linux).

### macOS

- From a copy of the repository (downloaded as a zip from GitHub or with `git clone`): double click
  `app/installer/macos/install.command`. The first time, macOS may say that it cannot check the developer: right
  click > **Open** > **Open**.
- Or, without downloading anything first, paste this in the Terminal (it downloads the code to `~/eHabitat/eHabpy`):

  ```
  /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/monitoreo-obsnev/eHabpy/master/app/installer/macos/install.command)"
  ```

It installs in `~/eHabitat` (`micromamba` and the environment `env`) and creates the app **eHabitat+** on the Desktop
(it can be moved to Applications). Its messages go to `~/eHabitat/ehabitat.log`.

### Windows

**In WSL2 (recommended: everything works, the HFT model included).** On Windows the native installer (below) cannot
run the HFT model yet. WSL2, the Linux of Windows 10 (version 2004 or later) and 11 on x64 computers, runs the app of
Ubuntu with its installer:

1. Once: open **PowerShell as Administrator**, run `wsl --install -d Ubuntu` and restart the computer when asked; then
   open **Ubuntu** from the Start menu and create your Linux user (more details in
   [Installation](Installation#windows-wsl2-setup)).
2. In the Ubuntu terminal (it needs neither `sudo` nor `apt`):

   ```
   bash -c "$(wget -qO- https://raw.githubusercontent.com/monitoreo-obsnev/eHabpy/master/app/installer/linux/install.sh)"
   ```

3. On Windows 11 (WSLg) the window of the app opens on the Windows desktop, and Windows usually adds **eHabitat+** to
   the Start menu with the other apps of Ubuntu. It also opens with `~/eHabitat/ehabitat.sh` in the Ubuntu terminal.
   Without WSLg (Windows 10), or if the window does not open, `~/eHabitat/ehabitat.sh --browser` opens the same
   interface in the web browser of Windows.
4. The files of the app are in the Linux file system: `~/eHabitat/eHabpy` in Ubuntu, which the File Explorer of Windows
   shows as `\\wsl.localhost\Ubuntu\home\<your_linux_user>\eHabitat\eHabpy`: copy the input variables (`inVars`) and the
   study area (`segm_optim/pa`) there, not to `/mnt/c/...` (much slower for GRASS). The buttons of the app that open a
   folder or a link open them in the File Explorer and the web browser of Windows.

> The app and its installer for Ubuntu are tested on Ubuntu; in WSL2 they have not been tested yet.

**Native installer (without the HFT model for now).**

- From a copy of the repository: double click `app\installer\windows\install.bat` (if Windows warns: **More info** >
  **Run anyway**).
- Or, in the Command Prompt:

  ```
  curl -fsSLo "%TEMP%\install-ehabitat.bat" https://raw.githubusercontent.com/monitoreo-obsnev/eHabpy/master/app/installer/windows/install.bat && "%TEMP%\install-ehabitat.bat"
  ```

It installs in `%USERPROFILE%\eHabitat` (about 0.7 GB to download and 3.3 GB on disk), without
administrator rights, and creates the shortcut **eHabitat+** on the Desktop. Its messages go to
`%USERPROFILE%\eHabitat\ehabitat.log`. The window uses WebView2 (Microsoft Edge), which Windows 10 and 11 already have.
`%USERPROFILE%\eHabitat\eHabitat+ (with console).bat` opens the app showing its messages (useful if the window does not
open) and, with `--browser`, in the web browser.

What the installer does differently on Windows:

- **Visual C++ runtime**: micromamba needs `VCRUNTIME140.dll` and the other DLLs of that runtime, which a new Windows
  does not have until a program installs them. When micromamba does not open, the installer puts those DLLs (the
  package `vc14_runtime` of conda-forge) next to it, in `%USERPROFILE%\eHabitat\micromamba`. Where it cannot (the `tar`
  of Windows 10 does not open those packages), install the
  [Visual C++ runtime](https://aka.ms/vs/17/release/vc_redist.x64.exe) (it needs administrator rights) and open the
  installer again.
- **terra from CRAN**: conda-forge has not built `r-terra` for Windows since R 4.2, so `environment.yml` marks it with
  `[win: CRAN terra]`. On Windows the installer (and the updates of the environment by the app) leaves out the packages
  marked like that and installs them from CRAN (binary packages for Windows) once the environment exists.
- **OpenMP of GRASS GIS**: GRASS GIS 8.5 of conda-forge for Windows is built for `libomp140.x86_64.dll`, the OpenMP
  runtime of LLVM in Visual Studio, which Microsoft does not redistribute: without it no module of GRASS opens. The
  installer copies `libiomp5md.dll` of the package `llvm-openmp` (it only forwards to `libomp.dll` of that package, the
  same runtime) to `env\Library\bin\libomp140.x86_64.dll`, and checks that a module of GRASS runs.
- **Folder of the downloads**: the packages downloaded by micromamba go to a new folder `C:\ehp-<number>` that only
  the user can open, deleted at the end.
  From `%USERPROFILE%\eHabitat`, some files of the compilers that R brings would go over the 260 characters that
  Windows allows in a path.

> **The HFT model does not run yet on native Windows.** GRASS GIS is on conda-forge for Windows since GRASS 8.5
> (2026), but its build 8.5.0 (the only one, May 2026) cannot open any database: its drivers (`sqlite`, `dbf`, `ogr`)
> call the empty functions of `grass_dbstubs.dll` and answer `db_open_database() not implemented`, so the vector maps
> cannot have attributes and `setup.py` stops at `v.import`. The installer warns about it. Until conda-forge publishes
> a fixed build (then delete the folder `env` and open the installer again), use the app in WSL2 (above).
>
> Tested on Windows 11 (x64) in November 2026: the installer on a new Windows, the window of the app from the
> shortcut, R (sf with terra), the raster modules of GRASS GIS (`r.import`, `i.pca`, `i.segment`, `r.univar`...) and
> the update of the environment by the app.

### Ubuntu (Linux)

For Ubuntu LTS (22.04, 24.04) and other Linux distributions on x86_64 (GRASS GIS of conda-forge is not built for ARM
Linux). It needs neither `sudo` nor `apt`: the window of the app uses Qt WebEngine, installed inside the environment.

- From a copy of the repository, in a terminal:

  ```
  bash app/installer/linux/install.sh
  ```

- Or, without downloading anything first (it downloads the code to `~/eHabitat/eHabpy`):

  ```
  bash -c "$(wget -qO- https://raw.githubusercontent.com/monitoreo-obsnev/eHabpy/master/app/installer/linux/install.sh)"
  ```

It installs in `~/eHabitat` (about 1 GB to download and 4 GB on disk) and adds **eHabitat+** to the applications menu
and to the Desktop. It can also be opened with `~/eHabitat/ehabitat.sh` (with `--browser`, in the web browser), and its
messages go to `~/eHabitat/ehabitat.log`. If the window cannot open, the app opens the same interface in the web
browser. To uninstall it: `rm -rf ~/eHabitat ~/.local/share/applications/ehabitat.desktop` (and the launcher of the
Desktop).

### With a conda environment of your own

With the environment `ehabpy` of `environment.yml` (which already includes pywebview):

```
conda activate ehabpy
python app/ehabitat.py
```

In an environment created before the app existed, add the window with `pip install pywebview`.

### Updates

The app updates itself from this GitHub repository **every time it opens**: before showing its window it compares its
copy with the last commit of its branch (`master` unless the copy says otherwise) and, if there is a newer one, updates
the copy and opens the new version (a few seconds; without internet it opens the version it has).

- A copy **without git** (downloaded by the installer or as a zip from GitHub) gets the files of the new commit. The
  files of the repository that you changed since they were installed (e.g. `segm_optim/config.py` or
  `segm_optim/gee_vars.yaml`) are kept, and so is everything that is not part of the repository: `inVars`, the study
  area in `segm_optim/pa`, the results, the GRASS database... What was installed is recorded in
  `.ehabitat_version.json`. A commit without the app or older than the copy is never applied.
- A **git clone** is updated with `git pull --ff-only` of the branch it tracks. Git never overwrites local changes:
  when the clone has commits of its own, or changes in files that the new commits also change, the app leaves it as it
  is and says so (update it yourself with `git pull`).
- When `environment.yml` changed, the app also updates its conda environment in the background (`micromamba install`,
  the missing pip packages and, on Windows, the R packages that come from CRAN there) and then asks to restart.

**Check for updates** (bottom left) does the same while the app is open, and **Restart now** opens the new version.
Untick **auto** to stop the updates when the app opens (or set `EHAB_NO_UPDATE=1`). The package `monitoreo` (with the
catalog of MonitorEO) is also brought to its last version of GitHub every time the app opens (in the background, with
**auto** on), on every download from MonitorEO and with **Update MonitorEO**; the tab *Download from MonitorEO* shows
its version and commit and reloads the catalog when it changes, without restarting the app.

To install the environment again from scratch, delete the folder `env` of `~/eHabitat` (or `%USERPROFILE%\eHabitat`)
and open the installer again; if the environment exists and is complete, the installer only creates the shortcut.

## Using the app

The app works on the copy of eHabpy it belongs to (the folder shown at the bottom left): its variables in `inVars`,
the study area in `segm_optim/pa`, the options in `segm_optim/config.py` and the results in `segm_optim/results`.

### 1. Input variables

- **Study areas**: the vector file (GeoPackage, shapefile or GeoJSON), its layer, the ID column (an integer column;
  `cat` = one ID per polygon) and, optionally, the column with their names (found by itself when it is called name,
  nombre, SITE_NAME...). Each ID is a study area, mapped on its own (one or several polygons with the same ID, e.g.
  the protected areas of a region). When applied, the app copies the file to `segm_optim/pa`; which of its study areas
  are processed is chosen in **HFT mapping**. **From MonitorEO…** makes the file with MonitorEO: the burned area of a
  fire, protected areas or administrative units (see [Areas from MonitorEO](#areas-from-monitoreo)).
- **Set of variables**: a subfolder of `inVars` (`INVARS_FOLDER`). Its GeoTIFFs are the variables of the **plot
  scale** (the study area, with the fine pixel size at which the HFTs are mapped) and those of its subfolder
  `ecoregion`, the variables of the **ecoregion scale** (a coarser pixel size, for the similarity of the HFTs in their
  ecoregion), as the downloads from MonitorEO leave them. Both scales can have different pixel sizes and extents.
- The variables of the study area are listed **in the order of the model**, numbered: the first one defines the pixels
  analysed (its pixels with data, and the region of the model aligns with them) and they enter the PCA in that order.
  **↑ ↓** move a variable and **⤒** makes it the first one. The files keep their names: the order is kept in
  `variables_order.txt` of the set, which `setup.py` follows (then that of `ENV_VARS` in `config.py`, then by name).
  For the set used by the model, **HFT mapping** runs `setup.py` again (it does not import the maps again) and the
  steps from the segmentation. The names are shown without their common start, and a column with the same value in
  all the variables (pixel size, size, NoData, CRS) is shown once above the table.
- **Add GeoTIFFs…** links the file into the folder (a hard link: it takes no more space) or, if it is on another disk,
  copies it. Unticking a variable moves it to the subfolder `_excluded`, which is not used; ticking it brings it back.
- The app checks what the model needs: the same projected CRS and the same square pixel size in all the variables of
  each scale, the NoData value, and that both scales have the same variables. **Show** draws a variable on the map.
- It also warns when the variables do not cover a study area to process: *The variables cover about 61 % of study
  area 1 (Sierra Nevada): the rest will have no HFTs.* (the part inside all the variables and with data in the first
  one, read at a reduced resolution), or an error when a study area has no data at all. `setup.py` prints the same
  warnings before importing the variables.
- The ecoregion scale shows whether it holds **RESOLVE ecoregions** or a **comparison area** (with its name), and the
  folder `ecoregion/study_area` when it has one (the study area at the pixel of the ecoregion grid, see below).
- **True colour**: the folder `rgb` of a set, when the recipe downloaded one (see below), is shown under the plot scale;
  **Show** draws it on the map, with the red, green and blue stretched together between their percentiles 2 and 98. It
  is only to look at the study area as the variables saw it, not a variable of the model.
- **Use this set in the model** saves it as `INVARS_FOLDER` in `config.py`. A folder with only a comparison area (a
  download with *Only the ecoregion or comparison area* to a new folder) is listed as *comparison area only*: it has no
  variables of the study area, so it cannot be used in the model, only in **Similarity & landscape**.

#### Areas from MonitorEO

**From MonitorEO…**, next to the file of the study areas and to the comparison area (tab *Download from MonitorEO*),
makes a vector file with MonitorEO in Earth Engine, with the account of *Download from MonitorEO*. Each one is a folder
of `segm_optim/areas` with a GeoPackage of polygons in the WGS 84 / UTM zone of their centre, whose fields `cat` (the
ID of each area) and `name` make it a file of study areas as it is, its record (`area.json`) and a `README.txt` with how
it was made and its references. **Use as study areas** shows it in *Study areas* (press **Use these study areas** to
apply it) and **Use as comparison area** makes it the area of the ecoregion grid. *Made before* lists the areas of the
folder.

- **Burned area of a fire**: the perimeter of the pixels burned between a period before and a period after the fire
  (the burn severity of MonitorEO, with its pixel filters): the median NBR of the images of each period, the burn index
  (**dNBR** with the classes of the USGS, Key & Benson 2006; **RBR**, Parks et al. 2014, without classes; or **RdNBR**,
  Miller & Thode 2007, with its classes) and the pixels from the value from which a pixel is burned (by default dNBR 0.1
  or RdNBR 0.069; the RBR needs one), joined when they touch, without the patches smaller than the *smallest patch*
  (1 ha) and with the smaller unburned islands filled. The fire is searched in the rectangle of the study area grown
  by some metres (1000 m by default), or in the polygons of a vector file (a burned area for each one). Sentinel-2
  (10 m), Landsat (30 m) or, for the RdNBR, MODIS (500 m). The **unburned ring** is the band of the width you choose
  (500 m by default) outside the burned area with its holes filled, starting at some metres from it (0 by default):
  e.g. the burned area as the study area and the ring as the comparison area of its HFTs. For the fire of Los Guájares
  (September 2022), the dNBR of Sentinel-2 between July–August and late September–October 2022 gave 5,227 ha in less
  than a minute, which overlap the burned area delimited by hand with the dNBR
  (`pa/Guajares_zona_quemada_dNBR2022_10m.gpkg`, 5,396 ha) with an intersection over union of 0.91. The folder keeps the files of MonitorEO in `monitoreo/` (the perimeter in EPSG:4326, the table of the
  burn index and its README), and the GeoTIFF of the burn index if you ask for it.
- **Protected areas (WDPA)**: the protected areas of the World Database on Protected Areas whose name has the words
  written (or only its Ramsar sites), or by their WDPA ID (the number of protectedplanet.net; several separated by
  commas, e.g. `389011, 389012`), with their WDPA ID, designation, IUCN category, country and area in km² (the one
  reported to WDPA or, marked with *, that of its polygons when none was reported; — when WDPA has neither); each one
  ticked is an area, or all of them joined into one. Their polygons are simplified by 10 m. **Show them on the map**
  (or **Map** in a row, which also highlights it) draws the outlines of all those found on a map of the dialog, in one
  request to Earth Engine (about 20 s with the shared account) and without making any file, to tell apart protected
  areas with similar names before making the file. The file made gives its area in km² too (that of a burned area,
  in ha).
- **Administrative units (GAUL)**: the units of FAO GAUL 2025 of level 1 (regions, states...) or 2 (provinces,
  districts... in Spain the provinces), by their name and optionally a country (ISO3 code), in the same way.

### 2. Download from MonitorEO

It downloads variables of the catalog of MonitorEO (and of any collection or image of Earth Engine) with the package
`monitoreo`, through `get_vars_gee.py` (see [Variables from Google Earth
Engine](HFT-tutorial#variables-from-google-earth-engine-get_vars_geepy)): on the grid of the study area (with the buffer
of the study area of **HFT mapping**, `PA_BUFFER`, or the one written in **Buffer**) and on that of the RESOLVE 2017
ecoregions it touches, or of a comparison area of your own, each one with its own pixel size, in `inVars/<folder>` and
`inVars/<folder>/ecoregion`. The help of **Buffer** says how much the empty field is (e.g. *empty = 500 m, the buffer
of the study area in HFT mapping*), and warns when the buffer written is smaller: the model would work on a border
without data. The plan and the download warn about it too.

- **Shared account of MonitorEO**: no Earth Engine account of your own, with the research EECUs of each month. Only
  direct downloads (it cannot export to Google Drive).
- **My Earth Engine account**: write your Google Cloud project registered in Earth Engine and press
  **Authenticate…** once on each computer (it opens the web browser). With it the large grids (the ecoregions) can be
  exported through Google Drive.
- The recipe (period, season, quality filters of MonitorEO, land cover mask, conditions, variables and metrics) starts
  as that of `segm_optim/gee_vars.yaml`; it can be saved and loaded as YAML. **Show the plan** shows the
  grids, their sizes, the number of images of each variable in its period (with a warning when a variable has none or
  very few) and the size of the whole download, by grid and in all, without downloading anything.
- The recipe is checked with MonitorEO while it is edited or loaded (without Earth Engine): a variable or a condition
  that would make the download fail is marked in red with the reason (e.g. the snow cover frequency with a metric other
  than the mean), and the download or the plan does not start until it is fixed. The warnings of the pixel filters
  that remove what a variable measures show below the variables.
- **Variables of the recipe**: **Add from the catalog…** (the variables of MonitorEO, of all its sensors: Sentinel-2,
  Landsat, MODIS, the elevation and slope of the Copernicus DEM, the climate of ERA5-Land, TerraClimate, CHIRPS and
  WorldClim; the dialog asks only for what each one takes: no metric or temporal aggregation for the *fixed layers*,
  the elevation, the slope and the BIO variables of WorldClim; only the mean for the snow and cloud frequencies, SCF and
  CF; and the RBR and the RdNBR, which compare a period before and a period after a fire, are not variables of a
  recipe: they lead to the [burned area](#areas-from-monitoreo)), **Other collection or image…**
  (any image or collection of images of Earth Engine by its ID, e.g. of its [data
  catalog](https://developers.google.com/earth-engine/datasets), which its *Source* *Earth Engine data catalog
  (search)* searches by words in English, optionally only among the datasets over the study area and, the
  collections, with images in the period of the recipe; it searches a dated copy of the index of the catalog in
  MonitorEO, so the newest datasets may be missing, and finding a dataset does not make it suitable: check its
  resolution, method and licence on its page; its *Source* *Ready to use* has data already set: the annual
  precipitation of OpenLandMap, about 1 km, a climatology of 2007–2018 that averages WorldClim, CHELSA Climate, IMERG
  and SM2RAIN-ASCAT, the sum of its 12 monthly bands, which **Add from the catalog…** also offers with the
  precipitation of the catalog, PRECIP and BIO12) and **GEE Community Catalog…** (the images and
  collections of images of the [GEE Community Catalog](https://gee-community-catalog.org), shared by the community of
  Earth Engine: about a thousand, by theme or searching their title, ID, provider or tags, from the copy of its index in
  MonitorEO). **Read** asks Earth Engine what the ID is (only its metadata: nothing is computed; the first time it
  connects with the account above): its bands, whether it is a fixed image or a collection with dates, and the scale,
  offset and unit of the band when its record gives them, with its title, provider, licence and page. The GEE Community
  Catalog does not give the units or the scale of the bands: read them in the page of the dataset and write them in
  *Scale and offset* and *Unit* (in UDUNITS, e.g. `g kg-1`). *Band* takes several bands separated by commas (*All*
  writes every one), and *Combine the bands* turns them into one value on each pixel, their sum (e.g. 12 monthly bands
  into the annual total) or their mean (e.g. the depths of a soil), with MonitorEO 0.3.50 or later. A collection is
  aggregated over the period of the recipe or
  over *its own* (e.g. a dataset of other years: the dialog warns when its first image is after the end of the
  period). The pixel filters of MonitorEO are only for the variables of its catalog; the land cover mask applies to
  every variable.
- **Metrics and between years**: the metrics of the images of each pixel (one file each) and, with an *Annual*,
  *Monthly* or *Every 16 days* aggregation, the metric between the years: mean, median, min, max, std, the
  percentiles p10, p25, p75 and p90 and, with MonitorEO 0.3.46 or later, `cv`, the coefficient of variation
  (100 × standard deviation / mean, in %). A metric between years of a recipe written by hand that is not in the list
  stays when the recipe is saved. Two shortcuts of **Add from the catalog…** give the attributes of the functioning of
  ecosystems that a CV measures:
  - **Seasonality (seasonal CV)**: `temporal: annual`, `metric: cv`, `interannual: mean`, the CV of the images of each
    year, then the mean of the years. It is the CV of all the valid images of each year, not of monthly composites as
    in the literature of ecosystem functional types (e.g. [Alcaraz-Segura et al., 2013](https://doi.org/10.3390/rs5010127)), so the season with more clear
    images (summer, where winters are cloudy or snowy) weighs more; with a season in the recipe, it is the CV within
    that season. Not for the snow and cloud frequencies (SCF, CF), which only take the mean.
  - **Interannual variability (CV)**: `temporal: annual`, `metric: mean`, `interannual: cv`, the CV of the annual means:
    how stable the variable is from one year to another. With few years it is unstable (its relative error is about
    1/√(2n): about 25 % with the 8 years of Sentinel-2); MODIS (since 2000) or Landsat suit it better.

  The CV only has a meaning for a variable with a true zero and positive values (precipitation, NDVI of vegetation,
  albedo): the dialog warns when it is chosen for a temperature in °C or an index that crosses 0 (NDWI, LSWI, NDSI,
  NBR, NDCI), whose mean can be near 0. CV layers have long tails: a `CLIP_PERCENTILE` above 0 in the HFT model helps,
  and `cor_<id>_vars.png` shows whether the CV repeats the gradient of the mean. With an older MonitorEO the CV does not
  show, and a recipe with it is marked: press **Update MonitorEO**.
- **Land cover mask** (section *Period and quality*): the pixels of some land covers are left out of every variable
  (no data). Choose the land cover map (ESA WorldCover, Dynamic World, CORINE Land Cover, only in Europe, or MODIS
  MCD12Q1), the year of the map, any of those available (ESA WorldCover 2020 and 2021; Dynamic World every year since
  2016; CORINE 1990, 2000, 2006, 2012 and 2018; MODIS 2001 to 2025; the one closest to the end of the period is
  chosen first), and the land covers to leave out: water, trees, grassland, wetlands, cropland, shrubland, built-up,
  bare ground, snow and ice. They are the same for every map (the table of correspondences of MonitorEO), so they stay
  when the map changes; hovering one shows the classes of the chosen map that it takes, and the note below lists the
  classes left out. A pixel is left out when those land covers cover half of it or more, and where the map has no
  data. A recipe with the option of before (`exclude_landcover`, classes of ESA WorldCover 2021) is shown as the land
  covers of ESA WorldCover 2021 that have those classes, with a warning.
- **Conditions on variables** (section *Period and quality*): keep only the pixels where variables of the catalog are
  within some values (all the conditions at once), e.g. the elevation above 1500 m or the annual precipitation of
  TerraClimate (its sum of each year, the mean between years) below 600 mm; the others are no data in every variable of
  both grids. A variable with dates is aggregated over the period and season of each variable, or over its own period,
  with the metric chosen (the mean by default; a CV is in %); the fixed layers have no dates. In the recipe they go
  with the land cover mask in `where`.
- **True colour of the study area** (under the variables): the red, green and blue reflectance of the same images and
  pixels as a variable of the recipe of Sentinel-2 or Landsat (or the cloud frequency of MODIS), with its period,
  season, pixel filters and conditions, aggregated with a metric (median by default; also mean, min, max, the colour of
  the image where the variable is lowest or highest, or a percentile), downloaded with the study grid to
  `inVars/<folder>/rgb` (`rgb: {index: NDVI, sensor: Sentinel-2, metric: median}` in the recipe). It is not a variable of
  the model.
- **Area of the grid** (section *Ecoregion or comparison area*): *RESOLVE ecoregions that the study area touches* (the default) or *A
  comparison area (vector file)*: a GeoPackage, shapefile or GeoJSON (and its layer, if it has several) whose
  polygons are the area of the second grid, inside or outside the study area. **From MonitorEO…** makes it: the
  unburned ring around a burned area, protected areas or administrative units (see
  [Areas from MonitorEO](#areas-from-monitoreo)). When the ecoregions or the comparison
  area do not contain the study area, the variables of the study area are also downloaded at the pixel of that grid,
  to `ecoregion/study_area`, for the statistics of the HFTs in the similarity.
- **Grids**: *Both grids*, *Only the study area* or *Only the ecoregion or comparison area*. To compare the HFTs with a
  comparison area and keep the ecoregions of the study area, download the area alone to a new folder: when the folder
  already holds the ecoregion grid of another area, the app warns before replacing it and suggests a new folder name
  (e.g. `gee_guajares_sierra`).

Cite MonitorEO as: Observatorio de Cambio Global de Sierra Nevada (2026). MonitorEO [Software]. Zenodo.
https://doi.org/10.5281/zenodo.23814894

### 3. HFT mapping

**Study areas to process**: tick the study areas (IDs) of the file to run, with their names and areas (search by ID or
name; **All** / **None**). The choice is saved at once in `palist.csv`; changing it makes the segmentation run
again. All the study areas ticked are processed in the same run, each one on its own (with **CPU cores**, several at
the same time).

Every option of `config.py` with its explanation and its default value (an orange dot marks those that are not at
their default; **Default values** restores them). **Run the model** saves the options, writes `palist.csv`, runs
`setup.py` when the study area or the variables have to be imported into GRASS, and `run_hft.py`, which only runs
the steps that are out of date. If the scenario already has results made with other options, the app warns first
(they would be moved to `<scenario>_previous`). **CPU cores** is `EHAB_NPROC` of the segmentation. The log of the
scripts shows as they run, with two progress bars: the step it is in (segmentation, statistics of the segments,
Moran's I and threshold, HFTs and plots, with its percentage) and the whole model; while `setup.py` imports the data
there is no percentage. **Stop** stops them (the segmentation resumes where it stopped).

**Axes of the PCA** (with **Segment axes of a PCA**): **The first 3 axes** of the PCA, as always; **A number of
axes**, the first N in every study area (all of them if an area has fewer; `SEGM_PCA_AXES`); or **The axes that explain
a % of the variance**, the first ones that together explain at least the % of the slider (50 to 100 %;
`SEGM_PCA_VARIANCE`). **See the PCA in the study area** computes the PCA of the variables of the set of the model in
each study area chosen (the same as the segmentation, without segmenting), says under the field how much of the variance
the axes chosen explain in each area and which variables they hardly take, and opens the viewer of the PCA (**Loadings
of the variables on each axis…** opens it again): a table with a row for each variable and a column for each axis, whose
cells are the loadings, the correlation of the variable with the axis (from −1 to 1, orange positive and blue negative;
the sign of an axis is arbitrary, what matters is which variables load strongly and whether they go the same way), with
the % of the variance of each axis and the cumulative % below. The last column is the % of the variance of each variable
that the first axes take (the sum of its squared loadings, 100 % with all of them): a variable that they take less than
50 % of is marked, as the segmentation hardly sees it, and the column on which it loads says how many axes it needs.
Clicking an axis, or moving the slider, changes the number of axes; **Use the first N axes** sets it in the form. With
several study areas, each one has its own PCA (chosen at the top of the viewer). Each axis used weighs the same as the
first one in the segmentation, however little of the variance it explains. The log of the segmentation,
`processing_metadata.txt` and `pca_axes_<id>.csv` in the results say which axes were used.

**Parameters files**, to use the same method in another study area or share it with other users: **Save to a file…**
writes a YAML file with the options of the HFT model and of the similarity (those of `config.py`), the recipe of
MonitorEO of the set of variables of the model (`inVars/<set>/gee_vars.yaml`, or else the last recipe of the app) and
the order of the variables. What belongs to the study area or the computer is left out: the study area, its IDs and
pixel size, the variables imported, the set of variables, the scenario, the GRASS database and the folders or files of
the comparison area and the ecoregions. **Load from a file…** shows first what it changes (each option, its value now
and in the file) and, when loaded, writes those options in `config.py`, makes the recipe the one of **Download from
MonitorEO**, to download the same variables in the new study area into a new folder, `inVars/gee_<study area>` (or
`gee_<study area>_2`... if it exists), so that the variables of another study area are not replaced (it warns when the
recipe fixes a CRS, which may not suit the new area), and applies the order of the variables to those of the set of
the model with the same names (without their number prefix): if the set does not have them yet, load the file again
after downloading them. The changes not saved in the forms are lost (the dialog warns). A file with a value that is
not valid, or with a recipe that the app could not read, is refused without changing anything; loading waits until the
model, the similarity or a download finish. Every run of the model also writes `parameters.yaml` in the folder of its
results, so the parameters of any result can be loaded later. On the command line, from `segm_optim`: `python3
parameters.py save <file>`, `python3 parameters.py show <file>` (what loading it would change) and `python3
parameters.py load <file>`.

### 4. Results

Choose the **project** (the file of the study areas), the scenario, the **study area** (when the run had several:
its ID and name) and the **cut (percentile)** of the tree (p10 … p90, from more HFTs to
fewer; the suggested one is the closest to the elbow of the R² curve). The interactive map shows the HFTs over a
basemap (satellite, OpenStreetMap, topographic, PNOA orthophoto...), with the colours of the plots, the legend with
the area of each HFT (click to hide it) and, when a segment is clicked, the profile of its HFT. The study area shown
has a black outline and the other study areas of the file a dashed one (white if they have results of that run: click
it to show them). Below, all the plots of
the cut and of the scenario (click to see them at full size, with zoom) and their tables. See
[Interpreting the outputs](Interpreting-the-outputs).

### 5. Similarity & landscape

Runs `similarity.py` ([Similarity and landscape metrics](Similarity-and-landscape-metrics)) on the HFTs of a
scenario and shows its results:

- **Starting HFTs**: the scenario (study area / scenario of *Results*), the cut of the tree (the suggested one by
  default, with its number of HFTs) and the file of the ecoregions (`ecoregion/ecoregions.gpkg` of the set of
  variables, or one of your own). It shows the grid of the ecoregion variables (pixel, size, CRS) and the pairs of
  variables of both scales: each variable of the HFTs must have its file in the folder `ecoregion`, with the same
  name.
- **Ecoregion or comparison area** (`ECOSIM_AREA`): the ecoregions of the set of variables of the HFTs (the default)
  or any other folder of `inVars` with the same variables, e.g. a comparison area downloaded alone, with its kind,
  name and pixel; it says which grid gives the statistics of the HFTs (`ecoregion/study_area` when the area does not
  contain the study area) and warns when the HFTs would get no pixels.
- **Similarity options**: the **pixel size** of the similarity, detected from the ecoregion variables (the first
  choice, the default) or a multiple of it (×2, ×5, ×10, or *Other…*), with the size of the grid and the memory it
  needs; the **classes compared**, the HFTs or, when the HFT model made them, the
  [subclasses](Similarity-and-landscape-metrics#subclasses) of their pixels (`hft_<n>_sub_<y>`); the statistic of the threshold (mean or median), the neighbours of the patches (8 or 4), the minimum cover
  of a pixel by its HFT and the optional marine ecoregions. They are the `ECOSIM_*` options of `config.py`: *Save
  options* writes them there, and *Compute the similarity* saves them before running.
- **HFT pixels at this pixel size**: how many pixels of the similarity grid every HFT has with the chosen pixel size
  and minimum cover, and which ones will not be compared (too few) or have an unstable covariance (few). Change the
  pixel size to see it change before running.
- **Run**: *Compute the similarity* runs `similarity.py` with its log, as the HFT mapping (it asks before replacing a
  run with the same cut and pixel size). It cannot run at the same time as the HFT model.
- **Results**: the runs of the scenario (cut and pixel size), with how to read them, the indices of the study area
  (`thdi_res.csv`: TerrEco, SIH, THD, THR, THDI, each with what it means), the similarity and patches of every HFT
  (`hri_results.csv`; click a row to read its results in words and see that HFT on the map), the fragmentation of its
  similar areas (the landscape metrics of FRAGSTATS: PLAND, PD, LPI, AREA_MN, ED, ENN_MN, AI, COHESION, MESH...), a ⓘ
  on every column that explains it, a guide to all the metrics at the end, an interactive map of the similarity (0 to 1, with the threshold of the HFT) or of the similar areas
  (patches as large as the HFT in red) of the chosen HFT, with the ecoregion and the study area, and the plots of
  `similarity_plots.R`. Zoomed in, the map shows the pixels at their full resolution. The runs with a comparison area
  are listed with its name, and the map draws its polygons. Basemaps: OpenStreetMap, satellite (Esri), the cloudless
  mosaic of Sentinel-2 of 2023 (EOX, [s2maps.eu](https://s2maps.eu), free for non-commercial use, CC BY-NC-SA 4.0),
  topographic and the PNOA orthophoto (Spain).

![The tab Similarity & landscape: similarity of an HFT of Guajares in its ecoregion, with 100 m pixels](images/app_similarity.jpg)

### 6. Landscape metrics

The 133 landscape metrics of FRAGSTATS, as the R package landscapemetrics computes them, of maps of patches of your
own, without the similarity ([Landscape metrics](Landscape-metrics)): rasters of classes or polygons, e.g. the same
habitat at several dates to follow its fragmentation.

- **Maps of patches**: *Add maps…* adds rasters or polygon files, one per date (the year in the name becomes its
  label, and they are sorted by it). For each map, the classes of the raster, or the column of the classes of the
  polygons and its values, with their areas or number of polygons: click those that are habitat (the other maps of the
  series take the same). It warns when the maps are not comparable.
- **Options**: the name of the run (its folder in `segm_optim/landscape`), what to measure (a habitat, or every class
  and the landscape), the neighbours of the patches (8 or 4), the edge depth of the core areas, the pixel size of the
  polygons, an optional boundary of the landscape and the metrics (the fragmentation set, all of them, or chosen ones).
- **Run**: *Compute the landscape metrics* runs `landscape_metrics.py` with its log.
- **Results**: the runs, with the habitat of every map, the **change of every metric between the first and the last
  map** (with its reading: more or less fragmented, loss or gain), a **chart of every metric over the maps** (one line
  per class with *All*), the landscape-level metrics, the tables of classes, landscape and patches, the plots and the
  notes of the run. *Load its maps and options* puts them back in the form to run it again with changes.
- **Patches**: a map of the patches of every map, coloured by their area, class, distance to the nearest patch, core
  area index or shape, with the boundary; the tooltip of a patch gives its metrics.
- **Guide to the metrics**: every metric of landscapemetrics by level and type, with what it measures and how to read
  it; click one for its page in the manual of landscapemetrics.

### 7. HFT comparator

Shows how similar the HFTs of **several runs** are (other study areas, other scenarios, other thresholds, cuts or
options of the model), made with the same variables. It uses every table of HFTs (`hft_means_<study area>_<scenario>_<ID>_<k>[_<cut>].csv`)
in the folder `segm_optim/comparison`, runs `hft_compare.R` and shows its results:

- **Tables to compare**: the CSV files of the folder, with their HFTs, sources (study area / scenario / ID / cut), number
  of variables and pixel size; **Remove** deletes one from the folder. **Add from the results** copies the tables of a
  scenario of *Results*: the suggested cut, all the cuts in one table, or each cut in its own table. The tables are named after
  their study area, scenario, ID, threshold and cut, so those of different runs never replace each other and need no
  renaming (tables of older runs get that name when they are copied). Others can be copied by hand into the folder, with any name.
  It warns when the tables have different pixel sizes.
- **Compare the HFTs** runs the comparison with its log and progress bar. Only the variables that all the tables have are
  used, standardized over all the HFTs together.
- **Results** (in `segm_optim/comparison/results`, every plot with a `.csv` of its data): the common table of all the HFTs
  with a unique label (`study area/scenario/ID/cut/HFT<n>`) and a code of the source (A1 = HFT 1 of the source A,
  `hfts_all.csv`), the NMDS, the tree (Ward), the profiles of the variables, the PCA biplot, the similarity between all the
  HFTs (1 - distance / maximum distance of the standardized means), the most similar HFT of every other source
  (`best_matches.csv`), the mean similarity between sources, and the radar plot of each source.

## Other ways to open it

```
python app/ehabitat.py --browser   # the interface in the web browser, without pywebview
python app/ehabitat.py --debug     # the window with the developer tools
```

## Troubleshooting

- **macOS asks whether eHabitat+ can access the files of Downloads, Documents or Desktop**: it happens the first time
  when the copy of eHabpy is in one of those folders (macOS protects them); allow it, or the app waits without opening
  its window. With the code in `~/eHabitat/eHabpy` (the installer pasted in the Terminal) macOS does not ask.
- **The window does not open**: see `~/eHabitat/ehabitat.log` (macOS) or open `eHabitat+ (with console).bat`
  (Windows). `--browser` opens the same interface in the web browser.
- **GRASS, R or GDAL "not found"** at the bottom left: the environment is incomplete; install it again (delete the
  folder `env` and open the installer).
- **A step of the model fails**: its messages are in the log of the tab **HFT mapping**; the same command can be run
  in a terminal from `segm_optim` (see [Troubleshooting](HFT-tutorial#troubleshooting)).

## How it is made

`app/ehabitat_app`: `main.py` opens the window (pywebview) with the interface (`ui/`, HTML and JavaScript, with
Leaflet included) served by a local HTTP server (`server.py`: 127.0.0.1, a random port and a secret token in every
address). The interface calls the functions of `api.py`, which use `inputs.py` (GeoTIFFs and study area, with GDAL),
`model.py` (options of `config.py` and runs), `gee.py` (MonitorEO), `areas.py` (the areas from MonitorEO: burned
areas, protected areas and administrative units), `results.py` (plots and map of the HFTs),
`ecosim.py` (options, runs and results of the similarity) and `jobs.py` (the scripts in the background, with their log and their cancellation). `envsetup.py` activates the conda
environment when the app is opened from the shortcut (so that GRASS, R and GDAL are in the PATH).

The app keeps its choices in `segm_optim/app_settings.json` and the last recipe of MonitorEO in
`segm_optim/app_recipe.yaml` (and a copy in the downloaded folder). `moranvar_plots.R` writes the colours of the HFTs
of each cut to `hft_colours_<id>_<k>_<cut>.csv`, so that the interactive map uses those of the plots.
