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
        SEG["<b>segmentation_pca_par.py</b><br>for every area ID, in parallel:<br>PCA (if SEGM_PCA), region growing at 9 thresholds,<br>merging of small segments"]
        SEGOUT[/"shp/park_segm_ID_K.shp<br>tiffs/pa_SEGMID.tif<br>csv/park_ID_K.csv"/]
        STAT["<b>get_mean_median_var.py</b> + ehab_segm_core.py<br>mean or median, variance and size<br>of every variable in every segment"]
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
```

`run_hft.py` first shows the scenario (and lets you change it), then runs
`segmentation_pca_par.py`, `get_mean_median_var.py` and `moranvar.py` (or only
`moranvar_plots.R`) in this order, starting from the first one that is out of
date according to `run_state.json` (A11), and runs `setup.py` first when an
input file or `INVARS_FOLDER` changed. The scripts can also be run one by one: each one checks in
`run_state.json` that the steps before it are up to date.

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
    SP -- "True" --> F["i.pca -n: standardised PCA of ENV_VARS0<br>group of PC1, PC2 and PC3"]
    SP -- "False" --> F2["copies of the ENV_VARS0 variables<br>on the working region, grouped"]
    F --> G{"next threshold<br>0.1, 0.2 ... 0.9"}
    F2 --> G
    G -- "0.1: seeds = random map, minsize = minarea" --> H["i.segment region growing<br>Euclidean distance on the layers of the group"]
    G -- "0.2 to 0.9: seeds = segments of the previous threshold" --> H
    H --> I["copy of the segments,<br>masked to the polygons if CLIP_TO_PA"]
    I --> J["merge segments smaller than minarea:<br>within SMALL_SEGM_RADIUS, then the nearest"]
    J --> K["r.to.vect, segm_id = ID + k + 5-digit number<br>shp/park_segm_ID_K.shp"]
    K --> L["one mask per segment<br>tiffs/pa_SEGMID.tif, csv/park_ID_K.csv"]
    L --> G
    G -- "after 0.9" --> M["ID added to csv/segm_done.csv<br>mapset removed"]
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
   correlated environmental variables, are grouped for the segmentation.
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
5. **Region growing at nine thresholds.** `i.segment` (`method=region_growing`,
   `similarity=euclidean`, `iterations=20`, `memory=10000`) merges
   neighbouring segments that are each other's most similar neighbour while
   the Euclidean distance between their values (PC1-PC3, or the variables
   with `SEGM_PCA = False`), each layer scaled to 0-1 with its minimum and
   maximum, is below the threshold (0: only identical pixels merge, 1:
   everything merges). It runs for the thresholds 0.1 to 0.9:
   - at 0.1 it starts from the seed map and segments smaller than `minarea`
     are merged into their most similar neighbour (`minsize=minarea`);
   - from 0.2 on it starts from the segments of the previous threshold
     (`seeds`), so segments only grow: the nine segmentations are nested, from
     fine (0.1) to coarse (0.9).
6. **Clip (optional).** With `CLIP_TO_PA = True` a mask of the polygons of the
   ID is set while copying the segments, so only the pixels inside them are
   kept.
7. **Merging of small segments.** Region growing leaves small segments, above
   all fragments isolated by NoData pixels. On the copy of the segments of
   each threshold (the next threshold still starts from the unmerged
   segments), `merge_small_segments()` works in memory with NumPy and SciPy:
   1. for every segment with fewer than `minarea` pixels, it looks at the
      pixels within `SMALL_SEGM_RADIUS` pixels (Euclidean distance between
      pixel centres) around it, keeps those of larger segments (or of the same
      size and a larger number, so two segments never swap) and joins the most
      frequent of them;
   2. it applies all the joins (following chains: if `a` joins `b` and `b`
      joins `c`, `a` ends in `c`) and repeats until nothing changes, so groups
      of nearby fragments end up in one segment;
   3. the small segments still left (no larger segment within the radius)
      join the segment with `minarea` pixels or more that is nearest to any of
      their pixels, at any distance.

   No segment smaller than `minarea` is left, and a segment can be made of
   several close patches.
8. **Vectors and IDs.** `r.to.vect -v` turns the segments into polygons, and
   each segment gets as `segm_id` the text `<area ID><k><segment number with 5
   digits>` (`1600001` is area 1, `k = 6`, segment 1), which is unique between
   areas and thresholds and the same on every run. The segmentation is
   exported as `shp/park_segm_<id>_<k>.shp`.
9. **Masks.** For every segment, the region is set to its bounding box
   (aligned with the grid of the first variable), the polygon is rasterised
   (1 inside, 0 outside) and saved as
   `tiffs/pa_<segm_id>.tif`. Its `segm_id` is written to
   `csv/park_<id>_<k>.csv` and `k` to `csv/ecoregs<k>.csv` (the lists read by
   the next step).

## A4. Statistics of the segments

`get_mean_median_var.py` chooses the statistic (`STAT_AGG`) and calls
`ehab_segm_core.py`, which, for every ID of `csv/segm_done.csv` and every
threshold `k`, reads the segments of `csv/park_<id>_<k>.csv`. For each
segment `s`:

1. reads its mask `tiffs/pa_<segm_id>.tif` and, for every variable of
   `ENV_VARS`, the window of `../inVars/<file>` under it (the offset, a whole
   number of pixels because the mask is on the grid of the variables, is
   computed from the origins of both rasters and `RESOLUTION`), keeping the
   `n_s` pixels inside the segment;
2. turns the NoData values into gaps and fills them by linear interpolation
   between the pixels before and after them (in row order). A variable without
   any data in the segment is written as `None`;
3. computes, in double precision and without rounding, the statistic (mean or
   median) `m_s`, the population variance `σ²_s` and `σ²_s · n_s`.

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
but are heterogeneous inside. `moranvar.py` measures both for the nine
segmentations of every ID and chooses one with `THRESHOLD_METHOD`.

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
Where `MI_k - VAR_k` changes sign between two consecutive thresholds `a` and
`b`, the crossing is interpolated linearly:

```math
x = a + \frac{VAR_a - MI_a}{(MI_b - MI_a) - (VAR_b - VAR_a)}\,(b - a)
```

and, from the first crossing `x_1`, the threshold index is

```math
k^* = \mathrm{round}(x_1) - 1 \quad (\texttt{'crossing'}), \qquad
k^* = \mathrm{round}(x_1) \quad (\texttt{'crossing\_first'})
```

(0.5 if the curves do not cross). Use it to reproduce results of earlier
versions. Two properties make it less reliable than the others: the crossing
is where `MI_k + (1 - VAR_k) = 1`, not where that sum (the Global Score) is
lowest; and, since `VAR` is 1 at the lowest threshold tested and 0 at the
highest, the curves almost always cross near the end, so the threshold
chosen tends to follow the highest threshold tested (in Guajares it chose 0.7
when testing 0.1 to 0.9, 0.6 with 0.1 to 0.8 and 0.5 with 0.1 to 0.7).

**A number (e.g. `0.5`): a fixed threshold**, to impose one or to compare
scenarios with the same threshold.

With all the methods the evaluated threshold closest to the result is used,
and ties go to the lowest threshold. `csv/<id>_threshold.csv` keeps the
scores of every threshold and the one chosen (copied to
`<id>_optim_thresholds.csv` with the results).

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
     no limit on the number of HFTs;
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
| `csv/park_<id>_<k>.csv` | segmentation | `segm_id` of every segment of threshold `k`. |
| `csv/ecoregs<k>.csv` | segmentation | `k` once per segment: list of thresholds read by the statistics step. |
| `shp/park_segm_<id>_<k>.shp` | segmentation | Segments of threshold `k` (`cat`, `cat_pa`, `segm_id`). |
| `tiffs/pa_<segm_id>.tif` | segmentation | Mask of every segment (1 inside, 0 outside). |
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

- The nine thresholds (0.1 to 0.9), the three principal components (with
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
- Murtagh, F., & Legendre, P. (2014). Ward's hierarchical agglomerative
  clustering method: which algorithms implement Ward's criterion? *Journal of
  Classification*, 31, 274-295.
- Rousseeuw, P. J. (1987). Silhouettes: a graphical aid to the
  interpretation and validation of cluster analysis. *Journal of
  Computational and Applied Mathematics*, 20, 53-65.
  https://doi.org/10.1016/0377-0427(87)90125-7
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
