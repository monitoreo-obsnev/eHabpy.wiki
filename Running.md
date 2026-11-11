This is the short version. The
[extended tutorial](HFT-tutorial) explains
every step, option and output of the HFT module in detail.

1. Copy all input variables (GeoTIFF, all with the same CRS and pixel size)
   to an `inVars` folder next to `segm_optim` (`../inVars` seen from
   `segm_optim`). The map name of each variable is its file name
   (`precip.tif` → `precip`). To try another set of variables without
   removing these, copy it to a subfolder of `inVars` and set
   `INVARS_FOLDER` in `config.py` to its name: its results go to a scenario
   with that name (see [Several sets of variables](HFT-tutorial#several-sets-of-variables-invars_folder)).
   Or download them from Google Earth Engine, for the study area and its
   ecoregions, with `get_vars_gee.py` (after step 2; see
   [Variables from Google Earth Engine](HFT-tutorial#variables-from-google-earth-engine-get_vars_geepy)).

2. Copy the vector file of the study area (`.gpkg`, `.shp` or `.geojson`) to
   the `segm_optim/pa` folder. Its file name is also the name of the GRASS
   project and of the study area map (`pa/guajares.gpkg` → `guajares`), so
   rename the file if you want another name.

3. From the `segm_optim` folder run the setup script:

   ```
   python3 setup.py
   ```

   It creates the GRASS GIS project (called *location* before GRASS 8.4)
   named after the study area in the GRASS database folder `GRASSDB` of
   `config.py` (by default `~/grassdata`), with the CRS of the variables,
   imports the variables and the study area into its `PERMANENT` mapset,
   writes `palist.csv` with all the IDs of the study area and fills the
   required options of `config.py` (`GRASSDB`, `GRASSLOC`, `ENV_VARS0`,
   `STUDY_AREA`, `COL_ID`, `RESOLUTION` and `ENV_VARS`) from the data. Use
   another GRASS database folder with, e.g.:

   ```
   python3 setup.py --grassdb ~/grassdata
   ```

   `python3 setup.py --help` lists the other options: `--study-area` when
   there are several vector files in `pa`, `--col-id` for the column with the
   IDs of the study areas (default `cat`, one ID per polygon) and
   `--overwrite` to import all the maps again. Running it again only imports
   what is not in the project yet or whose file changed since it was imported,
   and keeps an existing `palist.csv`. If you were given a ready-made GRASS project, copy its whole
   folder into your GRASS database (e.g. `~/grassdata/guajares`): it is used
   when its name is that of the study area file.

4. Edit `palist.csv` to process only some of the IDs, and check the other
   options in `config.py` (`PA_BUFFER`, `SMALL_SEGM_RADIUS`,
   `THRESHOLD_METHOD`, `SIMIL`, `STAT_AGG`, ...). The output
   folders of `segm_optim` (`csv`, `shp`, `tiffs`, `results`) are created
   automatically.

5. The results of each study area (HFT maps and shapefiles, radar plots,
   boxplots of the pixel values of each variable by HFT, heatmaps of the HFT
   profiles, PCA biplots of the HFTs and the variables, the correlation
   between the variables, the variance of the variables explained by the
   HFTs, the other plots,
   `overall_optim_thresholds.csv` and `processing_metadata.txt`) are saved in
   a folder of their study area and **scenario** (`SCENARIO` in `config.py`;
   if empty, the name of `INVARS_FOLDER`, or `base`),
   `results/<study area>/<scenario>` (e.g. `results/guajares/base`), so that
   the results of different options can be kept apart. They are kept when another study area or scenario is
   processed. When the same scenario is processed again, its previous results
   are moved to `results/<study area>/<scenario>_previous`. The intermediate
   folders `csv`, `shp` and `tiffs` only hold the last run.


## Habitat Functional Types (HFTs) (_segm_optim_ folder)

```
python3 run_hft.py --status # shows which steps are needed and why
python3 run_hft.py          # asks the scenario name, then runs them in order
```

`run_hft.py` runs only the steps that are out of date with `config.py`,
`palist.csv` and the input data, so after changing an option you just run it
again. Before starting it shows the scenario and lets you change it (or use
`--scenario NAME` to set it without being asked). The steps can also be run
one by one; each one stops with a message
saying what to run first if a step before it is out of date:

```
ulimit -n 8192
export PYTHONNOUSERSITE=1 # ignore Python packages installed in ~/.local

python3 segmentation_pca_par.py # it uses parallel processing

python3 # opens a python environment
from get_mean_median_var import * 
run_batch_all()
exit()

python3 moranvar.py    # calls Rscript moranvar_plots.R at the end
```

## Similarity of the HFTs in the ecoregion, landscape metrics and THDI

After `run_hft.py`, with the variables of the ecoregion in `inVars/<INVARS_FOLDER>/ecoregion` (same file names as
those of the HFTs; `get_vars_gee.py` downloads them):

```
python3 similarity.py               # the suggested cut, with the pixel of the ecoregion variables
python3 similarity.py --res 500     # the same with 500 m pixels (a multiple of that pixel)
```

It writes the similarity map of every HFT, the similar areas, `hri_results.csv` with the landscape metrics, and runs
`thdi.R` (`thdi_res.csv`, the indices of the study area) and `similarity_plots.R`, in
`results/<STUDY_AREA>/<SCENARIO>/<cut>/similarity_<pixel size>m`. See
[Similarity and landscape metrics](Similarity-and-landscape-metrics). The old scripts of the global run of
eHabitat+ (`pas/subpas_loop_segm_optim.py`, `ehab_optim.py`, `ehab_optim_median.py`), with global 1 km rasters in
Mollweide, are kept in the repository but are no longer needed.
