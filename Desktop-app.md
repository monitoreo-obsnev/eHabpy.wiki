The eHabitat+ desktop app is a window over the scripts of `segm_optim` to use eHabitat+ without the terminal: the
input variables at the plot and ecoregion scales, the download of input variables from the catalog of
[MonitorEO](https://github.com/monitoreo-obsnev/monitoreo), every option of the HFT model with its default value, the
run of the model and all its plots, with an interactive map of the HFTs over a basemap. It runs the same scripts
(`setup.py`, `run_hft.py`, `get_vars_gee.py`...), so it does exactly what the command line does, and both can be used
on the same folder.

It has five tabs: **Input variables**, **Download from MonitorEO**, **HFT mapping**, **Results** and **Similarity &
landscape** (not functional yet).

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
  /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/javimarlop/eHabpy/master/app/installer/macos/install.command)"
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
   bash -c "$(wget -qO- https://raw.githubusercontent.com/javimarlop/eHabpy/master/app/installer/linux/install.sh)"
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
  curl -fsSLo "%TEMP%\install-ehabitat.bat" https://raw.githubusercontent.com/javimarlop/eHabpy/master/app/installer/windows/install.bat && "%TEMP%\install-ehabitat.bat"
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
  bash -c "$(wget -qO- https://raw.githubusercontent.com/javimarlop/eHabpy/master/app/installer/linux/install.sh)"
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
Untick **auto** to stop the updates when the app opens (or set `EHAB_NO_UPDATE=1`). The package `monitoreo` is also
updated by itself to its last version of GitHub on every download from MonitorEO (or with **Update MonitorEO**).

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
  are processed is chosen in **HFT mapping**.
- **Set of variables**: a subfolder of `inVars` (`INVARS_FOLDER`). Its GeoTIFFs are the variables of the **plot
  scale** (the study area, with the fine pixel size at which the HFTs are mapped) and those of its subfolder
  `ecoregion`, the variables of the **ecoregion scale** (a coarser pixel size, for the similarity of the HFTs in their
  ecoregion), as the downloads from MonitorEO leave them. Both scales can have different pixel sizes and extents.
- **Add GeoTIFFs…** links the file into the folder (a hard link: it takes no more space) or, if it is on another disk,
  copies it. Unticking a variable moves it to the subfolder `_excluded`, which is not used; ticking it brings it back.
- The app checks what the model needs: the same projected CRS and the same square pixel size in all the variables of
  each scale, the NoData value, and that both scales have the same variables. **Show** draws a variable on the map.
- **Use this set in the model** saves it as `INVARS_FOLDER` in `config.py`.

### 2. Download from MonitorEO

It downloads variables of the catalog of MonitorEO (and of any collection or image of Earth Engine) with the package
`monitoreo`, through `get_vars_gee.py` (see [Variables from Google Earth
Engine](HFT-tutorial#variables-from-google-earth-engine-get_vars_geepy)): on the grid of the study area (with the buffer
`PA_BUFFER`) and on that of the RESOLVE 2017 ecoregions it touches, each one with its own pixel size, in
`inVars/<folder>` and `inVars/<folder>/ecoregion`.

- **Shared account of MonitorEO**: no Earth Engine account of your own, with the research EECUs of each month. Only
  direct downloads (it cannot export to Google Drive).
- **My Earth Engine account**: write your Google Cloud project registered in Earth Engine and press
  **Authenticate…** once on each computer (it opens the web browser). With it the large grids (the ecoregions) can be
  exported through Google Drive.
- The recipe (period, season, quality filters of MonitorEO, ESA WorldCover classes set to no data, variables and
  metrics) starts as that of `segm_optim/gee_vars.yaml`; it can be saved and loaded as YAML. **Show the plan** shows the
  grids, their sizes and the number of images without downloading anything.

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
scripts shows as they run, and **Stop** stops them (the segmentation resumes where it stopped).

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

Not functional yet: it shows the planned options (Mahalanobis similarity of each HFT in its ecoregion and the
landscape metrics of `ehab_optim.py`).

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
`model.py` (options of `config.py` and runs), `gee.py` (MonitorEO), `results.py` (plots and map of the HFTs) and
`jobs.py` (the scripts in the background, with their log and their cancellation). `envsetup.py` activates the conda
environment when the app is opened from the shortcut (so that GRASS, R and GDAL are in the PATH).

The app keeps its choices in `segm_optim/app_settings.json` and the last recipe of MonitorEO in
`segm_optim/app_recipe.yaml` (and a copy in the downloaded folder). `moranvar_plots.R` writes the colours of the HFTs
of each cut to `hft_colours_<id>_<k>_<cut>.csv`, so that the interactive map uses those of the plots.
