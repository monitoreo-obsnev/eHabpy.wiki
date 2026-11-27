The examples below come from the Guajares dataset (one study area, ID 1, a
burned area of 2022, with 7 variables at 10 m: maximum and minimum NDVI, NDWI,
slope, mean annual temperature, annual precipitation and TWI), run with
`PA_BUFFER = 5000` (5 km), `SMALL_SEGM_RADIUS = 10`, `SIMIL = 3` and
`STAT_AGG = 'mean'`, with the original methods to choose the threshold and to
classify the segments (`THRESHOLD_METHOD = 'crossing'`, `CLASS_METHOD =
'ward'`). The figures are those of that run (of the cut `p50` unless said
otherwise), reduced in size. The paths
below are relative to the folder of the scenario,
`results/<STUDY_AREA>/<SCENARIO>`.

## Data of the plots

Every plot comes with a table of the data it draws, with the same name and the extension `.csv` (e.g.
`p25/heatmap_1_7_p25_optim_hft_profiles.png` and `.csv`), so that the values can be reused or the plot drawn again
with other tools. Like the other tables of eHabitat+, they are separated by spaces, with a header, `NA` for missing
values and 6 significant digits; colours (`"#RRGGBB"`) are quoted. They read with `read.table(f, header = TRUE)` in R
and `pandas.read_csv(f, sep = ' ')` in Python. Read the column `segm_id` as text: R holds IDs above 2,147,483,647 (10
digits, e.g. with a `SEGM_THRESHOLDS` other than the default one) as decimal numbers, which it may write in scientific
notation and rounds above 15 digits (long area IDs), and pandas rounds them when the column has missing values (the
merge rows of `hclust_*_segms_mean.csv`), e.g.
`read.table(f, header = TRUE, colClasses = c(segm_id = 'character'))` and
`pandas.read_csv(f, sep = ' ', dtype = {'segm_id': str})`.

