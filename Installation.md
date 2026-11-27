The recommended way to get the full geospatial stack (GDAL, GRASS, R and all
Python packages) is **conda / mamba**.

> **Windows users:** GRASS GIS was not available from conda-forge for Windows
> until GRASS 8.5 (2026), so older native Windows conda environments cannot
> find the `grass` Python package (`ModuleNotFoundError: No module named 'grass'`).
> The installer of the [desktop app](Desktop-app) creates a native Windows
> environment with GRASS 8.5, but the HFT model does not run there yet: GRASS
> 8.5.0 of conda-forge for Windows cannot open its databases (see
> [Desktop app](Desktop-app#windows)). Use WSL2 (see
> [Windows: WSL2 setup](#windows-wsl2-setup) below): install it and follow the
> Linux instructions from inside the Ubuntu terminal, or install the desktop
> app there with its installer for Ubuntu (see [Desktop app](Desktop-app#windows)).

## Linux / macOS

You need to install [Anaconda](https://www.anaconda.com/download) (or
[Miniforge](https://github.com/conda-forge/miniforge)) in your system.

```
conda env create -f environment.yml
```

## Windows: WSL2 setup

WSL2 runs a real Linux (Ubuntu) inside Windows 10 (version 2004+) / 11, so the
Linux environment (including GRASS GIS) works unchanged.

1. Open **PowerShell as Administrator**, install WSL2 with Ubuntu and restart
   the computer when asked:

   ```
   wsl --install -d Ubuntu
   ```

2. Open **Ubuntu** from the Start menu and create your Linux user and password.
   All the following commands are run in this Ubuntu terminal, not in
   PowerShell.

3. Install Miniforge (conda) **inside Ubuntu** (a Windows Anaconda install is
   not visible from WSL), accept the defaults, and close and reopen the
   terminal:

   ```
   wget https://github.com/conda-forge/miniforge/releases/latest/download/Miniforge3-Linux-x86_64.sh
   bash Miniforge3-Linux-x86_64.sh
   ```

4. Get the code into your Linux home folder, either cloning the repository or
   copying an existing Windows folder (Windows drives are under `/mnt/c`,
   `/mnt/d`, ...). Do **not** use `sudo` for `git clone`, `cp` or `conda`:
   files created with `sudo` belong to `root` and you cannot edit them later.

   ```
   sudo apt update && sudo apt install -y git
   git clone https://github.com/monitoreo-obsnev/eHabpy.git ~/eHabpy
   # or: cp -r /mnt/c/Users/<your_windows_user>/Documents/eHabpy ~/eHabpy
   cd ~/eHabpy
   conda env create -f environment.yml
   ```

5. Keep the code, input data and GRASS database inside the Linux file system
   (e.g. `~/eHabpy`, `~/grassdata`): working on `/mnt/c/...` is much slower.
   The GRASS database is just an empty folder that will hold your GRASS
   projects; it does not exist until you create it:

   ```
   mkdir -p ~/grassdata
   ```

   This is the folder `GRASSDB` in `config.py` points to (`'~/grassdata'`).
   Do not confuse it with the GRASS *installation* folder printed by
   `grass --config path` (e.g. `~/miniforge3/envs/ehabpy/lib/grass85`), which
   the scripts find by themselves.

6. To open these files from Windows (e.g. to copy input data or to open the
   results in QGIS), run `explorer.exe .` in the Ubuntu terminal from inside
   `~/eHabpy`, or browse to `\\wsl$\Ubuntu\home\<your_linux_user>`.
   Do not use the copy under `\\wsl$\Ubuntu\mnt\wslg\distro\...`: it is a
   read-only view of the same files used internally by WSL, and there is no
   need to remount it read-write or change its owner with `chown`.
   On Windows 11 the GRASS GIS GUI also runs from Ubuntu with `grass`.

**"Permission denied" or "Read-only file system" when creating or editing
files:** check with `pwd` that you are working in
`/home/<your_linux_user>/eHabpy` and not under `/mnt/wslg/distro/...`. If
`ls -l ~` shows `root` as the owner of `eHabpy` (something was run with
`sudo`), take ownership back with (the same for `~/grassdata` if needed):

```
sudo chown -R $USER:$USER ~/eHabpy
```

From here on, follow the same steps as Linux users.

## Manual install

Alternatively, install the pieces yourself:

- **GRASS GIS 8** (8.3+) — from your distribution's packages, from
  https://grass.osgeo.org/download/ , or `conda install -c conda-forge grass`.
- **GDAL 3** command-line utilities and Python bindings (`osgeo`).
- **Python 3.10–3.12** packages (see `requirements.txt`):
  `pip install -r requirements.txt`
  (numpy, scipy, joblib, tqdm, geopandas, libpysal, esda, and earthengine-api,
  pyyaml and the MonitorEO package `monitoreo` for `get_vars_gee.py`; GDAL via
  conda/system).
- **R 4.x** with: `sf`, `terra`, `vegan`, `ade4`, `ggplot2`, `reshape2`,
  `RColorBrewer`.

## Before running

Open the terminal (the Ubuntu terminal on Windows), change to your
`segm_optim` folder using `cd` and activate the environment:

```
conda activate ehabpy
```

The scripts find the GRASS GIS *installation* by themselves. Only if they fail
with `No module named 'grass'`, also run (this is not your GRASS database):

```
export GISBASE=$(grass --config path)
export PYTHONPATH=$GISBASE/etc/python:$PYTHONPATH
```
