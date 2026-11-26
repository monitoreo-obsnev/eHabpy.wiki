This annex documents what each script computes, step by step, with the
parameters that are fixed in the code.

## A1. Workflow diagram

```mermaid
flowchart TD
    IN1[/"inVars/*.tif<br>environmental variables"/]
    IN2[/"pa/STUDY_AREA.gpkg<br>study area polygons"/]
    SETUP["<b>setup.py</b><br>checks CRS, pixel size and NoData<br>creates the GRASS project<br>imports variables and study area"]
    GDB[("GRASS project<br>GRASSDB/STUDY_AREA/PERMANENT")]
    CFG[/"config.py (options, SCENARIO), palist.csv"/]
    STATE[("run_state.json (hft_state.py)<br>imported files and inputs of every step")]
    subgraph RUN ["<b>run_hft.py</b>"]
        SEG["<b>segmentation_pca_par.py</b><br>for every area ID, in parallel:<br>PCA (if SEGM_PCA), region growing at every threshold<br>of SEGM_THRESHOLDS (9 by default), merging of small segments"]
        SEGOUT[/"shp/park_segm_ID_K.shp<br>tiffs/segm_ID_K.tif<br>csv/park_ID_K.csv"/]
        STAT["<b>get_mean_median_var.py</b> + ehab_segm_core.py<br>mean or median, variance and size<br>of every variable in every segment,<br>all the segments at once"]
        HRI[/"csv/park_ID_hri_resultsK.csv"/]
        MOR["<b>moranvar.py</b><br>Moran's I of the segment means and<br>area-weighted variance, per variable and threshold;<br>choice of the threshold (THRESHOLD_METHOD)"]
        MOROUT[/"csv/ID_threshold.csv, csv/ID_moran_mean.csv, csv/ID_var_mean.csv<br>shp/park_segm_ID_K_diss.shp"/]
        RPLOT["<b>moranvar_plots.R</b><br>Ward classification of the segments<br>of the chosen threshold into HFTs,<br>maps, plots and R² of the HFTs"]
        SEG --> SEGOUT --> STAT --> HRI --> MOR --> MOROUT --> RPLOT
    end
    RES[/"results/STUDY_AREA/SCENARIO/<br>p10, p25, p50, p75, p90 with SIMIL = 3"/]

    IN1 --> SETUP
    IN2 --> SETUP
    SETUP --> GDB
    SETUP --> CFG
    SETUP -. "size and date of the imported files" .-> STATE
    GDB --> SEG
    CFG --> RUN
    STATE <-. "each step checks the steps before it and records its inputs" .-> RUN
    IN1 -- pixel values --> STAT
    IN1 -. pixel values for boxplots, heatmap and PCA .-> RPLOT
    RPLOT --> RES

    ECO[/"inVars/SET/ecoregion/*.tif, ecoregions.gpkg<br>the same variables in the ecoregions<br>or in a comparison area (ECOSIM_AREA),<br>and ecoregion/study_area if it is outside"/]
    subgraph SIMSTEP ["<b>similarity.py</b> (after run_hft.py)"]
        SIM["HFTs of a cut on the grid of the ecoregion<br>(ECOSIM_RESOLUTION: its pixel or a multiple);<br>Mahalanobis distance of every pixel to every HFT<br>→ χ² similarity; similar areas and their patches"]
        THDI["<b>thdi.R</b><br>indices of each study area:<br>TerrEco, SIH, THD, THR, THDI"]
        SPLOT["<b>similarity_plots.R</b><br>maps and metrics of the HFTs"]
        SIM --> THDI
        SIM --> SPLOT
    end
    SIMOUT[/"results/STUDY_AREA/SCENARIO/cut/similarity_RESm/<br>sim_ID_hftH.tif, similar_ID_hftH.tif,<br>hri_results.csv, thdi_res.csv, plots"/]
    RES -- "HFT polygons of a cut" --> SIM
    ECO --> SIM
    THDI --> SIMOUT
    SPLOT --> SIMOUT
    SIM --> SIMOUT
```

`run_hft.py` first shows the scenario (and lets you change it), then runs
`segmentation_pca_par.py`, `get_mean_median_var.py` and `moranvar.py` (or only
`moranvar_plots.R`) in this order, starting from the first one that is out of
date according to `run_state.json` (A11), and runs `setup.py` first when an
input file or `INVARS_FOLDER` changed. The scripts can also be run one by one: each one checks in
`run_state.json` that the steps before it are up to date.

`similarity.py` (A12 and A13) is run after `run_hft.py`, on the results of a scenario: it is not a step of
`run_hft.py` and does not use `run_state.json`, because a scenario can have several similarity runs (other cuts or
pixel sizes); each run records its own inputs in its folder (`similarity_metadata.txt` and
`similarity_run.json`).

## A2. Setup (setup.py)

1. Lists `../inVars/*.tif` (and `.tiff`; those of `../inVars/<INVARS_FOLDER>`
   with that option, named `<INVARS_FOLDER>_<file name>` in GRASS) and, for each one, reads its CRS,
   pixel size and NoData value with GDAL (first band). It stops if two files
   give the same map name, if a file has no CRS or a geographic one, if the
   CRS differ (compared with `IsSame`, ignoring the axis order) or if the
   pixels are not square or not of the same size.
2. Finds the study area file in `pa/` (or `--study-area`) and its layer.
3. Creates the GRASS project with `grass -c <first variable> -e
   GRASSDB/<study area>`, so it takes the CRS of the variables. If the project
   exists, checks that its CRS is that of the variables.
4. Imports the variables with `r.import` and the study area with `v.import`
   (which reprojects it to the CRS of the project) into `PERMANENT`: those not
   in the project yet, those whose file changed (size or modification time)
   since `setup.py` imported it, or all of them with `--overwrite`.
5. Reads the integer IDs of `COL_ID` and writes them to `palist.csv`.
6. Writes the options to `config.py` with regular expressions that replace
   only the value of each option (the comments are kept).
