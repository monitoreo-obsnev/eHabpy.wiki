The similarity step compares every **HFT** of a study area with the rest of its **ecoregion**: for every pixel of
the ecoregion it computes how similar its environmental conditions are to those of the HFT (a **similarity map**),
finds the areas that are as similar to the HFT as the HFT pixels themselves (the **similar areas**), measures their
patches (**landscape metrics** such as the HSR) and, from all the HFTs of the study area, computes the **indices of
habitat diversity** of the study area (**THDI**, `thdi.R`). It is the second module of eHabitat+, after the
[HFT model](HFT-tutorial), and it replaces the old scripts of the global run (`pas/subpas_loop_segm_optim.py`,
`ehab_optim.py`, `ehab_optim_median.py`), which worked only with global 1 km rasters in Mollweide.

```
python3 run_hft.py       # the HFTs of a scenario (HFT tutorial)
python3 similarity.py    # their similarity in the ecoregion, landscape metrics and THDI
```

In the [desktop app](Desktop-app#5-similarity--landscape) it is the tab **Similarity & landscape**. How each value
is computed is in the annex: [A12](How-the-HFT-model-works#a12-similarity-of-the-hfts-in-the-ecoregion) (similarity) and
[A13](How-the-HFT-model-works#a13-landscape-metrics-and-indices-of-the-study-area) (landscape metrics and THDI).

## What it needs

1. **The HFTs of a scenario**: the results of `run_hft.py` in `segm_optim/results/<STUDY_AREA>/<SCENARIO>`. The
   similarity uses the HFT polygons of one cut of the tree (`park_segm_<id>_<k>_<cut>[_optim]_class.shp`), by
   default the suggested one.
2. **The same variables at the ecoregion scale**, in the subfolder `ecoregion` of the folder of the variables
   of the HFTs (`inVars/<INVARS_FOLDER>/ecoregion`), with the same file names (the number in front of the name
   does not matter: `1_NDVI_S2_p95.tif` and `NDVI_S2_p95.tif` are the same variable). They can have a coarser pixel
   and another extent, but all the files of the ecoregion must be on the same grid, with a projected CRS.
   `get_vars_gee.py` downloads both scales with the same recipe
   ([Variables from Google Earth Engine](HFT-tutorial#variables-from-google-earth-engine-get_vars_geepy)): the
   ecoregion variables cover the RESOLVE ecoregions that the study area touches, with 100 m pixels by default.
3. **The polygons of the ecoregions** (optional): `ecoregions.gpkg`, which `get_vars_gee.py` saves in the same
   folder, or a file of your own (`ECOSIM_ECOREGIONS`). They give the ecoregion of each HFT when there are several
   and the number of ecoregions of the THDI. Without them the ecoregion variables are taken as one ecoregion.

## Running it

From the `segm_optim` folder, with the environment activated:

```
python3 similarity.py                        # the options of config.py (ECOSIM_*)
python3 similarity.py --plan                 # only show the grid and the pixels of every HFT (JSON)
python3 similarity.py --cut p50 --res 500    # the cut p50, with pixels of 500 m
python3 similarity.py --scenario base        # another scenario of the study area
```

The options of the command line override those of `config.py` for that run (`python3 similarity.py --help`):
`--study-area`, `--scenario`, `--area`, `--cut`, `--res`, `--stat`, `--neighbours`, `--min-cover`, `--ecoregions`,
`--marine`, `--no-plots` and `--id` (IDs of the study areas; by default all those with HFTs in the cut; when the
folder of the results already has other IDs, they are computed again too, so that it keeps all of them).

It reads the variables of the scenario from its `processing_metadata.txt` (so it uses the variables the HFTs were
made with, even if `INVARS_FOLDER` changed since), prints the variables of both scales it pairs, the grid, and one
line per HFT, then runs `thdi.R` and `similarity_plots.R`. A run with the same scenario, cut and pixel size replaces
the previous one, when it finishes (it is written in a temporary folder `<folder>.tmp`: a run that fails or is
stopped keeps the previous results). With Guajares (6 variables, 8 HFTs, an ecoregion of 298,000 km²) it takes about 35 seconds with
100 m pixels and 3 GB of memory, with the plots (see the table below for coarser pixels).

## Options (config.py)

| Option | Value in the repository | Meaning |
|---|---|---|
| `ECOSIM_AREA` | `''` | Area the HFTs are compared with: `''` = the folder `ecoregion` of the variables of the HFTs, or another folder of `inVars` with the same variables (e.g. `'gee_snevada/ecoregion'`), inside or outside the study area. See [Comparison areas](#comparison-areas). |
| `ECOSIM_CUT` | `''` | Cut of the tree whose HFTs are compared: `''` = the suggested cut of each ID (`_optim`), or `'p10'` to `'p90'`. With `SIMIL` 1 or 2 there is only one. |
| `ECOSIM_RESOLUTION` | `0` | Pixel size of the similarity, in metres: `0` = the pixel of the ecoregion variables, or a multiple of it (e.g. `200`, `500`, `1000`). See [Pixel size](#pixel-size-of-the-similarity). |
| `ECOSIM_CLASSES` | `'hft'` | Classes compared with the area: `'hft'` = the HFTs (field `hft` of the shapefile of the cut), or `'subclass'` = the subclasses of the pixels of the HFTs (`sub_code`; needs `HFT_SUBCLASSES = True`). See [Subclasses](#subclasses). |
| `ECOSIM_STAT` | `'mean'` | Statistic of the similarity of the HFT pixels that is the threshold of the similar areas: `'mean'` (column `AveHFTSim`) or `'median'` (`MedianHFTSim`), as `ehab_optim.py` and `ehab_optim_median.py`. |
| `ECOSIM_COVARIANCE` | `'mcd'` | Mean and covariance of the pixels of each HFT: `'mcd'` = robust, the Minimum Covariance Determinant (mixed pixels at the edges of the HFT, roads or other outliers do not widen it), or `'classic'` = with all its pixels, as `ehab_optim.py`. See [Robust covariance and fit in the study area](#robust-covariance-and-fit-in-the-study-area). |
| `ECOSIM_NEIGHBOURS` | `8` | Neighbours of the patches of similar pixels: `8` (also through a corner, as eHabitat+) or `4` (only through a side: more, smaller patches). |
| `ECOSIM_MIN_COVER` | `0.5` | Minimum fraction of a similarity pixel covered by an HFT for the pixel to belong to it. |
| `ECOSIM_ECOREGIONS` | `''` | Polygons of the ecoregions: `''` = `ecoregions.gpkg` next to the ecoregion variables, or a file of your own (field `ECO_ID`, or its first integer field; a relative path is relative to the repository folder). |
| `ECOSIM_MARINE` | `''` | Optional polygons of marine ecoregions (e.g. MEOW, field `ECO_CODE`) for `MarEco` of the THDI; `''` = none. |

The comments of these options in `config.py` are in Spanish, like the others. A `config.py` older than this step
works too: the options it lacks take the values of the table.

## Pixel size of the similarity

By default the similarity is computed with the pixel of the ecoregion variables (100 m with those of
`get_vars_gee.py`). `ECOSIM_RESOLUTION` (or `--res`, or the menu *Pixel size* of the app) computes it with a
coarser pixel, which must be a whole multiple of it: each coarse pixel is the mean of the pixels of the ecoregion
variables it contains, if they have data in at least half of its area. The variables do not have to be downloaded
again. The coarse grid has its edges at multiples of its pixel size, like the grids of `get_vars_gee.py`, so every
100 m pixel falls inside one coarse pixel.

The HFTs are always mapped at the fine pixel of the study area (10 m with Guajares); the coarse pixel only changes
the comparison with the ecoregion. **The mean and covariance of each HFT are computed with pixels of the same size
as those of the ecoregion it is compared with**: the similarity pixels covered by the HFT (at least
`ECOSIM_MIN_COVER` of their area, from its polygons) with their values at the ecoregion scale. The fine pixels of
the HFT map are not used for this because they are not comparable with the ecoregion pixels: averaging makes the
pixels less variable (the standard deviation of NDVI, LSWI and slope in Guajares is 15-18 % lower at 100 m than at
10 m), so a covariance from 10 m pixels would make the whole ecoregion look more similar than it is; and some
variables are computed differently at each pixel size (the percentile 95 of NDVI at 100 m is 0.04 lower than the
mean of the 10 m percentiles). See [A12](How-the-HFT-model-works#a12-similarity-of-the-hfts-in-the-ecoregion).

A coarser pixel is faster and needs less memory, but every HFT is left with fewer pixels, and an HFT needs at least
`max(5, number of variables + 1)` pixels to have a covariance (7 with 6 variables); with fewer than 3 per variable
(18 with 6) it is computed but marked `few_pixels`, because its covariance is unstable. With Guajares (8 HFTs of the
cut p25, 76 to 3300 ha):

| Pixel | Grid of the ecoregion | Time and memory (with the plots) | Pixels of the HFTs | HFTs not compared |
|---|---|---|---|---|
| 100 m | 8786 × 7020 | 35 s, 3.1 GB | 76 to 3294 | none |
| 200 m | 4394 × 3510 | 23 s, 1.4 GB | 16 to 821 | none (HFT 6 with `few_pixels`) |
| 500 m | 1758 × 1405 | 16 s, 1.1 GB | 3 to 120 | HFT 6 (76 ha) |
| 1000 m | 880 × 703 | 13 s, 1.0 GB | 0 to 31 | HFTs 3 and 6 (2, 7 and 8 with `few_pixels`) |

Most of the time with coarse pixels is the reading of the 100 m variables and the start of R.

`python3 similarity.py --plan --res 500` (or the table *HFT pixels at this pixel size* of the app) shows the pixels
of every HFT before running. Use the pixel of the ecoregion variables unless the ecoregion is very large for the
memory of the computer, and compare results only between runs with the same pixel size: the number of pixels, the
patches and the HSR depend on it.

## Comparison areas

The HFTs can be compared with an area other than the ecoregions of the study area: a region where you want to look
for similar habitats, inside or outside the study area (another mountain range, a protected area, a region of
restoration...). Download the same variables for it with `get_vars_gee.py --area <vector file>` (or the tab
*Download from MonitorEO* of the app, *A comparison area*), with the same recipe as the variables of the HFTs (same
variables, period, quality filters, pixel and CRS), to a new folder of `inVars`, e.g.:

```
python3 get_vars_gee.py --folder gee_snevada --only ecoregion --area ~/gis/sierra_nevada.gpkg
python3 similarity.py --area gee_snevada/ecoregion
```

`get_vars_gee.py` saves the area in the folder `ecoregion` of the download, with its polygons in `ecoregions.gpkg`
(marked as a comparison area). When the area does not contain the study area (with its buffer), it also downloads the
**study area at the pixel of the area** to `ecoregion/study_area`: the same variables, on the same grid lines as the
area. `similarity.py` then takes the mean and covariance of every HFT from those pixels, and maps the similarity over
the area. This keeps the comparison between pixels of the same size and product (see
[Pixel size](#pixel-size-of-the-similarity)); without that folder, an area that does not contain the study area
leaves the HFTs without pixels, and the plan says so. The pixel size of the area is detected from its files, as for
the ecoregions, and `ECOSIM_RESOLUTION` can make it coarser.

The results of an area other than the default one go to `similarity_<pixel size>m_<area>` (e.g.
`similarity_100m_gee_snevada`), so they do not replace those of the ecoregion. The `ecoregion` column of
`hri_results.csv` is NA, the similarity is mapped over the whole area (its polygons are not split into ecoregions),
and `HSR`, `THR` and `THDI` refer to that area: how much similar land the HFTs have there. `TerrEco` is still the
number of RESOLVE ecoregions that the HFTs touch (from the ecoregion folder of the variables of the HFTs, or
`ECOSIM_ECOREGIONS`).

## Robust covariance and fit in the study area

**Robust covariance.** The similarity of a pixel is the χ² probability of its Mahalanobis distance to the mean and
covariance of the pixels of the HFT. The classic covariance takes all of them, so a few pixels that do not belong to
the HFT (mixed pixels at its edges, a road, a field, a cloud left in the composite) widen it and make the whole
ecoregion look more similar than it is. With `ECOSIM_COVARIANCE = 'mcd'` (the default) the mean and covariance are
those of the **Minimum Covariance Determinant** (MCD; Rousseeuw, 1984; FastMCD of Rousseeuw & Van Driessen, 1999,
as `MinCovDet` of scikit-learn or `covMcd` of R): the half of the pixels with the most compact covariance, made
consistent at the normal distribution and reweighted with all the pixels within its 97.5 % χ² quantile. It resists up
to half the pixels being outliers. The starts of FastMCD are random, with a fixed seed, so a run always gives the same
result. An HFT with fewer than 3 pixels per variable, or whose MCD covariance is singular (more than half its pixels
on a plane, e.g. a variable with few distinct values), uses the classic covariance; `similarity_metadata.txt` says
which covariance each HFT used and the % of its pixels kept by the MCD, and `hri_results.csv` has it in `Covariance`.

**Fit in the study area.** As a check of the robustness of the maps, every HFT is also compared with the pixels of
all the HFTs of its own study area (those of its statistics, with their threshold `T`):

- `StudySim_pct`: % of the pixels of the HFTs of the study area similar to the HFT (similarity ≥ `T`).
- `SelfFit_pct`: % of those similar pixels that are the HFT itself. A low value means that the map of the HFT also
  takes other HFTs of the study area as similar: the HFT is not well separated by the variables, and its similar
  areas in the ecoregion are less specific.

The % of the HFT similar to itself (`NrSimPixHFT / NrPixHFT`) is not a measure of the fit: it is set by the
threshold, since `T` is the mean (or median) similarity of the pixels of the HFT above 0, so about half of those are
at or above it (fewer of the whole HFT when the MCD leaves pixels far from it with similarity 0). `fit_matrix.csv` has
the whole matrix (the % of the pixels of each HFT `hft` similar to each HFT `hft_ref`) and `sim_fit_<id>.png` draws it
as a heat map, with that diagonal in grey, the HFTs without pixels on the grid in white (NA) and `SelfFit_pct` at the
right; the results table of the app shows `StudySim_pct` (Study similar) and `SelfFit_pct` (Self-fit). With Guajares
(cut p25, 500 m pixels), the MCD raised the self-fit of the HFTs from 53-80 % (classic) to 71-100 %, with fewer
similar pixels in the ecoregion (narrower covariances).

## Results

Every run writes a folder `similarity_<pixel size>m` (`similarity_<pixel size>m_<area>` for a
[comparison area](#comparison-areas), and `_subclasses` at the end for the [subclasses](#subclasses)) inside the
folder of the cut,
`results/<STUDY_AREA>/<SCENARIO>/<cut>/similarity_100m` (or in the scenario folder with `SIMIL` 1 or 2), so runs
with other pixel sizes or cuts are kept. When `run_hft.py` repeats the HFTs of the scenario, the whole scenario
folder, with these runs, moves to `<SCENARIO>_previous`.

| File | Content |
|---|---|
| `sim_<id>_hft<h>.tif` | Similarity of every pixel of the ecoregion with the HFT `h` of the ID `id`: χ² probability, 0 to 1 (0 where it is 0.001 or less); NoData (-9999) outside the ecoregion data. Float32, with the CRS and grid of the similarity. |
| `similar_<id>_hft<h>.tif` | The similar areas: 0 = not similar, 1 = similar, in a patch smaller than the HFT, 2 = similar, in a patch at least as large as the HFT (those of the HSR), 3 = the HFT, 255 = NoData. |
| `hri_results.csv` | One row per HFT: its threshold, the similar area, the landscape metrics (those of eHabitat+ and those of FRAGSTATS of the similar areas, [Landscape metrics](Landscape-metrics)) and the values of the variables in the HFT ([Interpreting the outputs](Interpreting-the-outputs#similarity-in-the-ecoregion-hri_resultscsv)). |
| `thdi_res.csv` | Indices of each study area: `TerrEco`, `MarEco`, `TotEco`, `NrHFT`, `SIH`, `THD`, `THR`, `THDI` (`thdi.R`). |
| `sim_maps_<id>.png` | Similarity map of every HFT in the ecoregion. |
| `sim_metrics_<id>.png` | Landscape metrics of every HFT and the indices of the study area. |
| `fit_matrix.csv` | Fit in the study area: % of the pixels of each HFT of the study area (`hft`) similar to each HFT (`hft_ref`). See [Robust covariance and fit in the study area](#robust-covariance-and-fit-in-the-study-area). |
| `sim_fit_<id>.png` | That matrix as a heat map, with the self-fit of every HFT. |
| `similarity_metadata.txt` | Options, inputs, grid and the result of every HFT of the run. |
| `similarity_run.json` | The same for the app (written last: without it the run did not finish). |

The `.tif` files open in QGIS; they have internal overviews, so the 61.7 million pixels of the Guajares ecoregion
at 100 m draw at once.

## Subclasses

With `HFT_SUBCLASSES = True` the shapefile of every cut has its segments split into the
[subclasses of their pixels](Interpreting-the-outputs#hft-polygons-park_segm_id_k_cut_classshp), and
`ECOSIM_CLASSES = 'subclass'` (`--classes subclass`, or **Classes compared** in the app) compares every subclass with
the area instead of every HFT, in the same way: its pixels on the grid of the similarity (`ECOSIM_MIN_COVER`), its
mean and covariance, its similarity map, its similar areas and their metrics. The results go to
`similarity_<pixel size>m_subclasses` (`similarity_<pixel size>m_<area>_subclasses` for a comparison area), next to
those of the HFTs. Their files and rows are those of an HFT whose number is the code of the subclass, `100 × HFT +
subclass`: `sim_<id>_hft1004.tif` is the subclass `hft_10_sub_4`, whose label is in the column `subclass` of
`hri_results.csv` and `fit_matrix.csv` (`subclass_ref` too); the plots show the labels, in the colours of the map of
the subclasses. `NrHFT` and `SIH` of `thdi_res.csv` count the subclasses.

A subclass is usually smaller and more scattered than its HFT: one whose pixels do not cover at least
`ECOSIM_MIN_COVER` of enough pixels of the similarity is not compared (`too_few_pixels`), so the subclasses of small
habitats need the pixel of the variables of the area (`ECOSIM_RESOLUTION = 0`) and, if they are scattered, a lower
`ECOSIM_MIN_COVER`.

## Troubleshooting

| Message | Cause and solution |
|---|---|
| `no results of the HFT model in ...` | The scenario has no results: run `python3 run_hft.py` first, or choose the scenario with `--scenario`. |
| `these variables of the HFTs have no file in the ecoregion folder` | A variable of the HFTs has no file with its name in `inVars/<folder>/ecoregion`. Download the ecoregion grid with `get_vars_gee.py --only ecoregion` or copy the files there. |
| `the ecoregion variables are not all on the same grid` | All the files of the ecoregion must have the same CRS, pixel and extent. |
| `the pixel size of the similarity must be a multiple of ...` | `ECOSIM_RESOLUTION` must be 0 or a whole multiple of the pixel of the ecoregion variables. |
| `HFT h: n pixels of ... m (at least ... are needed): not computed` | The HFT is too small for that pixel size: use a smaller pixel (or a lower `ECOSIM_MIN_COVER`). Its row of `hri_results.csv` has `Status` `too_few_pixels`. |
| `the HFTs of the ID ... are outside the grid of ...` / `the HFTs have no pixels with data in ...` | The comparison area does not contain the study area and has no folder `study_area` with the study area at its pixel: download the area again with `get_vars_gee.py --area` (it adds that folder), or choose an area that contains the study area. |
| `the HFTs of the ID ... are not all inside the grid of ...` | The comparison area cuts the HFTs (it covers only part of the study area with its buffer) and has no usable folder `study_area`: the HFTs would be measured only with their pixels inside the area. Download the area again with `get_vars_gee.py --area` (it adds `study_area`). |
| `... has the results of another area (...), whose folder has the same name` | Two area folders give the same name to their results (e.g. `inVars/a_b/ecoregion` and `/elsewhere/a_b/ecoregion`): rename the folder of one of them. |
| `HFT h: ... (left out, constant in the HFT: <variable>)` / `WARNING: constant in the whole area ...` | That variable has the same value in all the pixels of the HFT (or of the area): its covariance would be singular, so the distance of that HFT is computed without it (one degree of freedom less, `NrVars`). Check the variable if this is not expected (e.g. a coarse variable resampled by nearest neighbour). |
| `HFT h: ..., classic covariance (...)` | With `ECOSIM_COVARIANCE = 'mcd'`, that HFT used the classic covariance: it has fewer than 3 pixels per variable, or more than half its pixels share the same values (a variable with few distinct values, e.g. resampled by nearest neighbour), so the MCD covariance is singular. Its row of `hri_results.csv` has `Covariance` `classic`. |
| `no file of the ecoregions` | There is no `ecoregions.gpkg` next to the ecoregion variables nor `ECOSIM_ECOREGIONS`: the variables are taken as one ecoregion (`TerrEco` = 1). |
| `thdi.R failed` | See the messages of R above it; the similarity maps and `hri_results.csv` are already written. |