| Plot | Its `.csv` |
|---|---|
| `<id>_moran_var_mean.png` | Per threshold: its index `k` (`threshold`, the position on the x axis) and value (`threshold_value`, the labels of the axis), segments, Moran's I and variance (relative and rescaled), score of `THRESHOLD_METHOD`, the rescaled score drawn, the selected threshold and the crossing point (methods `crossing`, as a position `k`). |
| `r2_<id>_hfts.png` | R² and silhouette (not drawn) by threshold and number of HFTs, with the curve of the selected threshold, its bend and the cuts drawn on it. |
| `cor_<id>_vars.png` | The correlation matrix (the plot draws its lower triangle). |
| `hft_tree_<id>_<k>.png` | HFT of each cut for every HFT of `p10`, with area, colour, position, R² and silhouette of each cut, and the suggested cut. |
| `map_<id>_<k>_<cut>_segms_hclust.png` | One row per segment: `segm_id`, HFT, area (ha), colour and centroid (the polygons are the shapefile `park_segm_..._class.shp` of the same folder; the outline of the study area is the file of `pa/`). |
| `radarplot_<id>_<k>_<cut>_segms_mean.png` | HFT × variable: the value of the HFT (mean of the `STAT_AGG` of its segments) and the relative value 0-1 drawn, with the position of its axis. |
| `boxplot_<id>_<k>_<cut>_hft_pixels.png` | HFT × variable: number of pixels, whiskers, quartiles, median and number of outliers (not the pixels themselves, which are the rasters of `inVars` under the HFT map), with the area of each HFT. |
| `heatmap_<id>_<k>_<cut>_hft_profiles.png` | HFT × variable: median, its standardised value (the colour), and the eta² of each variable, in the order of the rows and columns. |
| `pca_biplot_<id>_<k>_<cut>_hft.png` | Variance of each axis; the HFT centroids with their ellipses (semi-axes and angle); the arrows of the variables as drawn and their loadings. |
| `hclust_<id>_<k>_<cut>_segms_mean.png` | The dendrogram: its merges (R convention of `hclust`: negative numbers are segments) with their heights, and every leaf in the order of the plot with its segment and HFT. |
| `silhouette_<id>_<k>_<cut>_segms.png` | One row per segment, from top to bottom: `segm_id`, HFT, colour, area (ha), silhouette width, `neighbour` (the other HFT whose segments are closest on average), its bar (`ymin`, `ymax`, in ha from the top) and `label_y` (the label of its HFT), and the mean silhouette width of its HFT (`hft_silhouette`) and of all the segments (`mean_silhouette`). |
| `sim_maps_<id>.png`, `sim_metrics_<id>.png` | See [Similarity in the ecoregion](#similarity-in-the-ecoregion-hri_resultscsv) below. |

## Where the results are

```
results/<STUDY_AREA>/<SCENARIO>/
├── processing_metadata.txt              options used for the run (and the axes of the PCA of the segmentation)
├── pca_axes_<id>.csv                    axes of the PCA of the segmentation: % of the variance, used or not
├── overall_optim_thresholds.csv         selected threshold of every ID
├── segm_thresholds.csv                  value of every threshold index k (SEGM_THRESHOLDS)
├── <id>_moran_var_mean.png              threshold selection plot (every .png has its .csv)
├── <id>_optim_thresholds.csv            Moran's I, variance and score of every threshold
├── r2_<id>_hfts.png                     variance explained by the HFTs, by number of HFTs
├── r2_<id>_hfts.csv                     its values, for every threshold and number of HFTs
├── r2_<id>_cuts.csv                     variance explained and silhouette of the HFTs of each cut
├── cor_<id>_vars.png                    correlation between the variables
├── cor_<id>_vars.csv                    its values
├── hft_tree_<id>_<k>.png                tree of the HFTs of the five cuts (SIMIL = 3)
├── hft_tree_<id>_<k>.csv                HFT of every cut that contains each HFT of p10
├── hft_means_<area>_<scenario>_<id>_<k>.csv   every HFT of every cut: area, silhouette and mean of each variable
├── hft_stats_<area>_<scenario>_<id>_<k>.csv   every HFT of every cut and variable: statistics of its pixels
└── p10/ p25/ p50/ p75/ p90/             one folder per cut of the tree (SIMIL = 3; otherwise
    │                                    these files are directly in <SCENARIO>/;
    │                                    <cut>_optim in the file names of the suggested cut)
    ├── park_segm_<id>_<k>_<cut>_class.shp    HFT polygons (with .dbf, .shx, .prj), split into the subclasses
    │                                          with HFT_SUBCLASSES; _class_fields.csv: what each field is
    ├── map_<id>_<k>_<cut>_segms_hclust.png   HFT map
    ├── hclust_<id>_<k>_<cut>_segms_mean.png  classification tree
    ├── silhouette_<id>_<k>_<cut>_segms.png   silhouette of the segments by HFT
    ├── radarplot_<id>_<k>_<cut>_segms_mean.png  relative profile of the HFTs
    ├── boxplot_<id>_<k>_<cut>_hft_pixels.png    pixel values of each variable by HFT
    ├── heatmap_<id>_<k>_<cut>_hft_profiles.png  median of each variable by HFT
    ├── pca_biplot_<id>_<k>_<cut>_hft.png        PCA of the pixels with the HFTs
    ├── hft_subclasses_<id>_<k>_<cut>.tif        subclasses of the pixels of the HFTs (HFT_SUBCLASSES)
    ├── hft_subclasses_<area>_<scenario>_<id>_<k>_<cut>.csv  their area and mean of each variable
    ├── map_<id>_<k>_<cut>_subclasses.png        their map
    ├── subclass_colours_<id>_<k>_<cut>.csv      their colours (code colour), for their similarity
    └── similarity_<pixel size>m/                similarity.py: one folder per pixel size
        ├── sim_<id>_hft<h>.tif                  similarity map of every HFT in the ecoregion
        ├── similar_<id>_hft<h>.tif              its similar areas
        ├── hri_results.csv                      landscape metrics of every HFT
        ├── thdi_res.csv                         indices of every study area (thdi.R)
        ├── sim_maps_<id>.png, sim_metrics_<id>.png  plots (similarity_plots.R), each with its .csv
        └── similarity_metadata.txt, similarity_run.json  options and inputs of the run
```

Next to it, `results/<STUDY_AREA>` holds the folders of the other scenarios
and `<SCENARIO>_previous`, with the run of the scenario before the last one.

In the file names `<id>` is the area ID, `<k>` the index of the selected
threshold, its position in `SEGM_THRESHOLDS` (`6` is threshold 0.6 with the
default nine of 0.1 to 0.9; the value of every `k` is in `segm_thresholds.csv`
of the same folder) and `<cut>` the cut of the tree (`p10`,
`p25`, `p50`, `p75` or `p90`; only with `SIMIL = 3`), followed by `_optim` in
the suggested cut (e.g. `map_1_5_p25_optim_segms_hclust.png` and
`park_segm_1_5_p25_optim_class.shp`). All the figures have the same title
(study area) and subtitle (ID, threshold, cut and number of HFTs), and all
use the same colour for each HFT.

**HFT numbers and colours.** The HFT numbers are labels with no meaning of
their own, and the same number in two cuts is usually a different HFT. With
`SIMIL = 3` the **colours** are what links the cuts (and
[`hft_tree_<id>_<k>.png`](#tree-of-the-hfts-of-the-cuts-hft_tree_id_kpng)
draws the links): every HFT of the
broadest cut (`p90`) gets a part of the colour circle (a family of hues), and
the HFTs of the finer cuts inside it share out that part, so they have hues
of the same family; neighbouring HFTs of a family also alternate between a
darker and a lighter colour. An HFT that does not change from one cut to the
next keeps its colour. In the example, the HFT of `p90` coloured blue covers
the cool hues (teal, blue, violet and pink), and the olive one the warm hues
(ochres, browns and greens), in all the cuts. All the legends follow the
order of the tree, so the HFTs of a family are together. Up to about 10 HFTs
the neighbouring colours of the legend can be told apart also with colour
blindness; with many more HFTs (e.g. `p10`) some neighbours look alike, and
the number of the HFT of every polygon is in its shapefile. The example maps
below come from a run with the original methods, only the cuts `p25`, `p50`
and `p75` and the previous colours (shades of the Set1 colours): `p75` has 3
HFTs (red, blue and green); `p50` splits the red one into four shades of red
and keeps the green and the blue ones (6 HFTs), and `p25` has 17 HFTs.

<p>
<img src="images/map_p75.png" width="32%" alt="HFT map of the cut p75 (3 HFTs)">
<img src="images/map_p50.png" width="32%" alt="HFT map of the cut p50 (6 HFTs)">
<img src="images/map_p25.png" width="32%" alt="HFT map of the cut p25 (17 HFTs)">
</p>

*HFT maps of the cuts `p75`, `p50` and `p25` (from broad to detailed): the
shades of each colour are the HFTs of the finer cuts inside an HFT of `p75`.*

## Threshold selection plot (`<id>_moran_var_mean.png`)

<img src="images/threshold_selection.png" width="460" alt="Rescaled Moran's I, variance and score of the F method for the nine thresholds, with the threshold 0.5 selected">

*This figure and the next one come from a run with `PA_BUFFER = 500` and the
default options (`THRESHOLD_METHOD = 'f'`, `CLASS_METHOD = 'ward_area'`); the
other figures of this section, from the run with `PA_BUFFER = 5000` and the
original methods (threshold 0.6).*

- **x axis**: the thresholds tested (`SEGM_THRESHOLDS`, by default 0.1 to
  0.9), one per index `k`, equally spaced and labelled with their value (its
  `.csv` has the index `k` in `threshold`; `segm_thresholds.csv` has the value
  of every `k`).
- **Black (M.I)**: Moran's I of the segment means, rescaled to 0-1 over the
  thresholds and averaged over the variables. High values: neighbouring
  segments are alike (the area is split more than needed).
- **Green (Var)**: area-weighted variance inside the segments, rescaled to 0-1
  and inverted, averaged over the variables. 1: the most homogeneous segments
  (lowest threshold), 0: the most heterogeneous ones (highest threshold).
- **Blue (Score)**: the score of `THRESHOLD_METHOD` for each threshold,
  rescaled so that the best one is 1 (not drawn with `'crossing'` or a fixed
  threshold).
- **Red points** (only with `'crossing'` and `'crossing_first'`): crossings of
  the black and green curves.
- **Dashed line**: the selected threshold. The subtitle names the method.

Low thresholds give many small, homogeneous segments (green near 1) that are
similar to their neighbours (black high). As the threshold grows, the segments
merge and become more heterogeneous (green goes down), while neighbouring
segments become more different (black goes down) until they are so large
that Moran's I grows again. The methods look for the best balance between
both (see [A5](How-the-HFT-model-works#a5-optimal-segmentation-threshold)). In the example, `'f'`
selects 0.5 (144 segments): Moran's I has dropped to almost its lowest value
and the segments are still fairly homogeneous. At 0.9 (39 segments) Moran's I rises again, partly
because 23 of the segments have no neighbour (`MORAN_NEIGHBOURS`).

Check that the blue curve has a clear maximum. When two thresholds score
almost the same (0.4 and 0.5 here), either is defensible: compare them in the
next figure and look at their segmentations (`shp/park_segm_<id>_<k>.shp`) in
QGIS. To use another threshold, change `THRESHOLD_METHOD` (e.g. to `0.4`)
and run `python3 run_hft.py`.

## Threshold tables (`<id>_optim_thresholds.csv`, `overall_optim_thresholds.csv`)

- `<id>_optim_thresholds.csv` (a copy of `csv/<id>_threshold.csv`): one row
  per threshold with `threshold` (index `k`, the position of the threshold in
  `SEGM_THRESHOLDS`; its value is in `segm_thresholds.csv`, and the desktop app
  shows it next to `k`), `segments`, `isolated`
  (segments without neighbours for Moran's I), `moran` (mean of `|I|` over
  the variables), `var_rel` (variance inside the segments over the total
  variance of the pixels, mean over the variables), `moran_norm` and
  `var_norm` (the black and green curves), `score` (score of the method; `NA`
  with `'crossing'` or a fixed threshold) and `selected` (1 for the threshold
  used).
- `overall_optim_thresholds.csv`: one row per ID with the value of the
  threshold used (e.g. `1 0.5`). The HFTs are the segments of this threshold.
- `segm_thresholds.csv`: `k value`, the value of every threshold index `k` of
  the file names and tables (a copy of `csv/segm_thresholds.csv`).

## Correlation between the variables (`cor_<id>_vars.png`)

<img src="images/cor_vars.png" width="560" alt="Lower triangle of the correlations between the seven variables, with the three vegetation indices strongly correlated">

The Pearson correlation `r` between every pair of variables, in the pixels of
the segments of the selected threshold and in the order of `ENV_VARS`: red
for positive, blue for negative, and in bold when `|r| >= 0.7`.

Look at it before reading the HFTs. The classification gives every variable
the same weight (in units of its standard deviation), so variables that are
strongly correlated repeat the same gradient, which then counts more than
once. In the example the three vegetation indices (NDVImax, NDVImin and NDWI,
`r` = 0.73 to 0.88) make vegetation count about three times, and temperature
and precipitation (`r` = -0.65) partly repeat the climate gradient. If that is
not wanted, leave out the variables that repeat another one, or keep one per
group, and compare the HFTs with those of all the variables (e.g. in a
subfolder of `inVars` with `INVARS_FOLDER`). `cor_<id>_vars.csv` has the
whole matrix.

## Variance explained by the HFTs (`r2_<id>_hfts.png`)

<img src="images/r2_hfts.png" width="640" alt="R2 of the HFTs against their number for the nine thresholds, with the cuts p10 to p90 of the threshold 0.5">

How much of the variation of the variables in the area the HFTs capture. For
each variable, R² is the part of the variance of its pixel values that lies
between the HFTs (the eta² of an analysis of variance with the HFT as factor,
the same eta2 as in the heatmap); the figure shows its mean over the
variables. 0: the HFTs do not differ at all; 1: every HFT is uniform.

- **Each line is a threshold**: its segments classified into 2, 3, ... HFTs
  with `CLASS_METHOD` (as in [A6](How-the-HFT-model-works#a6-classification-of-the-segments-into-hfts)).
  Light blue: fine thresholds; dark blue: coarse ones; thick orange: the
  selected threshold.
- **Orange points**: the HFTs of the cuts of the selected threshold (`p10`,
  `p25`, `p50`, `p75` and `p90` with `SIMIL = 3`), with their number and R².
- **Legend**: number of segments of each threshold and R² of the segments
  themselves, the most the HFTs of that threshold could reach.
- **Dashed line**: the bend of the selected curve, and **(suggested)** next to
  the cut whose number of HFTs is closest to it.

R² always grows with the number of HFTs, so compare the thresholds at the
same number of HFTs (vertically). A curve below the others means that the
segments of that threshold mix different conditions and give worse HFTs. In
the example the thresholds 0.1 to 0.5 give about the same R² up to about 8
HFTs, the finest ones gain a little with more HFTs, and 0.6 to 0.9 give
clearly less.

**Suggested cut.** Along the selected curve, the number of HFTs where it bends
is the one beyond which each additional HFT adds little explained variance:
fewer HFTs lose much information, more HFTs make the classification more
complex for little gain. It is found with the Kneedle method (Satopää et al.,
2011) on the curve from 2 to 30 HFTs, as the point furthest above the straight
line between its ends once both axes are rescaled to 0-1:

```math
k^{*} = \arg\max_k \left( \frac{R^2_k - R^2_{2}}{R^2_{30} - R^2_{2}} - \frac{k - 2}{30 - 2} \right)
```

and the suggested cut is the one whose number of HFTs is closest to `k*` (in
logarithmic scale; with a tie, the one with fewer HFTs). Its files carry
`_optim` after the name of the cut (e.g. `p25/map_1_5_p25_optim_segms_hclust.png`),
the subtitle of its figures says "suggested", and it is printed, added to
`processing_metadata.txt` and marked in `r2_<id>_cuts.csv` (`suggested`).
In the example the curve bends at 9 HFTs and `p25` (9 HFTs) is suggested: it
keeps 75 % of the variance explained by the segments, against 51 % for `p50`
(3 HFTs) and 91 % for `p10` (29 HFTs). It is a suggestion: if you need broader
or more detailed HFTs, use another cut.

The values are modest (0.38 for the 9 HFTs of `p25`) because some variables
vary mostly between neighbouring pixels: in `r2_<id>_cuts.csv` the R² of
`p25` is 0.75 and 0.74 for temperature and precipitation, 0.28 to 0.38 for
the vegetation and water indices, and 0.11 and 0.02 for slope and TWI.

- `r2_<id>_hfts.csv`: one row per threshold and number of HFTs, with
  `threshold`, `segments`, `r2_segments`, `hfts`, `r2` (mean), `silhouette`
  (the mean [silhouette width](#silhouette-of-the-hfts-silhouette_id_k_cut_segmspng) of the same HFTs) and the R² of
  every variable, then what the plot marks: `selected`, `bend`, `cut`, `cut_r2`, `cut_silhouette` and
  `suggested`.
- `r2_<id>_cuts.csv`: one row per cut of the selected threshold, with `cut`,
  `hfts`, `r2`, `r2_share` (its R² over the R² of the segments: the part of
  the information of the segments that the HFTs keep), `silhouette` (the mean
  [silhouette width](#silhouette-of-the-hfts-silhouette_id_k_cut_segmspng) of the segments), `suggested` (1 for the
  suggested cut) and the R² of every variable.

They are computed from the pixel values of `../inVars` (skipped if the files
are not there), so they are exact with `STAT_AGG = 'mean'` and `'median'`
(see [A7](How-the-HFT-model-works#a7-how-the-figures-are-computed)).

## Silhouette of the HFTs (`silhouette_<id>_<k>_<cut>_segms.png`)

<img src="images/silhouette_p25.png" width="640" alt="Silhouette widths of the 97 segments in the 8 HFTs of the cut p25, mean 0.27">

How well each segment fits its HFT. The silhouette width of a segment (Rousseeuw, 1987) compares `a`, its mean
distance to the other segments of its HFT, with `b`, its mean distance to the segments of the closest other HFT (its
*neighbour*):

```math
s = \frac{b - a}{\max(a, b)}
```

from -1 to 1. Near 1, the segment is much closer to its own HFT than to any other; near 0, it lies between two HFTs;
negative, it is on average closer to the segments of its neighbour than to those of its own HFT. A segment alone in
its HFT gets 0. The distances are Euclidean between the standardised statistics of the segments (`z` of
[A6](How-the-HFT-model-works#a6-classification-of-the-segments-into-hfts): the mean of each variable in the segment,
or its median with `STAT_AGG = 'median'`, divided by the standard deviation of the pixels, with the values clipped by
`CLIP_PERCENTILE` when it is above 0). They are the same with every `CLASS_METHOD`, also `'ward'`, so that the methods
can be compared. The mean silhouette width of a cut, and that of each HFT, weights each segment by its area.

- **Bars**: one per segment, from 0 to its width and as thick as its area, so the dashed line (the mean of the cut)
  is the visual mean of the bars. The HFTs go from top to bottom in the order of the legends, with their colours of
  the maps; within an HFT, from the widest segment to the narrowest.
- **Labels**: each HFT with its mean width and its number of segments.

The figure is the cut `p25` of the Guajares data run with `CLASS_METHOD = 'ward_area'` (threshold 0.7, 97 segments),
not with the options of the other figures of this page.

- **Which HFTs are distinct**: an HFT with a low mean width (HFT 2, 0.19, in the example) overlaps others, and its
  segments with negative widths are closer to the segments of another HFT: the column `neighbour` of the `.csv` says
  which one, and the field `silhouette` of the shapefile maps them.
- **How distinct they are**: Kaufman and Rousseeuw (1990) read a mean width above 0.70 as a strong structure, 0.51 to
  0.70 as a reasonable one, 0.26 to 0.50 as weak and 0.25 or less as no substantial structure. Environmental
  gradients are continuous, so the HFTs are a partition of a continuum and their widths are usually low (0.27 for
  `p25` in the example, about 0.2 in the [test of the methods](How-the-HFT-model-works#test-with-the-guajares-data-1)):
  that does not make them wrong, but they are not natural, discrete groups.
- **It does not choose the cut**: the silhouette usually falls as the number of HFTs grows (0.34 with the 2 HFTs of
  `p50` in the example) and does not measure how much of the variation the HFTs capture. Compare it between cuts,
  thresholds or methods with the same number of HFTs (`r2_<id>_hfts.csv` has it for every threshold and number of
  HFTs), next to the R².
- **What it leaves out**: it is computed on the statistics of the segments, not on their pixels, so it ignores the
  spread of the pixels within the segments (see the boxplots); and, as in the classification, every variable weighs
  the same, so variables that repeat the same gradient (`cor_<id>_vars.png`) count more than once.

The silhouette is also in:

- `r2_<id>_cuts.csv`: `silhouette`, the mean of each cut; `r2_<id>_hfts.csv`: `silhouette` for every threshold and
  number of HFTs, and `cut_silhouette` in the rows of the cuts; the labels of the cuts in `r2_<id>_hfts.png` and
  `hft_tree_<id>_<k>.png`; and `processing_metadata.txt`, for the suggested cut.
- `hft_means_<id>_<k>.csv`: `silhouette`, the mean of each HFT.
- `park_segm_<id>_<k>_<cut>_class.shp`: the field `silhouette`, the width of each segment.
- The `.csv` of the plot: every segment with its width and neighbour.

## Run metadata (`processing_metadata.txt`)

Date, study area, IDs processed, the thresholds of the segmentation (`k:
value`), every option of `config.py`, the option
`upper` of `moranvar_plots.R` and, at the end, the suggested cut of every ID, with its R² and silhouette.
Keep it with the results to know how they were produced.

## Classification tree (`hclust_<id>_<k>_<cut>_segms_mean.png`)

<img src="images/hclust_p50.png" width="420" alt="Ward dendrogram of the 104 segments with the 6 HFTs of the cut p50">

The dendrogram of the Ward classification of the segments of the selected
threshold (`CLASS_METHOD`, named under the plot). Each leaf is a segment
(numbered by its row in `csv/park_<id>_hri_results<k>.csv`), and the height
at which two branches join measures how different they are; with
`'ward_area'` it grows with the size of the groups, so the last joins are
much higher. The red boxes are the HFTs of this cut (with
`'ward_area_kmeans'`, before some segments move to the HFT of nearest mean).
With `SIMIL = 3` the tree is the same in the five folders and only the boxes
change: `p90` cuts it near the top (few broad HFTs), `p10` near the bottom
(many detailed HFTs).

The number under the plot is the **cophenetic correlation** between the
distances of the tree and the original distances between segments (their
Euclidean distances in the variables used to classify them): the closer
to 1, the better the tree keeps them. Ward trees usually give moderate values
(0.49 in the example), since they favour compact groups over keeping every
distance.

Use it to choose the cut: long branches just above a cut mean clearly
separated HFTs; HFTs that join just above the cut are similar and could be
taken together.

## Tree of the HFTs of the cuts (`hft_tree_<id>_<k>.png`)

<img src="images/hft_tree.png" width="720" alt="Tree of the HFTs of the cuts p90 to p10: 2, 2, 3, 9 and 29 HFTs joined by the area they share">

With `SIMIL = 3`, the HFTs of the five cuts in one figure, from the broadest
(`p90`, top) to the most detailed (`p10`, bottom), to see which HFTs of a cut
belong to the same HFT in the broader cuts and into which HFTs each one
splits in the more detailed ones. Each circle is an HFT, with its number and
colour in the maps of its cut and a size that grows with its area; each line
joins an HFT with the HFTs of the next cut that share segments with it,
wider the more area they share. The HFTs of `p10` are in the order of the
dendrogram, and every other HFT is centred over those it splits into. On the
left, the number of HFTs, the R² and the [silhouette](#silhouette-of-the-hfts-silhouette_id_k_cut_segmspng) of each cut; the suggested cut is shaded
in orange.

A vertical line means that the HFT does not change from one cut to the next.
To know how alike two HFTs are, follow their lines up to the first cut where
they join: the higher, the more different they are. In the example `p90` and
`p75` have the same 2 HFTs; `p50` splits HFT 1 into HFTs 2 and 1 and keeps
HFT 2 as HFT 3; in the suggested cut `p25`, HFTs 5 and 2 come from HFT 2 of
`p50`, so they are closer to each other than to HFT 3, which only joins them
in `p75`, and closer still than to HFTs 4, 9, 8 and 7, which are apart even
in `p90`.

With `CLASS_METHOD = 'ward_area_kmeans'` the cuts are not exactly nested: an
HFT can take segments from several HFTs of the cut above, and the opacity of
each line is the part of the area of the lower HFT that comes from the upper
one (legend on the right).

`hft_tree_<id>_<k>.csv` has one row per HFT of `p10`, in the order of the
tree, with the HFT that contains it in every cut (columns `p90` to `p10`), its
number of `segments`, its area (`ha`) and its share of the area (`pct`); with
`'ward_area_kmeans'`, one row per combination of HFTs of the cuts. Use it as
a key to go from the detailed HFTs to the broader ones, e.g. to group in QGIS
the HFTs (`hft`) of `park_segm_<id>_<k>_p10_class.shp` into those of
`p25`. A cut with a single HFT is drawn as one grey circle.

## HFT map (`map_<id>_<k>_<cut>_segms_hclust.png`)

![HFT map of the cut p50](images/map_p50.png)

The segments coloured by HFT, with the outline of the study area in black and
the borders of the segments in thin grey. White areas inside the map are
pixels without data in the first variable (e.g. water, urban areas, crops), or
outside the variables. The map covers the bounding box of the ID grown by
`PA_BUFFER`. A segment can be made of several close patches (fragments
merged with `SMALL_SEGM_RADIUS`).

## HFT polygons (`park_segm_<id>_<k>_<cut>_class.shp`)

The same map as a shapefile, in the CRS of the variables, with one feature per
segment and these fields (what each one is, also in
`park_segm_<id>_<k>_<cut>_class_fields.csv`, next to it):

| Field | Content |
|---|---|
| `segm_id` | Segment ID (text): area ID, threshold index and a 5-digit segment number (`1600001`: area 1, threshold 0.6, segment 1); with a `SEGM_THRESHOLDS` other than the nine of 0.1 to 0.9, a 2-digit threshold index and a 7-digit segment number (`1030000001`: area 1, third threshold, segment 1). |
| `segm_cat` | Segment number in the segmentation (`cat` of `shp/park_segm_<id>_<k>.shp`). |
| `area_id` | Area ID (`palist.csv`). |
| `hft` | HFT of the segment in this cut. |
| `subclass`, `sub_code` | Only with `HFT_SUBCLASSES = True` (below). |
| `area_ha` | Area of the polygon (ha). |
| `silhouette` | [Silhouette width](#silhouette-of-the-hfts-silhouette_id_k_cut_segmspng) of the segment in the HFTs of this cut (empty when every segment is its own HFT). |
| one field per variable | Relative profile of the HFT (the values of the radar plot, 0-1): the part of the name of the variable that differs from the others, without the number in front, cut to the 10 characters of the shapefile format (e.g. `NDVI_S2_p9`, `CLre_lates`, `slope_deg`). If two of them would be equal (or one would be empty or begin with a number), they are shortened as up to eHabpy 1.6.6 (e.g. `G_1_NDV`, or `V1_`, `V2_`... and the start of the part of the name that differs). |

Up to eHabpy 1.6.6 the fields were `hclst_m` (now `hft`), `cat` (`segm_cat`),
`cat_pa` and `wdpaid` (both `area_id`) and `label` (always empty); the app and
`similarity.py` read both.

**With the subclasses** (`HFT_SUBCLASSES = True`), every segment is split into
the [subclasses of its pixels](#subclasses-of-the-pixels-of-the-hfts-hft_subclasses_id_k_cuttif-map_id_k_cut_subclassespng):
one feature per segment and subclass, with all the fields of its segment and
`subclass`, its label `hft_<n>_sub_<y>` (the subclass `y` of the HFT `n`:
`hft_10_sub_4` is the `10.4` of the tables), and `sub_code`, its code
`100 × HFT + subclass` (`1004`), the value of the GeoTIFF. The pixels of a
segment in the same subclass are one feature even if they do not touch (a
multipart polygon); the pixels of a segment without data in any variable are
one more feature without subclass. The parts are the pixels of the GeoTIFF, so
the edges follow the pixels. Dissolve by `segm_id` gives the segments again,
and by `hft` the HFTs.

To use it in QGIS: *Symbology → Categorized* on `hft` (or on `subclass`). The area of each
HFT is in the legend of the boxplots and the rows of the heatmap (or with the
field calculator, `$area / 10000` for hectares, and *Statistics by
categories*). The shapefile can be used to stratify field sampling by HFT, to
report the habitat composition of the study area, or to compare the HFTs with
other maps (vegetation, land cover, fire severity, ...).

## Radar plot (`radarplot_<id>_<k>_<cut>_segms_mean.png`)

![Radar plot of the 6 HFTs of the cut p50](images/radar_p50.png)

One line per HFT and one axis per variable. The value of an HFT on an axis is
the mean of the segment means (or medians with `STAT_AGG = 'median'`) of its
segments, rescaled between the HFTs: **0 is the HFT with the lowest value of
that variable and 1 the HFT with the highest**. It shows at a glance which
variables set each HFT apart. In the example the green HFT (6) has the
highest NDVI and NDWI, the blue one (2) and HFT 4 the highest temperature,
and the dark red ones (3 and 1) the highest precipitation.

The scale is relative and is stretched from 0 to 1 even when the HFTs hardly
differ in a variable: in the example slope and TWI show a wide spread on the
radar but explain little of the differences between HFTs (eta2 of 0.03 and
0.01 in the heatmap). Check the boxplots or the heatmap before interpreting
an axis.

## Boxplots of the pixel values (`boxplot_<id>_<k>_<cut>_hft_pixels.png`)

![Boxplots of the pixel values of each variable by HFT](images/boxplot_p50.png)

One panel per variable, in its original units and with its own scale, and one
box per HFT made of all its pixels (read from `../inVars`): the line is the
median, the box goes from the first to the third quartile and the whiskers to
1.5 times the interquartile range (extreme pixels are not drawn). The legend
gives the area of each HFT in hectares and in % of the classified area.

Boxes that do not overlap mean that the variable separates those HFTs; boxes
at the same height mean that it does not. Use them to describe the HFTs in
real units: in the example HFTs 2 and 4 are the warmest (medians of 17.1 and
17.0 °C) and among the driest (521 and 529 mm), while slope varies much more
inside each HFT than between them.

## Heatmap of the HFT profiles (`heatmap_<id>_<k>_<cut>_hft_profiles.png`)

![Heatmap of the median of each variable by HFT](images/heatmap_p50.png)

A table with one row per HFT (in the order of the tree, with its colour and
area on the left) and one column per variable:

- **the number** in each cell is the median of the pixels of the HFT, in the
  original units of the variable;
- **the colour** is how far that median is from the mean of the classified
  area, in standard deviations: `z = (median - mean) / sd`. Red: above the
  mean, blue: below, white: close to it;
- **eta2**, under each variable name, is the share of the variance of the
  variable (over all the pixels) explained by the HFTs, from 0 (the HFTs do
  not differ in it) to 1 (all of its variation is between HFTs). The columns
  are ordered from the highest to the lowest eta2.

This is the best plot to **name the HFTs**: read each row from left to right,
keeping in mind that the variables on the left matter most. In the example
temperature (eta2 = 0.38) and the vegetation indices (0.18 to 0.25) separate
the HFTs, while slope (0.03) and TWI (0.01) hardly do; HFT 6 (16.4 % of the
area) is greener and wetter than the mean (NDVI max 0.78, NDWI 0.136) and HFT
4 (14.8 %) warmer and drier (17.0 °C, 529 mm).

## PCA biplot of the HFTs (`pca_biplot_<id>_<k>_<cut>_hft.png`)

![PCA biplot of the pixels with the HFT centroids](images/pca_biplot_p50.png)

A principal component analysis of the standardised pixel values of all the
classified pixels, in two panels: PC1-PC2 and PC1-PC3. The percentage of the
variance explained by each component is in the panel titles (39.0, 23.4 and
18.9 % in the example).

- **Circles**: the centroid of the pixels of each HFT, sized by its area.
- **Ellipses** (with 10 HFTs or fewer): the region that holds about half of
  the pixels of each HFT. Their overlap shows how much the HFTs mix at the
  pixel level; HFTs are made of segments, so some overlap is expected.
- **Arrows**: the variables. Their direction is that of the increase of the
  variable and their length its correlation with the components; arrows
  pointing the same way are correlated variables. An HFT lying in the
  direction of an arrow has high values of that variable. A long arrow means
  that the variable is well represented in that plane, not that it separates
  the HFTs: that is its eta2 in the heatmap.

In the example the three vegetation indices point together along PC1 (they
carry the same information), with the green HFT on their side, and
temperature points towards HFTs 4 and 2.

## Subclasses of the pixels of the HFTs (`hft_subclasses_<id>_<k>_<cut>.tif`, `map_<id>_<k>_<cut>_subclasses.png`)

Only with `HFT_SUBCLASSES = True` (see
[how they are made](How-the-HFT-model-works#subclasses-of-the-pixels-of-the-hfts-hft_subclasses)).
The HFTs are made of whole segments; the subclasses divide the **pixels** of
each HFT where they differ as much as the HFTs differ from each other, so they
show what changes inside the segments (e.g. a wet meadow that is only part of
a segment). How many there are follows from each cut: the finest cuts usually
get more subclasses than HFTs and those of the broadest ones are not divided
(in Guajares, 54 subclasses for the 28 HFTs of `p10`, 9 for the 6 of `p25`,
and one per HFT in `p50`, `p75` and `p90`).

- **`hft_subclasses_<id>_<k>_<cut>.tif`**: the subclass of every pixel, as the
  code `100 × HFT + subclass` (`2201` is the subclass `22.1`, the largest one
  of HFT 22), `0` outside the HFTs; on the grid of the variables, for a GIS.
- **`map_<id>_<k>_<cut>_subclasses.png`**: their map, each subclass in a shade
  of the colour of its HFT (from the darkest, the largest, to the lightest; an
  HFT that is not divided keeps its colour), with the area of each
  in the legend; its `.csv` has the subclass, its HFT, code, area, colour and
  the centroid of its pixels. The subclasses follow the pixels, so the map
  has more isolated pixels than that of the HFTs.
- **`hft_subclasses_<area>_<scenario>_<id>_<k>_<cut>.csv`**: one row per
  subclass with the columns of `hft_means_` (below): its HFT, code, colour,
  pixels, part of the area of its HFT (`pct_of_HFT`), the least reduction of
  the sum of squares that a division needed in this cut
  (`division_threshold`), its area and the mean of its pixels in each
  variable (after `area_pct`).
- **`park_segm_<id>_<k>_<cut>_class.shp`**: its segments split into the
  subclasses, with the fields `subclass` (`hft_22_sub_1`) and `sub_code`
  (`2201`) ([HFT polygons](#hft-polygons-park_segm_id_k_cut_classshp)), so
  that the subclasses can be used in a GIS as polygons and
  [compared with the ecoregion](Similarity-and-landscape-metrics#subclasses)
  instead of the HFTs.
- **`subclass_colours_<id>_<k>_<cut>.csv`**: the colour of every subclass
  (`code colour`), for the plots of their similarity.
- **`r2_<id>_cuts.csv`** gets two columns: `subclasses`, how many there are in
  each cut, and `r2_subclasses`, the part of the variance of the pixels they
  explain (compare it with `r2`, that of the HFTs).

In the desktop app, **Subclasses** above the map of the results shows them
under the edges of the HFTs (whose popup still works), with their legend.
The comparator of HFTs skips the tables of the subclasses.

## Tables of the HFTs, to compare study areas (`hft_means_<area>_<scenario>_<id>_<k>.csv`, `hft_stats_<area>_<scenario>_<id>_<k>.csv`)

Two tables in the folder of the scenario with the HFTs of **all the cuts** (with `SIMIL = 3`, also one pair per cut in the folder of the cut, with `_<cut>` and, for the suggested cut, `_optim` at the end of the name), made to join the HFTs of several study
areas (or scenarios) and compare them with multivariate statistics, e.g. an NMDS or a hierarchical tree of the HFTs of
all of them. Like the other tables, they are separated by spaces, with a header and `NA` for missing values.

- **`hft_means_<area>_<scenario>_<id>_<k>.csv`**: one row per HFT and cut, the matrix of HFTs × variables. The first columns identify
  the HFT and give its size: `label` (unique among areas: `<study area>/<scenario>/<id>/<cut>/HFT<n>`), `study_area`,
  `scenario`, `id`, `resolution` (pixel size of the variables, in m), `threshold`, `cut`, `suggested` (1 in the
  suggested cut), `hfts` (number of HFTs of the cut),
  `HFT`, `colour` (that of the maps), `segments`, `pixels`, `silhouette` (the mean [silhouette width](#silhouette-of-the-hfts-silhouette_id_k_cut_segmspng) of its segments, weighted by area), `area_ha` and `area_pct` (% of the classified area).
  **Every column after `area_pct` is a variable**, with the mean of the pixels of the HFT in its original units.
  The desktop app shows this table in *Results* (without the columns that are the same in every row).
- **`hft_stats_<area>_<scenario>_<id>_<k>.csv`**: one row per HFT, cut and variable, with the statistics of its pixels in the original
  units: `n` (pixels with data), `mean`, `sd`, `min`, `q1`, `median`, `q3` and `max` (the quartiles of the boxplots),
  besides `area_ha`, `variable` and `map` (the name of the variable in the other tables, with the folder of
  `INVARS_FOLDER`). Use it for the medians, or for distances between HFTs that take their spread into account.

For the tables of two areas to join, the HFTs must have been made with **the same variables** and **the same pixel
size**:

- The variables are named after **their files, without the folder** and the extension (`1_NDVI_S2_p95`, not
  `gee_guajares_1_NDVI_S2_p95`), so they match among areas whose variables have the same file names, as the
  downloads of `get_vars_gee.py` (or *Download from MonitorEO* in the app) with the same list of variables do.
  Variables with other names in each area are different columns.
- **The same pixel size** (`resolution`), and the same products (recipe of `get_vars_gee.py`). With another pixel
  the variables themselves change: the means of variables that average well (temperature, precipitation,
  reflectances) hardly do, but those that do not change: the slope of a coarser DEM is lower, the temporal
  percentiles of each pixel (e.g. NDVI p95) are not the means of those of finer pixels, and mixed pixels soften the
  extremes. The HFTs change too: the smallest segment is the square root of the number of pixels with data and
  `SMALL_SEGM_RADIUS` is in pixels, so with 3 times larger pixels the smallest segment covers about 3 times more
  land, and the HFTs gather the heterogeneity at another scale (fewer, more average HFTs). The spread of the pixels
  (`sd`, quartiles, `min`, `max` of `hft_stats`) is the most sensitive. Download the variables of every area at the
  same pixel (the coarsest one, if an area has only coarse data) and run the model again, as `similarity.py` does
  with the comparison areas. If that cannot be done, compare only the means of `hft_means`, leave out the variables
  that depend most on the pixel (slope, temporal percentiles) and measure the effect: run one area at both pixel
  sizes and see how far its HFTs move in the NMDS; if that is as far as the distance between the areas, the
  comparison cannot tell the landscape from the pixel. The example below warns when the pixel sizes differ.
- The values are in the original units of the variables: **standardize them after joining the tables** (over the HFTs
  of all the areas together), never in each area on its own, which would remove the differences between the areas.
- The HFT numbers are labels of each run: use `label` (or `study_area` and `HFT`) to tell the HFTs apart.
- Choose a comparable level of detail in each area, e.g. the suggested cut of each one (`suggested == 1`) or the
  cuts with a similar number of HFTs (`hfts`).
- The names of the variables may start with a digit: in R read the tables with `check.names = FALSE` (otherwise
  `1_NDVI_S2_p95` becomes `X1_NDVI_S2_p95`); in Python, `pandas.read_csv(f, sep = ' ')`.

The names carry the study area, the scenario, the ID, the threshold and the cut, so the tables of different runs can be put in
the same folder as they are. The **HFT comparator** of the desktop app (or `Rscript hft_compare.R` in `segm_optim`) does all this
with the tables of the folder `segm_optim/comparison`: the common table with a unique label for every HFT, the NMDS, the tree, the PCA,
the heatmap and the similarity between all the HFTs. An example in R with `vegan` (installed with eHabitat+), run from `segm_optim`, that joins the HFTs of the suggested
cut of every study area and scenario in `results`, keeps the variables that all of them have and draws an NMDS and a
hierarchical tree (Ward) of the Euclidean distances between them:

```r
library(vegan)
# The hft_means tables of the study areas to compare (here every one in results/, without the _previous runs)
files <- list.files('results', pattern = '^hft_means_.*\\.csv$', recursive = TRUE, full.names = TRUE)
files <- files[!grepl('_previous/', files)]
tabs <- lapply(files, read.table, header = TRUE, check.names = FALSE)
# The variables are the columns after area_pct: keep those of every table
vars <- Reduce(intersect, lapply(tabs, function(d) names(d)[-seq_len(match('area_pct', names(d)))]))
hfts <- do.call(rbind, lapply(tabs, function(d) d[, c('label', 'study_area', 'resolution', 'cut', 'suggested', 'HFT', 'area_ha', vars)]))
if (length(unique(hfts$resolution)) > 1)  # see above: compare HFTs made with the same pixel size
  warning('HFTs made with different pixel sizes (', paste(unique(hfts$resolution), collapse = ', '), ' m)')
hfts <- hfts[hfts$suggested %in% 1, ]   # e.g. the suggested cut of each area
x <- scale(hfts[, vars])                # standardized over the HFTs of all the areas together
rownames(x) <- hfts$label
# NMDS of the Euclidean distances between the HFTs, with the variables fitted as vectors
nmds <- metaMDS(dist(x), k = 2, trymax = 50)
fit <- envfit(nmds, as.data.frame(x))
area <- factor(hfts$study_area)
plot(nmds, type = 'n', main = sprintf('NMDS of the HFTs (stress %.2f)', nmds$stress))
points(nmds, col = as.integer(area), pch = 19)
text(nmds, labels = hfts$HFT, pos = 3, cex = 0.8)
plot(fit, col = 'grey30')
legend('topright', levels(area), col = seq_along(levels(area)), pch = 19)
# Hierarchical tree of the HFTs (Ward)
tree <- hclust(dist(x), method = 'ward.D2')
plot(tree, labels = paste(hfts$study_area, hfts$HFT), cex = 0.7)
```

HFTs of different areas that fall together in the NMDS, or join low in the tree, have similar means of the
variables. Other distances work on the same matrix, e.g. `vegdist(hfts[, vars], 'gower')`, which rescales each
variable to its range among all the HFTs.

## Putting it together

A practical order to read the results of one ID:

1. `<id>_moran_var_mean.png`: is the selected threshold sensible? Look at the
   segmentation of that threshold (`shp/park_segm_<id>_<k>.shp`) in QGIS.
2. `r2_<id>_hfts.png`: do the HFTs of the selected threshold capture as much
   of the variance as those of other thresholds with the same number of HFTs?
3. `hclust_...png`, `hft_tree_<id>_<k>.png` and the maps of the five cuts:
   which level of detail suits
   your purpose (`p90` and `p75` broad, `p50` intermediate, `p25` and `p10`
   detailed)? The suggested cut, the R² and the silhouette of each cut and where the curve
   bends help to decide.
4. For the chosen cut, the heatmap and the boxplots: name each HFT by the
   variables that set it apart (high eta2, colours far from white), keeping in
   mind which variables repeat the same gradient (`cor_<id>_vars.png`).
5. The PCA biplot: are the HFTs distinct, or do some of them
   overlap so much that they could be merged (a coarser cut)? The
   silhouette plot shows the same with the segments: an HFT with a low mean
   width, or with many negative bars, overlaps its neighbours.
6. Use `park_segm_<id>_<k>_<cut>_class.shp` for the maps and analyses that
   follow.
7. With the similarity of that cut (`similarity.py`, below): which HFTs have much similar land in their ecoregion
   (high `HSR`) and which are rare (low `HSR`, few small patches), and the THDI of the study area.
8. To compare the HFTs with those of other study areas made with the same variables, join their
   [`hft_means_<area>_<scenario>_<id>_<k>.csv`](#tables-of-the-hfts-to-compare-study-areas-hft_means_area_scenario_id_kcsv-hft_stats_area_scenario_id_kcsv).

## Similarity in the ecoregion (`hri_results.csv`)

`similarity.py` ([Similarity and landscape metrics](Similarity-and-landscape-metrics)) writes, in
`<cut>/similarity_<pixel size>m`, one row per HFT (separated by spaces, `NA` for missing values). The examples are
those of the Guajares variables of MonitorEO (`gee_guajares`: NDVI p95 and p5, LSWI, slope, temperature and
precipitation; 8 HFTs of the suggested cut p25, threshold 0.7) in their ecoregion, the Iberian sclerophyllous and
semi-deciduous forests (298,000 km²), with 100 m pixels. The pixels are those of the similarity grid (1 ha at
100 m).

| Column | Content |
|---|---|
| `ecoregion` | `ECO_ID` of the ecoregion the HFT is compared with (NA without the file of the ecoregions) |
| `wdpaid`, `wdpaid_hft`, `hft` | ID of the study area, `<ID>_<HFT>` and the number of the HFT |
| `AveHFTSim` (`MedianHFTSim`) | Threshold of the similar areas: mean (median) similarity of the HFT pixels with similarity above 0 |
| `NrSimPixEco` | Similar pixels in the ecoregion, outside the HFT |
| `NrPixHFT` | Pixels of the HFT on the similarity grid |
| `NrSimPixHFT` | Pixels of the HFT with a similarity at least as high as the threshold |
| `NrSimPixEco_NrPixHFT_ratio` | `NrSimPixEco / NrPixHFT` |
| `NrSimLcpPatEco` | Patches of similar pixels |
| `NrPixLargLcpPat_NrPixHFT_ratio` | Pixels of the largest patch / `NrPixHFT` |
| `HSR` | Habitat similarity ratio: pixels of the patches at least as large as the HFT / `NrPixHFT`, or the previous ratio if there is none |
| `NrSimLcpPatEqLargArea` | Patches at least as large as the HFT |
| `NrPixLargLcpPat` | Pixels of the largest patch |
| `Aggregation` | Mean size of the patches (pixels): `NrSimPixEco / NrSimLcpPatEco` |
| `HFTArea_ha` | Area of the HFT polygons (from the HFT map) |
| `SimAreaEco_km2`, `LargPatArea_km2` | Area of the similar pixels and of the largest patch |
| `PixelSize_m`, `NrVars` | Pixel of the similarity and variables of the distance (degrees of freedom of χ²) |
| `Covariance` | Covariance of the HFT: `mcd` (robust) or `classic` (`ECOSIM_COVARIANCE`, or too few pixels for the MCD) |
| `NrSimPixStudy` | Pixels of the HFTs of the study area with a similarity to the HFT at least as high as the threshold |
| `StudySim_pct` | % of the pixels of the HFTs of the study area similar to the HFT |
| `SelfFit_pct` | % of the similar pixels of the study area that are the HFT itself: the fit of its map in the study area |
| `PLAND`, `PD`, `LPI`, `AREA_MN`, `AREA_CV`, `ED`, `LSI`, `SHAPE_MN`, `GYRATE_MN`, `ENN_MN`, `AI`, `CLUMPY`, `COHESION`, `DIVISION`, `MESH`, `SPLIT`, `CPLAND` | The landscape metrics of FRAGSTATS of the similar areas, as landscapemetrics computes them ([Landscape metrics](Landscape-metrics#the-metrics)): the similar pixels as one class in the pixels compared (with data, in the ecoregion of the HFT) without the HFT itself, with the neighbours of the patches of the options and an edge depth of 1 pixel. Those relative to the landscape (PLAND, PD, LPI, MESH, DIVISION, SPLIT) are extreme with a whole ecoregion; AREA_MN, ENN_MN, SHAPE_MN, AI and COHESION do not depend on its size |
| `Status` | `ok`; `few_pixels` (computed with fewer than 3 pixels per variable); `too_few_pixels` (not computed); `no_reference_similarity` (no HFT pixel above 0); `no_similar` (no similar pixel) |
| `<variable>_pamin`, `_pamax`, `_pamean` | Minimum, maximum and mean of each variable in the pixels of the HFT (ecoregion scale) |

How they are computed is in [A13](How-the-HFT-model-works#a13-landscape-metrics-and-indices-of-the-study-area).
How to read them:

- **The threshold** (`AveHFTSim`) is close to 0.5 for every HFT whose variables are roughly normal: half of its own
  pixels are above it. A similar pixel of the ecoregion is one at least as close to the HFT as its typical pixel,
  which is a demanding criterion.
- **`HSR`** is the main index: below 1, no patch of similar land in the ecoregion is as large as the whole HFT (all
  its pixels in the study area and its buffer added together, `NrPixHFT`); above 1, there is at least one patch as
  large as it, and the larger the value, the more large patches. In Guajares every HFT has an `HSR` below 1 (0.01
  to 0.61). This does not mean that the HFT itself forms larger patches: an HFT is usually split into several
  fragments (HFT 3: 976 ha in 10 fragments, the largest of 239 ha), and the ecoregion can have similar patches larger
  than any of them (519 ha for HFT 3). The smallest HFT (6, 76 ha) has a single similar pixel.
- **`NrSimPixEco_NrPixHFT_ratio`** shows how much similar land there is, in pieces of any size: HFT 4 has 10.7 times
  its area (225 km²) in 3323 patches, but its largest patch is half its size.
- **`Aggregation`** separates similar land in a few large patches (high) from many scattered pixels (close to 1).
- **`SelfFit_pct`** checks the map in the study area itself: near 100 %, what the map takes as similar in the study
  area is the HFT; low, it also takes other HFTs, whose conditions the variables do not separate from it, and its
  similar areas in the ecoregion are less specific. `fit_matrix.csv` and `sim_fit_<id>.png` show which HFTs.
- The examples above were computed with the classic covariance; with the MCD (the default) the covariances are
  narrower, the thresholds lower and the similar areas smaller.
- Compare rows only between runs with the same pixel size: with coarser pixels the HFTs have fewer pixels, the
  patches merge and the values change.

## Similarity maps (`sim_<id>_hft<h>.tif`, `sim_maps_<id>.png`)

The similarity of every pixel of the ecoregion with an HFT, from 0 (at least as far from the HFT as the 1 in 1000
farthest pixels of a normal HFT) to 1 (the mean of the HFT); NoData outside the ecoregion. `sim_maps_<id>.png` draws them side by side, with
the ecoregion outline and the study area. Areas in bright colours have conditions like those of the HFT; most of
an ecoregion is usually close to 0, because the HFTs of a study area are a narrow part of its range.

![Similarity of the 8 HFTs of Guajares (cut p25) in their ecoregion, with 100 m pixels](images/sim_maps.png)

*Similarity of the 8 HFTs of Guajares in the Iberian sclerophyllous and semi-deciduous forests (100 m pixels; study
area in red): the similar pixels form narrow bands in a few parts of the ecoregion, and the rest is close to 0;
HFT 6 (76 ha) has a single similar pixel.*

`sim_maps_<id>.csv` has the data of the plot: one row per panel (HFT, colour, GeoTIFF, threshold, `HSR`, similar
area, patches, `Status`) and a summary of the values drawn (a regular sample of the map: cells drawn, cells at 0,
mean, median, percentile 90 and maximum of the similarity); the GeoTIFFs have all the pixels.

## Similar areas (`similar_<id>_hft<h>.tif`)

1 = similar, in a patch smaller than the HFT; 2 = similar, in a patch at least as large as the HFT (the patches of
the `HSR`); 3 = the HFT itself; 0 = not similar; 255 = NoData. In QGIS, a palette by unique values shows where the
large similar patches are.

## Indices of the study area (`thdi_res.csv`, `sim_metrics_<id>.png`)

One row per study area, written by `thdi.R`: `TerrEco` and `MarEco` (terrestrial and marine ecoregions that the
HFTs touch), `TotEco`, `NrHFT`, `SIH` (Shannon diversity of the HFT areas), `THD = TotEco · SIH` (habitat
diversity), `THR` = median `HSR` / `TerrEco` (habitat replaceability) and `THDI = THD / THR` (high when the habitats
are diverse and hard to find elsewhere). Guajares: `TerrEco` 1, `NrHFT` 8, `SIH` 1.89, `THR` 0.30, `THDI` 6.38.
`sim_metrics_<id>.png` shows the metrics of every HFT with its colour and these indices.

![Landscape metrics of the similar areas of the 8 HFTs of Guajares and the THDI](images/sim_metrics.png)

`sim_metrics_<id>.csv` has the values of the bars: one row per HFT, in the order of the plot, with its colour, the
metrics drawn and its `Status`.