7. Records its options and the size and modification time of every file in
   `run_state.json` (see [A11](#a11-run-record-hft_statepy-and-run_hftpy)).

## A3. Segmentation (segmentation_pca_par.py)

`segmentation_pca_par.py` first checks the GRASS project and the record of the
previous run ([A11](#a11-run-record-hft_statepy-and-run_hftpy)): it resumes an
interrupted run with the same inputs, does nothing if the last run finished
with the same inputs, and otherwise (or with `FORCE_RESTART`) empties `csv`,
`shp` and `tiffs` and starts from scratch. Then it sends the IDs
of `palist.csv` to a pool of `EHAB_NPROC` workers. Each worker processes one
ID at a time in its own GRASS mapset (`m1`, `m2`, ...):

```mermaid
flowchart TD
    A["area ID from palist.csv<br>worker mapset mN"] --> B["v.extract the polygons with COL_ID = ID"]
    B --> C["g.region: bounding box of the polygons<br>grown by PA_BUFFER, on the grid of the first variable"]
    C --> D["valid pixels: first variable not NoData<br>minarea = floor(sqrt(number of valid pixels))"]
    D --> E["random seed map, r.mapcalc seed = 10"]
    E --> SP{"SEGM_PCA"}
    SP -- "True" --> F["i.pca -n: standardised PCA of ENV_VARS0<br>group of PC1-PC3, or of the axes of SEGM_PCA_AXES or SEGM_PCA_VARIANCE"]
    SP -- "False" --> F2["copies of the ENV_VARS0 variables<br>on the working region, grouped"]
    F --> G{"next threshold of SEGM_THRESHOLDS<br>(by default 0.1, 0.2 ... 0.9), k = 1, 2 ..."}
    F2 --> G
    G -- "the first: seeds = random map, minsize = minarea" --> H["i.segment region growing<br>Euclidean distance on the layers of the group"]
    G -- "the next ones: seeds = segments of the previous threshold" --> H
    H --> I["copy of the segments,<br>masked to the polygons if CLIP_TO_PA"]
    I --> J["merge segments smaller than minarea:<br>most frequent (or most similar) within SMALL_SEGM_RADIUS, then the nearest"]
    J --> K["r.to.vect, segm_id = ID + k + segment number<br>shp/park_segm_ID_K.shp"]
    K --> L["one raster of all the segments<br>tiffs/segm_ID_K.tif, csv/park_ID_K.csv"]
    L --> G
    G -- "after the last one" --> M["ID added to csv/segm_done.csv<br>mapset removed"]
```

1. **Working region.** `v.extract` takes the polygons whose `COL_ID` is the
   ID, and `g.region vector=... grow=... align=<first variable>` sets the
   region to their bounding box grown by `PA_BUFFER` (`grow` counts pixels, so
   `PA_BUFFER` is divided by `RESOLUTION` and rounded up), with its edges moved
   outwards to the pixel edges of the first variable and its pixel size. All
   the maps of this ID are computed on this grid, which is that of the
   variables, so no pixel is resampled or shifted.
2. **Valid pixels and minimum size.** `const = if(isnull(first variable),
   null(), 1)` marks the pixels with data in the first variable of `ENV_VARS0`.
   With `N` the number of valid pixels, the minimum size of a segment is

   ```math
   \text{minarea} = \left\lfloor \sqrt{N} \right\rfloor \ \text{pixels}
   ```

   (1180 pixels, 11.8 ha, for the 1.39 million valid pixels of the Guajares
   example).
3. **Seeds.** A random map (`rand()` with `seed=10`, saved as
   `tiffs/rndseed_<id>.tif`) is the starting seeds of the first segmentation.
   Being fixed, it keeps the results consistent between runs and GRASS
   versions.
4. **PCA.** `i.pca -n` computes the principal components of the variables of
   `ENV_VARS0`, each one centred and scaled to unit variance, so that no
   variable dominates because of its units. The first three components
   (`pax_<id>.1`, `.2`, `.3`), which usually hold most of the variance of
   correlated environmental variables, are grouped for the segmentation; with
   `SEGM_PCA_AXES` (a number of axes), the first N in every area (all of them
   if an area has fewer); with `SEGM_PCA_VARIANCE` (a % from 50 to 100, used
   when `SEGM_PCA_AXES` is 0), the fewest first components that
   together explain at least that % of the variance (all of them with 100),
   so that what the first three leave out, e.g. a variable added that loads
   on the fourth component, is also segmented. Every area has its own PCA, so
   the number of components can differ between areas. The log of the
   segmentation says which components it used and how much of the variance
   they explain (also with the three by default), and `csv/pca_axes_<id>.csv`
   lists every component (eigenvalue, % and cumulative % of the variance,
   used or not); `moranvar_plots.R` copies it to the results and writes the
   same sentence in `processing_metadata.txt`. Before segmenting,
   `python3 pca_preview.py [--variance 90 | --axes 4]` (or **See the PCA in the
   study area** in HFT mapping) computes the same PCA from the GeoTIFFs, without
   GRASS (the pixels with data in every variable of the rectangle of each area
   grown by `PA_BUFFER`, as `i.pca`), and says how much of the variance the
   first three axes explain, how many axes a % needs, the loadings of each
   variable on each axis (its correlation with the component: the eigenvector
   times the square root of the eigenvalue, the sign of each component that of
   its largest loading) and how much of the variance of each variable the axes
   used take (the sum of its squared loadings on them): a variable that they
   take less than half of is hardly seen by the segmentation.
   With `SEGM_PCA = False` there is no PCA: each variable of `ENV_VARS0` is
   copied to the working region (`pax_<id>_1`, `_2`, ...) and all of them are
   grouped. The copies are needed because `i.segment` scales every layer of
   the group to the range of the whole map, which for the copies is the
   range in the working region, as for the components; with the maps of
   `PERMANENT` it would be the range of the whole raster.
   With `CLIP_PERCENTILE > 0` every layer of the group is first clipped to
   its percentiles `CLIP_PERCENTILE` and `100 - CLIP_PERCENTILE` in the
   working region (`r.quantile`, then `r.mapcalc` into `pax_<id>_clip1`,
   `_clip2`, ...), so that its range is not set by a few extreme pixels.
5. **Region growing at every threshold.** `i.segment` (`method=region_growing`,
   `similarity=euclidean`, `iterations=20`, `memory=10000`) merges
   neighbouring segments that are each other's most similar neighbour while
   the Euclidean distance between their values (the components of the PCA,
   or the variables with `SEGM_PCA = False`), each layer scaled to 0-1 with its minimum and
   maximum, is below the threshold (0: only identical pixels merge, 1:
   everything merges). It runs for the thresholds of `SEGM_THRESHOLDS`, from
   the lowest to the highest: by default the nine thresholds 0.1, 0.2, ...,
   0.9. Each threshold is known by its position `k` in that list (1, 2, ...;
   `k = 6` is 0.6 with the default list), which names its files
   (`shp/park_segm_<id>_<k>.shp`, `csv/park_<id>_hri_results<k>.csv`...), and
   the value of every `k` is written to `csv/segm_thresholds.csv`, from which
   the later steps take the labels of their plots and tables:
   - (`minarea` is `MIN_SEGM_SIZE` pixels, or, with 0, the square root of the
     pixels with data)
   - the first threshold of the list starts from the seed map, and segments
     smaller than `minarea` are merged into their most similar neighbour
     (`minsize=minarea`);
   - every next threshold starts from the segments of the previous one
     (`seeds`), so segments only grow: the segmentations are nested, from fine
     (the lowest threshold) to coarse (the highest). For the same reason the
     list itself changes the segments: the segments at 0.1 are not the same
     when the list starts at 0.02 as when it starts at 0.1.

   A lower list, e.g. `SEGM_THRESHOLDS = [0.02, 0.04, 0.06, 0.08, 0.1]`, gives
   smaller segments, for very small habitats. But no segment can be smaller
   than `minarea`, whatever the thresholds (the first threshold uses it as
   `minsize`, and step 7 merges every smaller segment), so an area has at most
   about `N / minarea` segments (`sqrt(N)` by default), and a habitat smaller
   than `minarea` (11.8 ha in the Guajares example) is never a segment of its
   own: lower `MIN_SEGM_SIZE` too. Each threshold adds to the time of the
   segmentation and of the later steps. The classification into HFTs
   ([A6](#a6-classification-of-the-segments-into-hfts)) of a threshold with up
   to 7,500 segments keeps dense matrices of the distances between every pair
   of segments, and the R² curves classify every threshold tested: about
   70 bytes × (number of segments)², 3.9 GB with 7,500 (estimated from a
   measurement with 6,000 segments, on the safe side). A threshold with more
   segments is classified with little memory
   ([Many segments](#many-segments-ward_lowmempy)): the same results with
   memory that grows with the number of segments (about 0.5 GB with 55,000),
   in a time that grows with its square (about a minute per threshold with
   55,000 segments, four with 166,000). The segmentation says so when an area
   has more than 7,500 segments.
6. **Clip (optional).** With `CLIP_TO_PA = True` a mask of the polygons of the
   ID is set while copying the segments, so only the pixels inside them are
   kept.
7. **Merging of small segments.** `i.segment` (its `minsize`, at the first
   threshold) already merges every segment smaller than `minarea` into its
   most similar neighbour, so what is left smaller are fragments isolated by
   NoData pixels or cut by the outline of the study area (`CLIP_TO_PA`): in
   Sierra Nevada (5.5 million pixels) with `MIN_SEGM_SIZE = 25`, 2 segments. On the copy of the segments of
   each threshold (the next threshold still starts from the unmerged
   segments), `merge_small_segments()` works in memory with NumPy and SciPy:
   1. for every segment with fewer than `minarea` pixels, it looks at the
      pixels within `SMALL_SEGM_RADIUS` pixels (Euclidean distance between
      pixel centres) around it, keeps those of larger segments (or of the same
      size and a larger number, so two segments never swap) and joins one of
      them, by `SMALL_SEGM_MERGE`: with `'frequent'` (the default, the rule of
      eHabpy up to now) the most frequent of them, whether it is similar or
      not; with `'similar'` the most similar, the one whose means in the layers
      of the segmentation (the components of the PCA, or the variables with `SEGM_PCA = False`,
      each scaled to 0-1 with its minimum and maximum, as `i.segment` does) are
      at the smallest Euclidean distance from those of the small segment;
   2. it applies all the joins (following chains: if `a` joins `b` and `b`
      joins `c`, `a` ends in `c`) and repeats until nothing changes, so groups
      of nearby fragments end up in one segment;
   3. the small segments still left (no larger segment within the radius)
      join the segment with `minarea` pixels or more that is nearest to any of
      their pixels, at any distance.

   No segment smaller than `minarea` is left, and a segment can be made of
   several close patches.
8. **Vectors and IDs.** `r.to.vect -v` turns the segments into polygons, and
   each segment gets as `segm_id` the text `<area ID><k><segment number>`,
   with `k` and the number padded with zeros to a fixed width: with the nine
   thresholds of 0.1-0.9, 1 digit for `k` and 5 for the number (`1600001` is
   area 1, `k = 6`, segment 1; at most 99,999 segments per threshold); with
   any other `SEGM_THRESHOLDS`, 2 digits for `k` and 7 for the number
   (`1030000001` is area 1, `k = 3`, segment 1; at most 9,999,999 segments).
   It is unique between areas and thresholds and the same on every run. It is
   a whole number, kept as text in the shapefiles, that cannot be larger than
   9,223,372,036,854,775,807 (the largest 64-bit integer, which GRASS and
   NumPy keep exactly): area IDs of up to 12 digits always fit with the default
   thresholds and of up to 9 digits with others, and longer ones (e.g. the
   10-digit IDs of HydroBASINS) while `segm_id` stays below that limit. The
   largest `segm_id` of every area of `palist.csv` (its ID, the last `k` and
   the largest segment number) is checked before the segmentation starts. IDs
   of more than 15 digits must be read as text by other programs (see
   [Interpreting the outputs](Interpreting-the-outputs)). The segmentation is
   exported as `shp/park_segm_<id>_<k>.shp`.
9. **Segment raster.** The segments of the threshold are saved in a
   single raster, `tiffs/segm_<id>_<k>.tif` (Int32, on the working region and
   so on the grid of the variables): every pixel has the number of its segment
   (the `cat` of the polygons) and 0 is outside the segments. With
   `CLIP_TO_PA = True` the pixels without data in the first variable are 0
   too. The `segm_id` of every segment is written to `csv/park_<id>_<k>.csv`,
   `cat` and `segm_id` to `csv/segm_<id>_<k>_ids.csv`, and `k` once per
   segment to `csv/ecoregs<k>.csv` (the files read by the next step). Up to
   eHabpy 1.5 a mask of every segment was rasterised and saved on its own
   (`tiffs/pa_<segm_id>.tif`), about 30 segments a minute: half a day for
   20,000 segments, a few seconds now.

## A4. Statistics of the segments

`get_mean_median_var.py` chooses the statistic (`STAT_AGG`) and calls
`ehab_segm_core.py`, which, for every ID of `csv/segm_done.csv` and every
threshold `k`, reads the segments of `csv/park_<id>_<k>.csv` and the segment
raster `tiffs/segm_<id>_<k>.tif`, and computes the statistics of all the
segments at once with NumPy, one variable after the other. For each segment
`s`, with `n_s` pixels:

1. for every variable of `ENV_VARS`, it takes the values of `../inVars/<file>`
   at the pixels of the segment (the window of the variable under the segment
   raster: the offset, a whole number of pixels because the raster is on the
   grid of the variables, is computed from the origins of both rasters and
   `RESOLUTION`);
2. turns the NoData values into gaps and fills them by linear interpolation
   between the pixels of the segment before and after them (in row order). A
   variable without any data in the segment is written as `None`;
3. computes, in double precision and without rounding, the statistic (mean or
   median) `m_s`, the population variance `σ²_s` (from the squared deviations
   from the mean of the segment) and `σ²_s · n_s`.

The results are those of the computation segment by segment of eHabpy up to
1.5 (the last digits of a mean or a variance may differ, about 10⁻¹³ of its
value, because the sums are made in another order; the medians are the
same).

The results are written to `csv/park_<id>_hri_results<k>.csv` (replacing the
files of a previous run of the ID):

| Column | Content |
|---|---|
| `ecoregion` | Threshold index `k`. |
| `segm_id` | Segment ID. |
| `<variable>pamean` | Mean or median of the variable in the segment (`m_s`). |
| `<variable>pavar` | Variance of the variable in the segment (`σ²_s`). |
| `sumpamask` | Number of pixels of the segment (`n_s`). |
| `<variable>pavar2` | `σ²_s · n_s`, to weight the variances by area. |

## A5. Optimal segmentation threshold

The threshold is chosen with the idea of Espindola et al. (2006): a good
segmentation has segments that are internally homogeneous (low variance
inside them) and different from their neighbours (low spatial autocorrelation
between them). Low thresholds give homogeneous segments that resemble their
neighbours; high thresholds give segments that differ from their neighbours
but are heterogeneous inside. `moranvar.py` measures both for the
segmentations of every ID, one per threshold of `SEGM_THRESHOLDS` (by default
the nine of 0.1 to 0.9), and chooses one with `THRESHOLD_METHOD`. The
thresholds are known by their index `k`, their position in that list (A3, 5),
and the value of every `k` is read from `csv/segm_thresholds.csv` for the
messages, plots and tables (without that file, from a segmentation of eHabpy
1.5 or before, the value is `k / 10`).

### Measures of every threshold

For every variable `v` and threshold `k`:

1. **Neighbours.** The polygons of `shp/park_segm_<id>_<k>.shp` are dissolved
   by `segm_id` (one multipolygon per segment, saved as `..._diss.shp`). Two
   segments are neighbours if they share an edge (`MORAN_NEIGHBOURS = 'rook'`,
   `libpysal.weights.Rook`) or, with `'queen'`, also if they only touch at a
   corner (`libpysal.weights.Queen`), with row-standardised weights `w_ij`.
   A segment without neighbours counts in `n` and in the denominator of
   Moran's I but not in its numerator; their number is the column `isolated`
   of `csv/<id>_threshold.csv`.
2. **Moran's I** of the segment means `x_s` of the variable (`esda.Moran`),
   taken in absolute value:

   ```math
   I_{v,k} = \frac{n}{\sum_i \sum_j w_{ij}} \;
             \frac{\sum_i \sum_j w_{ij}\,(x_i-\bar{x})(x_j-\bar{x})}{\sum_i (x_i-\bar{x})^2}
   ```

3. **Area-weighted variance** inside the segments (`n_s` pixels):

   ```math
   V_{v,k} = \frac{\sum_s n_s\,\sigma^2_{s,v}}{\sum_s n_s}
   ```

4. **Total variance of the pixels**, the variance inside the segments plus
   the variance between their means (exact with `STAT_AGG = 'mean'`; with
   `'median'` the medians are used instead of the means):

   ```math
   V^{tot}_{v,k} = V_{v,k} + \frac{\sum_s n_s\,(x_s - \bar{x})^2}{\sum_s n_s},
   \qquad \bar{x} = \frac{\sum_s n_s\,x_s}{\sum_s n_s}
   ```

5. **Rescaling over the thresholds** (0 if all thresholds give the same
   value), so that both measures are comparable and between 0 and 1:

   ```math
   MI_{v,k} = \frac{|I_{v,k}| - \min_k |I_{v,k}|}{\max_k |I_{v,k}| - \min_k |I_{v,k}|}
   \qquad
   VAR_{v,k} = \frac{\max_k V_{v,k} - V_{v,k}}{\max_k V_{v,k} - \min_k V_{v,k}}
   ```

   `MI` is 1 at the threshold with the most similar neighbours and `VAR` is 1
   at the threshold with the most homogeneous segments. They are saved per
   variable (one row per variable) in `csv/<id>_moran_segm.csv`,
   `csv/<id>_var_segm.csv` and, their mean, `csv/<id>_movar_segmsum.csv`.
6. **Mean over the variables** (`n_v` variables, ignoring those without
   data), saved in `csv/<id>_moran_mean.csv`, `csv/<id>_var_mean.csv` and
   `csv/<id>_movar_results.csv` (`Aver`, kept for reference):

   ```math
   MI_k = \frac{1}{n_v}\sum_v MI_{v,k}, \qquad
   VAR_k = \frac{1}{n_v}\sum_v VAR_{v,k}, \qquad
   Aver_k = \frac{MI_k + VAR_k}{2}
   ```

Every variable weighs the same in the scores below, whatever its units.

### Methods (`THRESHOLD_METHOD`)

**`'f'` (default): F-function of Johnson et al. (2015).** The same function
as `optimization_function=f` of the GRASS addon `i.segment.uspo`. With
`H_k = 1 - MI_k` (1: the neighbours differ the most) and `α =
THRESHOLD_ALPHA`, the threshold with the highest

```math
F_k = (1 + \alpha^2)\,\frac{VAR_k\,H_k}{\alpha^2\,H_k + VAR_k}
```

is chosen. `F` is a weighted harmonic mean of the homogeneity of the segments
and of their difference from their neighbours: it is high only when both are
high, so it penalises the thresholds that are good in one sense only (`F = 0`
at the highest threshold, where `VAR = 0`). `α` sets the weight of `VAR`
against `H`: with `α = 1` both weigh the same; as `α` grows `F` tends to
`VAR` and favours homogeneous segments (lower thresholds); as it decreases
`F` tends to `H` and favours segments that differ from their neighbours
(higher thresholds). The default `α = 0.5` comes from the test below.

**`'gs'`: Global Score of Espindola et al. (2006).** The same as
`optimization_function=sum` of `i.segment.uspo`: the threshold with the
lowest

```math
GS_k = (1 - VAR_k) + MI_k
```

The classical method, useful to compare with other studies. Being a sum,
a threshold can win with a very good value of one measure and a poor one of
the other.

**`'gs_fixed'`: Global Score with fixed bounds.** The threshold with the
lowest

```math
GS^{fix}_k = \frac{1}{n_v}\sum_v \left( \frac{V_{v,k}}{V^{tot}_{v,k}} + |I_{v,k}| \right)
```

The rescaling of `MI` and `VAR` uses the lowest and highest values of the
thresholds tested, so the score of a threshold, and sometimes the threshold
chosen, change when other thresholds are added or removed (Böck et al.,
2017). Here both terms have fixed bounds instead: `V / V^tot` goes from 0
(every pixel its own segment) to 1 (a single segment) and is `1 - R²` of the
segments, and `|I|` is at most about 1. The scores are then comparable between
IDs and study areas. Its weakness is the other side of the same coin: the two
terms can span very different ranges, and then one of them decides
(Georganos et al., 2018); in Guajares `V / V^tot` went from 0.43 to 0.69 and
`|I|` from 0.26 to 0.48.

**`'crossing'`: first crossing of the curves minus one threshold (the
original method of eHabitat+), and `'crossing_first'`: the first crossing.**
Where `MI_k - VAR_k` changes sign between two consecutive thresholds, of
indices `a` and `b`, the crossing is interpolated linearly on the indices `k`
(not on the values of the thresholds):

```math
x = a + \frac{VAR_a - MI_a}{(MI_b - MI_a) - (VAR_b - VAR_a)}\,(b - a)
```

and, from the first crossing `x_1`, the threshold index is

```math
k^* = \mathrm{round}(x_1) - 1 \quad (\texttt{'crossing'}), \qquad
k^* = \mathrm{round}(x_1) \quad (\texttt{'crossing\_first'})
```

so "minus one threshold" is the threshold before it in `SEGM_THRESHOLDS`
(with the default list, 0.1 less). If the curves do not cross, the threshold
in the middle of the list is used (0.5 of 0.1-0.9). Use it to reproduce results of earlier
versions. Two properties make it less reliable than the others: the crossing
is where `MI_k + (1 - VAR_k) = 1`, not where that sum (the Global Score) is
lowest; and, since `VAR` is 1 at the lowest threshold tested and 0 at the
highest, the curves almost always cross near the end, so the threshold
chosen tends to follow the highest threshold tested (in Guajares it chose 0.7
when testing 0.1 to 0.9, 0.6 with 0.1 to 0.8 and 0.5 with 0.1 to 0.7).

**A number (e.g. `0.5`): a fixed threshold**, which must be one of the
thresholds of `SEGM_THRESHOLDS` (otherwise the steps stop with an error that
lists them), to impose one or to compare scenarios with the same threshold.
It also saves time: the segmentation goes up the chain of thresholds only as
far as the one chosen (each one starts from the segments of the previous one,
so the segments are the same as when all of them are calculated) and only that
one is converted to vector, exported,
summarised, measured with Moran's I and shown. With `0.1` this is one
`i.segment`; with `0.9`, almost the whole chain, but still only one set of
results (with a list of thresholds of its own, the first threshold is one
`i.segment`). The plot and table that compare thresholds (`<id>_moran_var_mean.png`)
are not made, and `r2_<id>_hfts.png` shows only the curve of that threshold.
Changing the fixed threshold repeats the segmentation.

With all the methods the evaluated threshold closest to the result is used,
and ties go to the lowest threshold. `csv/<id>_threshold.csv` keeps the
scores of every threshold (column `threshold`: its index `k`) and the one
chosen (copied to `<id>_optim_thresholds.csv` with the results, next to
`segm_thresholds.csv`, the value of every `k`; the desktop app shows the
value next to `k`).

The rescaling of `MI` and `VAR` and the methods `'f'`, `'gs'` and `'crossing'`
depend on which thresholds are tested: with another `SEGM_THRESHOLDS` the same
method can choose another threshold, as the test below shows for the shorter
ranges.

### Test with the Guajares data

The methods were compared on ID 1 of the Guajares example (`PA_BUFFER = 500`,
7 variables): with the thresholds 0.1 to 0.9, with four shorter ranges
(0.1-0.8, 0.2-0.9, 0.1-0.7 and 0.3-0.9), leaving out each variable in turn,
and with other neighbours for Moran's I. Then the segments of 0.4, 0.5 and
0.7 were classified into HFTs (with `CLASS_METHOD = 'ward'`) and compared
with the R² of
[`r2_<id>_hfts.png`](Interpreting-the-outputs#variance-explained-by-the-hfts-r2_id_hftspng).

| `THRESHOLD_METHOD` | 0.1 to 0.9 | Other ranges | Without one variable | `'queen'` | 4 nearest segments |
|---|---|---|---|---|---|
| `'f'`, `α = 0.5` | **0.5** | 0.5 | 0.5 | 0.6 | 0.6 |
| `'f'`, `α = 1` | 0.4 | 0.4-0.5 | 0.4-0.5 | 0.6 | 0.6 |
| `'f'`, `α = 2` | 0.3 | 0.3-0.4 | 0.3-0.4 | 0.5 | 0.4 |
| `'gs'` | 0.4 | 0.4-0.5 | 0.4-0.5 | 0.6 | 0.4 |
| `'gs_fixed'` | 0.5 | 0.5 | 0.4-0.5 | 0.6 | 0.5 |
| `'crossing'` | 0.7 | 0.5-0.7 | 0.7 | 0.8 | 0.7 |
| `'crossing_first'` | 0.8 | 0.6-0.8 | 0.8 | 0.9 | 0.8 |

- `'f'` with `α = 0.5` chose the same threshold in all the ranges and without
  any of the variables; `'gs_fixed'` almost always. Both chose 0.5.
- With the same number of HFTs, the HFTs of 0.1 to 0.5 explain about the
  same variance up to about 10 HFTs, and those of 0.6 to 0.9 clearly less
  (see the figure of `r2_<id>_hfts.png`). 0.5 is the coarsest threshold
  that keeps the R² of the finer ones, from 144 segments instead of 354 at
  0.1. The HFT maps of 0.4 and 0.7 had little in common (adjusted Rand index
  0.13 for `p50`), so the choice matters.
- The crossing methods chose 0.7-0.8, at the coarse end, and moved with the
  highest threshold tested.
- With `'queen'`, Moran's I keeps decreasing up to 0.9 instead of rising at
  the end, and all the methods but the crossing ones chose 0.5-0.6.

This is one study area: check `<id>_moran_var_mean.png` and
`r2_<id>_hfts.png` with your data. `'gs_fixed'` is a good alternative when
the scores have to be compared between IDs, `'gs'` to compare with other
studies that use the Global Score, and a fixed threshold to compare scenarios.

The GRASS addon `i.segment.uspo` computes `'gs'` and `'f'` itself, running
`i.segment` for every threshold. It is not used here because it measures the
raw output of `i.segment` (before the merging of small segments and
`CLIP_TO_PA`) on the layers of the segmentation (PC1 to PC3) and averages
their variances before rescaling, so the layer with the largest variance
decides; here the same functions are applied to the final segments and to
every variable rescaled on its own.

## A6. Classification of the segments into HFTs

`moranvar_plots.R` reads `csv/park_<id>_hri_results<k*>.csv` and groups the
segments of the selected threshold into HFTs with Ward's hierarchical
clustering (Ward, 1963). `CLASS_METHOD` sets how the segments are described
and weighted; the tree is then cut with `SIMIL`.

### Methods (`CLASS_METHOD`)

**`'ward_area'` (default): Ward weighted by area on standardised means.**
Each segment `s` is described by its statistic `m_{s,v}` (mean or median,
`STAT_AGG`) of every variable, standardised with the standard deviation
`σ_v` of the pixels of the ID (from the variance inside and between the
segments, as `V^tot` in A5):

```math
z_{s,v} = \frac{m_{s,v} - \bar m_v}{\sigma_v}, \qquad
\bar m_v = \frac{\sum_s n_s\,m_{s,v}}{\sum_s n_s}
```

A variable constant in the whole area gets `z = 0` and does not count; a
segment without data in a variable gets the mean of the variable. With
`CLIP_PERCENTILE > 0` the statistic and the variance of every segment used
here are computed again from its pixels, each variable clipped to its
percentiles in the pixels of all the segments; the plots keep the original
values. The
segments are then joined with Ward's criterion weighting each one by its
number of pixels `n_s`: at every step the two groups `A` and `B` whose union
least increases the sum of squares of the pixels within the groups,

```math
\Delta(A, B) = \frac{N_A\,N_B}{N_A + N_B}\,\lVert \bar{\mathbf z}_A - \bar{\mathbf z}_B \rVert^2
```

are joined (`N`: number of pixels; `z̄`: means weighted by area). This is
`hclust(..., "ward.D2", members = n_s)` on the Ward distances
`sqrt(2 Δ)` between segments, which gives the same tree as Ward's method on
all the pixels, starting from the segments as groups. So the HFTs keep the
variance of the pixels within them as low as possible (the R² of
`r2_<id>_hfts.png` as high as possible), every variable weighs the same (in
units of its standard deviation), and a large segment weighs more than a
small fragment.

**`'ward_area_kmeans'`: the same, then weighted k-means.** After each cut,
every segment moves to the HFT with the nearest mean, and the means
(weighted by area) are computed again, until no segment moves: k-means
weighted by area starting from the HFTs of the tree, a usual way to
consolidate a Ward classification. It can only lower the variance within the
HFTs of that cut, but the HFTs of different cuts are no longer exactly nested:
their colours and order follow the tree, and the boxes of the dendrogram show
the HFTs before the consolidation. An HFT can be left without segments and
disappear.

**`'ward'`: the original method of eHabitat+.** Each segment is described by
the statistic and the variance of every variable, each one rescaled to 0-1
over the segments of the ID:

```math
\mathbf{f}_s = \left(\tilde m_{s,1}, \dots, \tilde m_{s,n_v},\ \tilde\sigma^2_{s,1}, \dots, \tilde\sigma^2_{s,n_v}\right),
\qquad
\tilde y_s = \frac{y_s - \min_t y_t}{\max_t y_t - \min_t y_t}
```

so the segments are compared by both their typical conditions and their
internal heterogeneity. The Euclidean distances between the vectors
(`vegan::vegdist`) are joined with Ward's criterion without weights
(`hclust(..., "ward.D2")`): every segment counts the same, whatever its size.

The **cophenetic correlation** of the tree, shown in the dendrogram plot, is
computed against the Euclidean distances between the segments in the
variables of the method (`z` or `f`).

The **silhouette width** of every segment (Rousseeuw, 1987), and its mean in
every cut and HFT weighted by area, measure how distinct the HFTs are, always
on the distances between the `z` of the segments (also with `'ward'`, so that
the methods can be compared): see
[Silhouette of the HFTs](Interpreting-the-outputs#silhouette-of-the-hfts-silhouette_id_k_cut_segmspng).

### Many segments (`ward_lowmem.py`)

`hclust`, the cophenetic correlation and the silhouette widths use the matrix
of the distances between every pair of segments: about 70 bytes × (number of
segments)² with the R² curves, some 200 GB with the 55,000 segments of a
threshold of 0.04 in Sierra Nevada. When a threshold has more than 7,500
segments (`LOWMEM_SEGMENTS` in `moranvar_plots.R` and `hft_state.py`),
`moranvar_plots.R` gets all three from `ward_lowmem.py` (Python with numba,
in parallel), which computes each distance when it needs it, so its memory
grows with the number of segments, not with its square:

- **The tree**: Ward's method with the nearest-neighbour chain (Murtagh,
  1983; Müllner, 2011). From a group it follows the chain of nearest
  neighbours until two groups are each other's nearest neighbour, and joins
  them. Ward's criterion is reducible (the union of two groups is never
  nearer to a third group than the nearer of the two), so joining reciprocal
  nearest neighbours gives the same tree as joining the nearest pair at every
  step. `Δ(A, B)` is computed from the means `z̄` and the pixels `N` of the
  groups, as above, so the merges and heights are those of
  `hclust(..., "ward.D2", members = n_s)`, written as an `hclust` object (with
  `'ward'`, the same without weights on `f`; a segment without data in a
  variable takes its mean there).
- **The cophenetic correlation**: over every pair of segments, with the
  cophenetic distance of a pair read from the dendrogram (the highest merge
  between the two leaves in its order).
- **The silhouette widths**: the distances from each segment to the others
  summed by HFT, for all the cuts at once.

With fewer segments nothing changes. With more the results are the same up to
rounding: on segmentations of Sierra Nevada of 505 to 22,864 segments, the
two ways gave the same merges, order of the leaves and HFTs of every cut
(`p10` to `p90`, and 2 to 30 HFTs), heights within 3 × 10⁻¹⁵ (relative),
cophenetic correlations within 2 × 10⁻¹⁰ and silhouette widths within
10⁻¹⁵, and the whole step on the Guajares example gave the same files (but
for these last digits). Two exceptions: with `'ward'`, a segment without data
in a variable takes its mean instead of leaving that variable out of its
distances (as `vegdist` does), which changes the tree; and segments with
exactly the same means can be joined in another order, which changes the
drawing of the dendrogram but not the HFTs. With 55,287 segments and 7 variables, the tree and its
cophenetic correlation took 17 s, the silhouettes of the nine cuts 9 s and
those of 2 to 30 HFTs 13 s (12 cores), with 0.5 GB of memory; with 165,911
segments, 1.3, 1.2 and 1.5 minutes with 1.5 GB (the matrices would need about
2 TB): the time grows with the square of the number of segments.

### Test with the Guajares data

The methods were compared with the segments of the thresholds 0.3, 0.4, 0.5
and 0.7 of the Guajares example (`PA_BUFFER = 500`), cut into 2 to 20 HFTs,
together with `'ward'` on the means only (without the variances; not an
option). The separability of the HFTs was measured with the pixels of
`../inVars`, standardised:

- **R²**: part of the variance of the pixels between the HFTs, mean over the
  variables (as in `r2_<id>_hfts.png`).
- **Jeffries-Matusita distance (JM)** between every pair of HFTs, the usual
  measure of class separability in remote sensing (Bruzzone et al., 1995).
  With `μ` and `Σ` the mean vector and the covariance matrix of the pixels of
  each HFT:

  ```math
  B = \frac{1}{8}(\boldsymbol\mu_a - \boldsymbol\mu_b)^T \Sigma^{-1} (\boldsymbol\mu_a - \boldsymbol\mu_b)
      + \frac{1}{2}\ln\frac{|\Sigma|}{\sqrt{|\Sigma_a|\,|\Sigma_b|}},
  \qquad \Sigma = \frac{\Sigma_a + \Sigma_b}{2},
  \qquad JM = 2\,(1 - e^{-B})
  ```

  from 0 (same distribution of the pixels) to 2 (completely separable). Its
  mean over all the pairs and its minimum (the least separable pair).
- **Silhouette width** (Rousseeuw, 1987) of every segment on the
  standardised means (how much closer it is to its HFT than to the next one,
  from -1 to 1), averaged weighting by area.

With the threshold 0.5 and 8 HFTs (the cut `p50` of `'ward'`):

| `CLASS_METHOD` | R² | Mean JM | Minimum JM | Silhouette |
|---|---|---|---|---|
| `'ward'` | 0.31 | 1.35 | 0.30 | 0.11 |
| `'ward'` on the means only | 0.34 | 1.30 | 0.63 | 0.19 |
| `'ward_area'` | 0.37 | 1.61 | 0.78 | 0.21 |
| `'ward_area_kmeans'` | 0.37 | 1.61 | 0.66 | 0.24 |

- Over the four thresholds and 2 to 20 HFTs, `'ward_area'` gave a higher R²
  and silhouette than `'ward'` in all the cases, a higher mean JM in 84 % of
  them and a higher minimum JM (a single pair, more variable) in 61 %.
- Most of the gain comes from leaving the variances out: they grow with the
  size of the segment (Spearman correlation with its number of pixels 0.64
  for temperature and 0.59 for precipitation), so they group the segments
  partly by their size. Weighting by area and standardising add the rest.
- With `'ward_area'`, the 9 HFTs of `p25` explain as much variance (R² 0.38)
  as the 19 HFTs of `p25` of `'ward'`.
- The maps change: the adjusted Rand index between the HFTs of `'ward'` and
  `'ward_area_kmeans'` with 8 HFTs was 0.41.
- `'ward_area_kmeans'` improves the silhouette a little more, but not the JM.

The R² and the silhouette are measured on the means, which favours the
methods that classify by them; the JM distance also accounts for the spread
of the pixels within each HFT, and favours `'ward_area'` too. Even so the
HFTs overlap (mean JM about 1.6, the least separable pair about 0.7): the
environmental gradients are continuous. Not tested: mixtures of normal
distributions (model-based clustering), fuzzy clustering, and Ward with
spatial constraints (ClustGeo; Chavent et al., 2018), which gives more
compact HFTs but, by construction, less separable ones.

### Cut of the tree and colours

1. **Cut of the tree** (`SIMIL`), with `h_max` the height of the last merge
   (with `'ward_area'` the heights grow with the size of the groups, so the
   same fractions give fewer HFTs than with `'ward'`):
   - `SIMIL = 3`: cuts at heights `0.10 h_max`, `0.25 h_max`, `0.50 h_max`,
     `0.75 h_max` and `0.90 h_max` (`p10`, `p25`, `p50`, `p75`, `p90`), with
     no limit on the number of HFTs. The percentages are those of
     `SIMIL_CUTS` (whole numbers from 1 to 99, e.g. `[15, 40, 60]` gives `p15`,
     `p40`, `p60`), which can be changed after a run and repeated from
     `plots` alone;
   - `SIMIL = 1`: cut at the first quartile of the merging heights;
   - `SIMIL = 2`: cut below the lowest merge (every segment apart), so the
     number of HFTs is set by the limits below.

   With `SIMIL` 1 and 2 the number of HFTs is then limited, cutting the tree
   into fewer groups, to

   ```math
   n_{HFT} \le \left\lceil \log_6 N \right\rceil \ (\text{upper} = 2)
   \ \text{or}\ \left\lceil \log_{10} N \right\rceil \ (\text{upper} = 1),
   \qquad n_{HFT} \le n_v - 1
   ```

   with `N` the number of pixels analysed. If a cut gives a single HFT, every
   segment is taken as its own HFT. The figures are drawn when there are at
   least two HFTs.
2. **Colours.** Without `SIMIL = 3`, the Set1 palette (interpolated beyond 8
   HFTs). With `SIMIL = 3`, `hier_colours()` gives colours that follow the
   hierarchy of the cuts, as the "tree colors" of Tennekes & de Jonge (2014)
   in the HCL colour space. The cuts with more than one HFT are taken from the
   broadest to the finest (identical cuts once):
   - the HFTs of the broadest cut share out the circle of hues (0-360°), each
     one a part proportional to the number of HFTs of the finest cut it
     contains, in the order of the dendrogram, keeping 75 % of its part and
     leaving the rest as gaps between families;
   - every HFT of the next cut gets, in the same way, a part of the range of
     the HFT that contains it (here without gaps), and so on down to the
     finest cut;
   - the colour of an HFT is `hcl(h, 80, L)`, with `h` the centre of its range
     (plus 15°), chroma 80 and luminance `L` 60 in the broadest cut and, in
     the others, alternately 47 and 69 between neighbouring HFTs of a family;
     an HFT that does not change from one cut to the next keeps its colour.

   These values were chosen with a palette validator (lightness band, chroma,
   and colour difference between neighbouring colours of the legend for normal
   vision and colour blindness): in the example, the palettes of up to about
   10 HFTs pass every check except the contrast of the lightest colours with
   a white background.

### Subclasses of the pixels of the HFTs (`HFT_SUBCLASSES`)

The HFTs group whole segments by the mean of their pixels, so what changes
inside a segment is lost: a wet meadow that is only part of a segment is
averaged with the rest of it. With `HFT_SUBCLASSES = True`, after each cut the
**pixels** of every HFT are also divided into subclasses (`subclasses.R`):

1. The variables of the pixels of the HFTs are standardized with their mean
   and standard deviation (`z`).
2. **Threshold of the cut**: the cost of Ward of merging the two most similar
   HFTs, the increase of the sum of squares of the pixels
   ```math
   T = \min_{a \ne b} \frac{n_a n_b}{n_a + n_b} \lVert \bar z_a - \bar z_b \rVert^2
   ```
   with `n` the pixels of each HFT and $\bar z$ their mean (only the HFTs
   that could be divided, of 20 pixels or more, if there are two: an HFT of a
   few pixels would give a cost near 0). A cut with many, similar HFTs (`p10`)
   has a lower threshold than one with few, different HFTs (`p90`).
3. **Bisection**: each HFT starts as one subclass. The subclass whose division
   in two by k-means (10 random starts on at most 50,000 of its pixels, then
   Lloyd with all of them) most reduces the sum of squares of its pixels is
   divided, and so on, while the reduction is at least `T`: a subclass
   separates its pixels at least as much as the most similar HFTs are
   separated. So the number of subclasses follows from the variability of the
   HFTs of each cut, without another parameter: a heterogeneous HFT gets
   several, a homogeneous one is not divided (a single subclass, e.g. `22.1`;
   at most 99 per HFT, halves of at least 10 pixels). So the broad cuts
   (`p50`-`p90`), whose HFTs are very different, usually keep one subclass per
   HFT, and the fine ones get more subclasses than HFTs.
4. The pixels with data in only some of the variables go to the nearest
   subclass of their HFT (mean distance in the variables with data).

The subclasses stay inside their HFT and are numbered from the largest:
`22.1`, `22.2`... (code `100 × HFT + subclass` in the GeoTIFF). They follow the
pixels, not the segments, so their map has more isolated pixels than that of
the HFTs. The similarity (A12) and the comparator use the HFTs, not the
subclasses. The subclasses use all the values of the pixels, also with
`CLIP_PERCENTILE` (which only clips them for the tree), so they can set apart
extreme pixels. The threshold is the cost of Ward weighted by area: with
`CLASS_METHOD = 'ward'` (unweighted) two small, similar HFTs can make it low,
and the subclasses many more (in Guajares, 369 for the 45 HFTs of `p10`,
against 54 for 28 with `'ward_area'`).

**Test with the borreguiles of Sierra Nevada** (wet meadows above 2,000 m,
7 variables, 5.5 million pixels of 10 m, two segmentations, 10, 20 and 30 HFTs,
five seeds of k-means): the threshold gave 1.6 to 2.3 times as many classes as
HFTs (16, 39-45 and 66-68), the same with every seed (adjusted Rand index
0.97-1). The class that best matched a map of borreguiles made with a Random
Forest (Jaccard index) was better than with Ward cut into the same number of
classes in 6 of 6 cases (0.14-0.23 against 0.09-0.18), and so was the one that
best matched the official habitat 6230 in 5 of 6. Ward divides an HFT rich in
borreguil into HFTs with 41, 27 and 15 % of borreguil because half of its area
is in segments that are only partly borreguil; its subclasses separated it
into 57 and 8 %. The Random Forest used these variables pixel by pixel, which
favours the subclasses: the official habitat, independent but coarse, is the
fairer check.

## A7. How the figures are computed

- **Threshold plot**: `MI_k`, `VAR_k` and the score of the method of A5
  (rescaled to 0-1, 1 at the best threshold), or the crossings with
  `'crossing'` and `'crossing_first'`.
- **R² of the HFTs** (`r2_<id>_hfts.png`): the segments of every threshold
  are rasterised on the grid of the first variable and, for every segment
  `s` and variable `v`, the number of pixels `n_s`, the sum `S_s` and the sum
  of squares `Q_s` of the pixel values (centred on their mean) are added up.
  The segments of the threshold are classified with `CLASS_METHOD` (A6) into
  2, 3, ... HFTs and, for
  every partition, with `N_h` and `S_h` the sums over the segments of HFT `h`
  and `N`, `S`, `Q` over all of them:

  ```math
  R^2_v = \frac{\sum_h S_h^2 / N_h - S^2 / N}{Q - S^2 / N}
  ```

  which is the `eta²` of the heatmap; the figure shows its mean over the
  variables. The R² of the segments (each segment its own HFT) is the
  highest that the HFTs of a threshold can reach. Being computed from the
  pixels, it does not depend on `STAT_AGG`. The dashed line is the bend of
  the selected curve (Kneedle) and the suggested cut the closest to it (see
  [Variance explained by the HFTs](Interpreting-the-outputs#variance-explained-by-the-hfts-r2_id_hftspng)).
- **Dendrogram**: the tree of A6 with `rect.hclust()` boxes for the HFTs of
  the cut; the subtitle is the cophenetic correlation.
- **Silhouette**: with `D` the Euclidean distances between the `z` of the
  segments, `a` the mean of `D` to the other segments of the HFT, `b` the
  smallest mean of `D` to the segments of another HFT and `s = (b - a) / max(a, b)`
  (0 for a segment alone in its HFT; Rousseeuw, 1987, as `cluster::silhouette`
  of R), computed with `rowsum()` of `D` by HFT. The mean of a cut or an HFT
  weights `s` by the pixels of each segment. Each bar of the plot is as thick
  as the area of its segment.
- **Tree of the HFTs of the cuts**: for every two consecutive cuts, the area
  shared by each HFT of the upper cut and each HFT of the lower one (the
  pixels of the segments that are in both, times the area of a pixel), which
  sets the width of the lines. The HFTs of `p10` are placed at 1, 2, ... in
  the order of the dendrogram, and every HFT of the cut above at the mean of
  the positions of the HFTs below that share area with it, each weighted by
  the part of its area that comes from it (with nested cuts, the plain mean
  of the HFTs it splits into).
- **Map and shapefile**: `shp/park_segm_<id>_<k*>_diss.shp` joined with the
  HFT of every segment and with the radar profile of its HFT, drawn with
  `ggplot2::geom_sf` with the study area (`pa/`, reprojected if needed) on
  top.
- **Radar**: for every HFT `h` and variable `v`, the mean of `m_{s,v}` over
  its segments (not weighted by area), rescaled to 0-1 over the HFTs.
- **Pixels of each HFT** (boxplots, heatmap, PCA): the variables are read
  from `../inVars` with `terra` (resampled with nearest neighbour to the grid
  of the first variable when needed; NoData removed), the HFT shapefile is
  rasterised on that grid, and the area of each pixel comes from
  `terra::cellSize` (hectares).
- **Boxplots**: quartiles of the pixels of every HFT, whiskers to the most
  extreme pixel within 1.5 times the interquartile range.
- **Heatmap**: with `x̄_v` and `s_v` the mean and standard deviation of all
  the classified pixels, `n_h` and `x̄_{h,v}` the number of pixels and the
  mean of HFT `h`:

  ```math
  z_{h,v} = \frac{\mathrm{median}_h(x_v) - \bar x_v}{s_v},
  \qquad
  \eta^2_v = \frac{\sum_h n_h\,(\bar x_{h,v} - \bar x_v)^2}{\sum_i (x_{i,v} - \bar x_v)^2}
  ```

- **Correlation between the variables** (`cor_<id>_vars.png`): `cor()` of
  the pixel values inside the segments of the selected threshold, with the
  pixels with data in both variables of each pair
  (`use = 'pairwise.complete.obs'`).
- **PCA biplot**: eigen-decomposition of the correlation matrix of the
  standardised pixels (complete cases). The centroids are the mean scores of
  the pixels of every HFT, the ellipses those of a bivariate normal with the
  mean and covariance of these scores at the 50 % level (radius
  `sqrt(qchisq(0.5, 2))`), and the arrows the loadings (eigenvectors times the
  square root of the eigenvalues, i.e. the correlations between variables and
  components), all scaled together to the size of the plot.

## A8. Intermediate files

| File | Written by | Content |
|---|---|---|
| `csv/study_area.csv` | segmentation | Study area of the files in `csv`, `shp` and `tiffs`. |
| `csv/segm_done.csv` | segmentation | IDs whose segmentation finished. |
| `csv/segm_thresholds.csv` | segmentation | `k value`: the value of every threshold `k` of `SEGM_THRESHOLDS` (A3, 5). |
| `csv/park_<id>_<k>.csv` | segmentation | `segm_id` of every segment of threshold `k`. |
| `csv/ecoregs<k>.csv` | segmentation | `k` once per segment: list of thresholds read by the statistics step. |
| `shp/park_segm_<id>_<k>.shp` | segmentation | Segments of threshold `k` (`cat`, `cat_pa`, `segm_id`). |
| `tiffs/segm_<id>_<k>.tif` | segmentation | Segments of threshold `k`: the `cat` of the segment of every pixel, 0 outside them. |
| `csv/segm_<id>_<k>_ids.csv` | segmentation | `cat` and `segm_id` of every segment of threshold `k`. |
| `tiffs/rndseed_<id>.tif` | segmentation | Seed map of the first segmentation. |
| `csv/park_<id>_hri_results<k>.csv` | statistics | Statistics of every segment (A4). |
| `csv/ecoregs_done<k>.csv` | statistics | Log of the thresholds processed. |
| `shp/park_segm_<id>_<k>_diss.shp` | moranvar.py | Segments dissolved by `segm_id`. |
| `csv/<id>_movar_thresholds.csv` | moranvar.py | Threshold, number of segments and of pixels (one row per threshold). |
| `csv/<id>_threshold.csv` | moranvar.py | Measures and score of every threshold and the one chosen (A5), read by `moranvar_plots.R`. |
| `csv/<id>_moran_segm.csv`, `_var_segm.csv`, `_movar_segmsum.csv` | moranvar.py | `MI`, `VAR` and their mean per variable (rows) and threshold (columns). |
| `csv/<id>_moran_mean.csv`, `_var_mean.csv`, `_movar_results.csv` | moranvar.py | `MI_k`, `VAR_k` and `Aver_k` per threshold. |

`csv`, `shp` and `tiffs` only hold the last study area processed (they are
emptied when the segmentation starts from scratch). `run_state.json` (in
`segm_optim`) is the record of A11.

## A9. Reproducibility

- The seed map of the segmentation (`seed=10`) and the `segm_id` of the
  segments are the same on every run, so the same inputs give the same
  results.
- `processing_metadata.txt` records the options of every run, and
  `run_state.json` the inputs of every step.

## A10. Fixed parameters and limitations

- The thresholds are those of `SEGM_THRESHOLDS` (by default the nine of 0.1 to 0.9, at most 99; with a fixed
  threshold, the chain stops at it); the three principal components (with
  `SEGM_PCA = True`) and the `i.segment` parameters (`region_growing`,
  `euclidean`, 20 iterations, 10000 MB of memory) are fixed in
  `segmentation_pca_par.py`; `upper` is set in
  `moranvar_plots.R`.
- With `SEGM_PCA = True` at least three variables are needed (three
  principal components); with `SEGM_PCA = False` one is enough.
- The CRS must be projected (`setup.py` stops with a geographic CRS), in
  metres.
- The parallelism is over the IDs: one ID uses one core.
- The boxplots, heatmap and PCA biplot read the whole rasters of `../inVars`
  into memory.
- A change to `palist.csv` (e.g. one more ID) repeats the segmentation of
  every ID, not only of the new one.
- Changes to the input files are detected by their size and modification
  time, not by their content: copying a file again with a new date counts as
  a change.

## A11. Run record (hft_state.py and run_hft.py)

`hft_state.py` keeps `run_state.json`, with:

- for every study area, what `setup.py` imported: its options, the folder
  of `../inVars` used (`INVARS_FOLDER`) and the size and modification time of
  every file of `../inVars` (of every folder imported) and of the study area
  file;
- for every step (segmentation, statistics, Moran's I, variance and threshold,
  HFTs and plots), the inputs it was run with (the table of step 6:
  options of `config.py`, `palist.csv`, input files and a hash of its own
  code), a hash of those inputs together with the inputs of all the steps
  before it, and whether it finished;
- for every study area and scenario, the inputs of all the steps that
  produced its results (written when the last step finishes), which
  `run_hft.py` compares with the current ones to warn when a scenario name is
  used again with other options.

A step is up to date when it finished and that hash is the same as the one
computed now. When a script starts, it checks that every step before it is up
to date (else it stops and says which one to run and why), records that it is
running and, at the end, that it finished; `moranvar_plots.R` does the same
through `python3 hft_state.py check|start|done plots`. Since the hash of a
step includes the inputs of the steps before it, a change that makes a step
out of date makes all the steps after it out of date too. `run_hft.py` reads
the same record to run the
first step that is out of date and all the steps after it, and
`python3 hft_state.py` alone prints the status of every step.

## A12. Similarity of the HFTs in the ecoregion

`similarity.py` compares every HFT of one cut of a scenario with every pixel of its ecoregion, with the same
variables as the HFTs at the ecoregion scale ([Similarity and landscape metrics](Similarity-and-landscape-metrics)).
It does what `pas/subpas_loop_segm_optim.py` and `ehab_optim.py` did in the global run of eHabitat+
(Martínez-López et al., 2023), with any grid and CRS instead of the global 1 km rasters in Mollweide.

1. **Variables.** The variables of the scenario are those of `ENV_VARS` in its `processing_metadata.txt`. Each one is
   paired with the file of `ecoregion/` (next to it) with the same name without the number in front and the
   extension, in lower case (as the app does). All the ecoregion files must be on the same grid, with a projected
   CRS. A pixel is used only if it has data in all the variables (complete cases).
2. **Grid of the similarity.** With `ECOSIM_RESOLUTION = 0` it is the grid of the ecoregion variables. With a
   multiple `f` of its pixel, every coarse pixel is a block of `f × f` pixels of it, with the edges of the grid moved
   to multiples of the coarse pixel (when the ecoregion grid has its edges at multiples of its own pixel, as the
   grids of `get_vars_gee.py`; otherwise the blocks start at its corner). The value of a coarse pixel is the mean of
   its pixels with data, if they cover at least half of it (`MIN_VALID_FRACTION`); otherwise it has no data. This
   is the areal mean, as `r.resamp.stats` or `gdalwarp -r average` would compute it.
3. **Pixels of each HFT.** The polygons of the cut (`hft`, or `sub_code` for the subclasses with
   `ECOSIM_CLASSES = 'subclass'`) are drawn (`gdal.RasterizeLayer`, pixel centres) on a
   grid `s` times finer than the similarity grid, aligned with it, where `s` = similarity pixel / pixel of the HFT
   map (10 with 100 m and 10 m; with nested grids these sub-pixels are exactly those of the HFT map). This gives the
   fraction of every similarity pixel covered by every HFT. A pixel belongs to the HFT that covers most of it, if it
   covers at least `ECOSIM_MIN_COVER` of it (0.5); mixed pixels below it belong to no HFT. Only the pixels of the
   HFT with data in the ecoregion variables are its pixels (`NrPixHFT`, `ref_pixels`). The polygons extend over the
   buffer of the study area (`PA_BUFFER`), as the HFT maps. In eHabitat+ the HFT was rasterized at 1 km and its
   pixels read from the same 1 km rasters as the ecoregion: a pixel belonged to the HFT if its centre was inside
   it, which is close to this rule.

   The mean and covariance of an HFT come from these pixels, not from the pixels of the HFT map (10 m), so that the
   HFT and the pixels it is compared with are measured with the same pixel and the same product. In Guajares the
   10 m variables averaged to 100 m are less variable than at 10 m (standard deviation 0.82-0.86 times that of
   10 m for NDVI, LSWI and slope), and the NDVI percentiles of the ecoregion grid, computed by Earth Engine on 100 m
   pixels, differ from the mean of the 10 m percentiles (NDVI p95: -0.038, r = 0.93; NDVI p5: +0.013; temperature
   and precipitation are the same). A covariance of 10 m pixels would be too wide for the 100 m pixels, giving
   smaller distances and too much similar area, and the bias would shift the HFT away from the ecoregion values.
4. **Minimum of pixels.** An HFT with fewer than `max(5, p + 1)` pixels (`p` = number of variables) is not compared
   (`Status = too_few_pixels`): its covariance would be singular. One with fewer than `3p` pixels is compared but
   marked `few_pixels`, because its covariance is unstable.
5. **Reference of the HFT.** The mean `μ` and standard deviation of every variable in the pixels of the HFT, and the
   correlation matrix `R` of the standardised variables. A variable that is constant in the HFT (standard deviation
   below 10⁻⁶ times that of the ecoregion) is left out of the distance. If `R` is not positive definite (Cholesky
   fails, e.g. with two variables that repeat the same gradient), the smallest of 10⁻⁸, 10⁻⁶, 10⁻⁴ or 10⁻² that
   makes it so is added to its diagonal (`ridge` in `similarity_metadata.txt`; 0 in Guajares). A variable with the
   same value in all the pixels of an HFT (or of the whole area) would make its covariance singular, and the
   Mahalanobis distance cannot be computed (`ehab_optim.py` failed there): it is left out of the distance of that
   HFT, as `ehab_optim.py` already did with the variables whose range in the HFT was below 0.001, and the run says
   so (`left out, constant in the HFT: <variable>`, and `vars_dropped` in `similarity_run.json`); `NrVars`, the
   degrees of freedom, has one variable less. An HFT whose variables are all constant is not compared
   (`too_few_pixels`). `ehab_optim.py` also added random noise to the HFT values (uniform, 0 to 0.001) against the
   same failure, which made the results change from run to run; the ridge does the same job deterministically.

   With `ECOSIM_COVARIANCE = 'mcd'` (the default), `μ` and the covariance are those of the **Minimum Covariance
   Determinant** (Rousseeuw, 1984) instead of those of all the pixels: among the subsets of `h = ⌊(n + p + 1)/2⌋`
   pixels, the one whose covariance has the smallest determinant, found with FastMCD (Rousseeuw & Van Driessen,
   1999: 200 random starts of `p + 1` pixels with two C-steps on a subsample of up to 3000 pixels, the 10 best
   iterated to convergence on all of them; fixed seed). Its covariance is multiplied by `median(D²) / χ²₀.₅,ₚ`
   (consistency at the normal distribution), and the final `μ` and covariance are those of the pixels with
   `D² ≤ χ²₀.₉₇₅,ₚ` (reweighting), as `sklearn.covariance.MinCovDet`. Outliers among the pixels of the HFT (mixed
   pixels at its edges, roads, clouds), up to half of them, then do not widen its covariance. With fewer than `3p`
   pixels, or a singular MCD covariance, the classic one is used (`Covariance` in `hri_results.csv`).
6. **Similarity.** For every pixel `x` with data in the ecoregion of the HFT, the squared Mahalanobis distance

   ```math
   D^2 = (\mathbf{x} - \boldsymbol{\mu})^\top \Sigma^{-1} (\mathbf{x} - \boldsymbol{\mu})
       = \mathbf{z}^\top R^{-1} \mathbf{z}, \qquad z_v = \frac{x_v - \mu_v}{\sigma_v}
   ```

   (computed as `‖L⁻¹z‖²` with the Cholesky factor `L` of `R`, Mahalanobis, 1936), and its similarity, the
   probability of a χ² distribution with `p` degrees of freedom (`p` = variables used) of a distance at least as
   large:

   ```math
   s(\mathbf{x}) = P\left(\chi^2_p \ge D^2\right)
   ```

   It is 1 at the mean of the HFT and decreases with the distance; if the variables of the HFT were multivariate
   normal, the similarities of its own pixels would be uniform between 0 and 1 (mean 0.5). Values of 0.001 or less
   are set to 0, as in eHabitat+ (Clark et al., 1993, and Dubois et al., 2013, used this probability as habitat
   suitability and similarity).
7. **Ecoregion of each HFT.** With a single polygon in the file of the ecoregions (or without the file), every pixel
   with data is compared: the ecoregion variables of `get_vars_gee.py` are already clipped to the ecoregions. With
   several polygons, they are drawn on the similarity grid (pixel centres) and each HFT is compared only with the
   pixels of the ecoregion where most of its pixels are; the similarity map has no data elsewhere. eHabitat+ took
   the ecoregion with most pixels in the bounding box of the HFT, and compared it with the ecoregion and a buffer of
   250 km around it; here there is no buffer (the variables cover the ecoregions that the study area touches).

8. **Comparison areas.** With `ECOSIM_AREA`, the pixels compared are those of another folder of variables (a
   comparison area of `get_vars_gee.py --area`, or any folder with the same variables), and the area is not split
   into ecoregions. If that folder has a subfolder `study_area` (the study area at the pixel of the area, on the same
   grid lines; `get_vars_gee.py` downloads it when the area does not contain the study area) with all the variables,
   computed with the same recipe (same `spec` in their `gee_vars.json`), the pixels of every HFT (step 3) are taken
   from it; otherwise from the area itself. The pixels of the HFT that fall inside the area are left out of its
   similar areas, as in step 2 of A13.

9. **Fit in the study area.** Every HFT `h` with a threshold `T` (A13) is also compared with the pixels of every
   HFT `k` of its own study area (those of step 3): `fit_matrix.csv` has the % of the pixels of `k` with
   `s ≥ T`. `StudySim_pct` is the % of all the HFT pixels of the study area with `s ≥ T`, and `SelfFit_pct` the % of
   those that are `h` (the precision of the map in the study area). A robust map finds its own HFT and little else of
   the study area. The % for `k = h` is not part of the fit: it is set by `T`, the mean or median similarity of the
   pixels of `h` above 0, so about half of those are at or above it.

Differences with `ehab_optim.py`, besides the grids: the pixels outside the ecoregion are NoData (they were 0 in
all the variables and got a similarity); missing values are left out (they were interpolated along the rows of the
raster); there is no random noise; the HFT pixels are on the same grid as the ecoregion pixels (they could be one
pixel off); the threshold is not rounded to two decimals; and an HFT with few pixels or a singular covariance is
reported in `Status` instead of stopping the run or writing `None`; and by default the covariance is the robust
MCD.

## A13. Landscape metrics and indices of the study area

For every HFT, with its similarity map `s`, its `n` pixels (`NrPixHFT`) and pixel area `a` (`PixelSize_m²`):

1. **Threshold.** `T` = mean (`ECOSIM_STAT = 'mean'`, column `AveHFTSim`) or median (`MedianHFTSim`) of the
   similarity of the pixels of the HFT with similarity above 0. `NrSimPixHFT` = pixels of the HFT with `s ≥ T`.
2. **Similar pixels.** The pixels of the ecoregion outside the HFT with `s ≥ T`: `NrSimPixEco`, and their area
   `SimAreaEco_km2` = `NrSimPixEco · a`. The pixels of the other HFTs of the study area can be similar. 
3. **Patches.** Groups of similar pixels connected through a side or a corner (`ECOSIM_NEIGHBOURS = 8`, as in
   eHabitat+) or only through a side (`4`), labelled with `scipy.ndimage.label`: their number `NrSimLcpPatEco`, the
   pixels of the largest one `NrPixLargLcpPat` (`LargPatArea_km2`) and the number of patches at least as large as
   the HFT, `NrSimLcpPatEqLargArea`.
4. **Ratios.**

   | Column | Formula | Meaning |
   |---|---|---|
   | `NrSimPixEco_NrPixHFT_ratio` | `NrSimPixEco / n` | similar area relative to the HFT |
   | `NrPixLargLcpPat_NrPixHFT_ratio` | `NrPixLargLcpPat / n` | largest similar patch relative to the HFT |
   | `HSR` | pixels of the patches with at least `n` pixels / `n`; if there is none, `NrPixLargLcpPat / n` | habitat similarity ratio (the HSI of the paper): ≥ 1 when at least one patch is as large as the HFT |
   | `Aggregation` | `NrSimPixEco / NrSimLcpPatEco` | mean size of the patches (pixels): high when the similar area is in few large patches |

   An HFT without similar pixels (`Status = no_similar`) has `NrSimPixEco`, `NrSimPixEco_NrPixHFT_ratio`,
   `NrSimLcpPatEco` and `SimAreaEco_km2` = 0, its threshold and `NrSimPixHFT` as usual, and `NrPixLargLcpPat`,
   `LargPatArea_km2`, `NrPixLargLcpPat_NrPixHFT_ratio`, `HSR`, `NrSimLcpPatEqLargArea` and `Aggregation` NA.

**Indices of each study area** (`thdi.R`, Martínez-López et al., 2023), from the rows of its HFTs in
`hri_results.csv`:

| Column | Formula | Meaning |
|---|---|---|
| `TerrEco` | number of ecoregions (`ECO_ID` of the file of the ecoregions) that intersect the HFT polygons | 1 without the file |
| `MarEco` | the same with the marine ecoregions (`ECOSIM_MARINE`, e.g. MEOW) | 0 without them |
| `TotEco` | `TerrEco + MarEco` | |
| `NrHFT` | HFTs of the study area | |
| `SIH` | `-Σ pᵢ ln pᵢ`, `pᵢ` = share of HFT `i` in the area of the HFTs (`HFTArea_ha`); 1 if it is 0 | Shannon diversity of the HFTs |
| `THD` | `TotEco · SIH` | total habitat diversity |
| `THR` | median of the `HSR` of the HFTs / `TerrEco` | total habitat replaceability: how much similar land the HFTs have in their ecoregions |
| `THDI` | `THD / THR` | total habitat diversity index: high for diverse study areas whose habitats are hard to find elsewhere |

`SIH` uses the area of the HFT polygons (from the 10 m map) instead of `NrPixHFT`, which depends on the pixel size
of the similarity. HFTs without `HSR` (too few pixels, no similar pixels) are left out of the median; `THR` and
`THDI` are NA if no HFT has an `HSR`.

## References

- Böck, S., Immitzer, M., & Atzberger, C. (2017). On the objectivity of the
  objective function: problems with unsupervised segmentation evaluation
  based on Global Score and a possible remedy. *Remote Sensing*, 9(8), 769.
  https://doi.org/10.3390/rs9080769
- Bruzzone, L., Roli, F., & Serpico, S. B. (1995). An extension of the
  Jeffreys-Matusita distance to multiclass cases for feature selection. *IEEE
  Transactions on Geoscience and Remote Sensing*, 33(6), 1318-1321.
  https://doi.org/10.1109/36.477187
- Chavent, M., Kuentz-Simonet, V., Labenne, A., & Saracco, J. (2018).
  ClustGeo: an R package for hierarchical clustering with spatial
  constraints. *Computational Statistics*, 33(4), 1799-1822.
  https://doi.org/10.1007/s00180-018-0791-1
- Clark, J. D., Dunn, J. E., & Smith, K. G. (1993). A multivariate model of female black bear habitat use for a
  geographic information system. *The Journal of Wildlife Management*, 57(3), 519-526.
  https://doi.org/10.2307/3809276
- Dubois, G., Schulz, M., Skøien, J., Bastin, L., & Peedell, S. (2013). eHabitat, a multi-purpose Web Processing
  Service for ecological modeling. *Environmental Modelling & Software*, 41, 123-133.
  https://doi.org/10.1016/j.envsoft.2012.11.005
- Espindola, G. M., Câmara, G., Reis, I. A., Bins, L. S., & Monteiro, A. M.
  (2006). Parameter selection for region-growing image segmentation
  algorithms using spatial autocorrelation. *International Journal of Remote
  Sensing*, 27(14), 3035-3040.
- Georganos, S., Lennert, M., Grippa, T., Vanhuysse, S., Johnson, B., &
  Wolff, E. (2018). Normalization in unsupervised segmentation parameter
  optimization: a solution based on local regression trend analysis.
  *Remote Sensing*, 10(2), 222. https://doi.org/10.3390/rs10020222
- Johnson, B. A., Bragais, M., Endo, I., Magcale-Macandog, D. B., &
  Macandog, P. B. M. (2015). Image segmentation parameter optimization
  considering within- and between-segment heterogeneity at multiple scale
  levels: test case for mapping residential areas using Landsat imagery.
  *ISPRS International Journal of Geo-Information*, 4(4), 2292-2305.
  https://doi.org/10.3390/ijgi4042292
- Mahalanobis, P. C. (1936). On the generalized distance in statistics. *Proceedings of the National Institute of
  Sciences of India*, 2(1), 49-55.
- Martínez-López, J., Bertzky, B., Robuchon, M., Bonet, F. J., & Dubois, G. (2023). Assessing habitat diversity and
  potential areas of similarity across protected areas globally. *Ecological Informatics*, 75, 102090.
  https://doi.org/10.1016/j.ecoinf.2023.102090
- Kaufman, L., & Rousseeuw, P. J. (1990). *Finding Groups in Data: An
  Introduction to Cluster Analysis*. Wiley.
  https://doi.org/10.1002/9780470316801
- Müllner, D. (2011). Modern hierarchical, agglomerative clustering
  algorithms. arXiv:1109.2378. https://arxiv.org/abs/1109.2378
- Murtagh, F. (1983). A survey of recent advances in hierarchical clustering
  algorithms. *The Computer Journal*, 26(4), 354-359.
  https://doi.org/10.1093/comjnl/26.4.354
- Murtagh, F., & Legendre, P. (2014). Ward's hierarchical agglomerative
  clustering method: which algorithms implement Ward's criterion? *Journal of
  Classification*, 31, 274-295.
- Rousseeuw, P. J. (1984). Least median of squares regression. *Journal of the American Statistical
  Association*, 79(388), 871-880. https://doi.org/10.1080/01621459.1984.10477105
- Rousseeuw, P. J. (1987). Silhouettes: a graphical aid to the
  interpretation and validation of cluster analysis. *Journal of
  Computational and Applied Mathematics*, 20, 53-65.
  https://doi.org/10.1016/0377-0427(87)90125-7
- Rousseeuw, P. J., & Van Driessen, K. (1999). A fast algorithm for the minimum covariance determinant estimator.
  *Technometrics*, 41(3), 212-223. https://doi.org/10.1080/00401706.1999.10485670
- Satopää, V., Albrecht, J., Irwin, D., & Raghavan, B. (2011). Finding a
  "Kneedle" in a haystack: detecting knee points in system behavior. *31st
  International Conference on Distributed Computing Systems Workshops*,
  166-171. https://doi.org/10.1109/ICDCSW.2011.20
- Tennekes, M., & de Jonge, E. (2014). Tree colors: color schemes for
  tree-structured data. *IEEE Transactions on Visualization and Computer
  Graphics*, 20(12), 2072-2081. https://doi.org/10.1109/TVCG.2014.2346277
- Ward, J. H. (1963). Hierarchical grouping to optimize an objective
  function. *Journal of the American Statistical Association*, 58(301),
  236-244. https://doi.org/10.1080/01621459.1963.10500845
