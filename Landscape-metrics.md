# Landscape metrics

The landscape metrics of **FRAGSTATS** (McGarigal et al. 2023), as the R package **landscapemetrics** computes them
(Hesselbarth et al. 2019): its 133 metrics of patches, classes and the whole landscape, for **maps of patches of your
own**, without the similarity of the HFTs. Add the same habitat (or land cover) mapped at several dates to follow its
**fragmentation**: how much there is, how many patches it is split into, how large, how far apart and how connected
they are. In the [desktop app](Desktop-app#6-landscape-metrics) it is the page *Landscape metrics*; from the command
line, `segm_optim/landscape_metrics.py`. The [similarity](Similarity-and-landscape-metrics#results) computes some of
them for the similar areas of every HFT too.

The metrics are computed in Python (`segm_optim/lsm.py`), so they need no R package (landscapemetrics is not in
conda-forge) and run on large maps (tens of millions of pixels in seconds). They give the values of landscapemetrics
2.2.1 with its default options: `segm_optim/tests/test_lsm.py` compares all of them with values computed by
landscapemetrics in R. The only difference: CIRCLE takes the smallest circle that contains every corner of the cells
of a patch, while landscapemetrics 2.2.1 gives, for a few patches, a slightly smaller circle that does not contain the
whole patch.

## What it needs

- **Rasters of classes** (GeoTIFF): whole numbers, e.g. 1 = habitat and 0 = not, or the classes of a land cover map;
  NoData marks the cells outside the landscape. Rasters in geographic coordinates (degrees) are projected to their UTM
  zone, with the most common class of each new pixel.
- **Polygons** (GeoPackage, shapefile, GeoJSON): every polygon a patch of habitat, or a column with their classes
  (whole numbers or text). They are measured on a grid (the pixel size of the options); every polygon map of a run is
  drawn on the same grid, so that the dates are comparable.
- Optionally, a **boundary**: the polygons of the landscape (e.g. the study area). Cells outside are left out.

## Running it

In the app (page *Landscape metrics*): **Add maps…** (one per date; the year in the file name becomes its label, and
the maps are put in its order), choose in one of them which classes (rasters) or which values of a column (polygons)
are the habitat (the other maps of the series take the same), set the options and **Compute the landscape metrics**.

From the command line, in `segm_optim`:

```bash
python3 landscape_metrics.py habitat_2005.tif habitat_2020.tif --habitat 1 --name habitat
python3 landscape_metrics.py lc_2000.gpkg lc_2020.gpkg --field cover --habitat forest --res 10 --boundary park.gpkg --name forest
python3 landscape_metrics.py lc_2000.tif lc_2020.tif --mode classes --boundary park.gpkg --name land_cover
python3 landscape_metrics.py --inspect map.gpkg     # what a file holds (classes, columns, CRS, pixel), as JSON
python3 landscape_metrics.py --catalogue            # every metric with what it measures, as JSON
```

## Options

| Option | Meaning |
|---|---|
| What to measure (`--mode`) | `habitat` (the default): the classes or polygons chosen as habitat are one class (1) and the rest of the landscape another (0); the metrics of the habitat, its patches and the habitat as a class. `classes`: every class (value of the raster or of the column, with the same code at every date) is a class, and the whole landscape is measured too (diversity, contagion, entropies...); for polygons, the cells of the landscape without a polygon are one more class, `(no polygon)`, and RPR is relative to the classes of all the maps of the run. |
| Neighbours of the patches (`--neighbours`) | 8 (the default of FRAGSTATS and landscapemetrics): cells of a class that touch at a side or a corner are one patch; 4: only those that share a side. |
| Edge depth (`--edge-depth`) | In cells: the core area of a patch is its part farther from its edge than this. Choose the distance at which the edge effects of the habitat fade. |
| Pixel size (`--res`) | Of the grid of the polygons (empty: about 1/2000 of the longer side); for rasters, a new pixel size (the most common class of each new pixel; empty: their own). Edges, shapes and the number of patches change with it: use the same for every date. A map needs about 170 bytes of memory per pixel: the run stops before starting a map that would need more than 80 % of the memory of the computer. |
| Boundary (`--boundary`) | The polygons of the landscape. PLAND, PD, ED, LPI, MESH... are relative to the landscape: give the same boundary to compare dates. |
| Metrics (`--metrics`) | The fragmentation set (the default: the area, subdivision, shape, isolation and connectedness of the habitat, and the main landscape metrics), all of them (`all`), or a list of keys (`c_pland`, `l_shdi`...). The metrics of every patch are always computed. |

The other options are those of `calculate_lsm` of landscapemetrics: cells next to cells without data or to the edge
of the map are edge for the core areas (`consider_boundary = FALSE`); the total edge (TE, ED) counts only the edges
between classes, not those with cells without data nor with the edge of the map (`count_boundary = FALSE`); the
adjacencies of CONTAG, IJI, PLADJ and the entropies use the 4 neighbours of each cell, and the entropies are in bits.

## Comparing dates

The maps of a run are comparable when they cover the same landscape with the same pixel size. The run warns when the
pixel sizes or the areas of the landscapes differ (give one pixel size and a boundary). Fragmentation is not habitat
loss: CA, PLAND, TCA and CPLAND are the **amount** of habitat (a loss or a gain); NP, PD, LPI, AREA_MN, ED, MESH,
DIVISION, ENN_MN, AI, COHESION... its **configuration**. A habitat can lose area without breaking up, or break up
without losing area. In the app, *Change between the first and the last map* lists every metric with its change and
its reading (▲ more fragmented when larger, ▼ when smaller); a class that grows or merges reads the other way.

## Results

In `segm_optim/landscape/<name>`:

| File | Content |
|---|---|
| `metrics_class.csv` | One row per map and class (only the habitat in mode `habitat`; a map without habitat gets 0 for its area, patches, edges and core and NA for the rest): `map`, `class`, `class_name` and the class metrics. |
| `metrics_landscape.csv` | One row per map: the landscape metrics (mode `classes`). |
| `metrics_patch.csv` | One row per patch of every map: `map`, `class`, `id`, `cells` and the patch metrics. |
| `patches_<n>.gpkg` | The patches of the map `n` as polygons (one multipolygon per patch), with their patch metrics. |
| `classes_<n>.tif` | The map `n` as it was measured (in mode `habitat`: 1 habitat, 0 not, 255 outside the landscape). |
| `metrics_trend.png`, `landscape_trend.png` | Every class (landscape) metric in every map, with their data (`.csv`). |
| `landscape_metadata.txt` | Options, inputs, warnings and the metrics of the run. |
| `landscape_run.json` | The same for the app (written last: without it the run did not finish). |

The tables are separated by spaces, with `NA` for missing values (e.g. ENN when a class has one patch).

## The metrics

The app explains every metric (the guide at the end of the page, and the ⓘ of each column) with what it measures,
how to read it and its page in the manual of landscapemetrics. The fragmentation set:

| Metric | What it measures | Fragmentation |
|---|---|---|
| CA, PLAND | Area of the class (ha) and its % of the landscape | amount: loss when smaller |
| NP, PD | Number of patches, and per 100 ha | ▲ |
| LPI | Largest patch, % of the landscape | ▼ |
| AREA_MN, AREA_CV | Mean patch area (ha) and its coefficient of variation | ▼ (mean) |
| TE, ED | Total edge (m) and edge per ha | ▲ |
| LSI | Edge of the class / the minimum for its area (1 = one square patch) | ▲ |
| SHAPE_MN, FRAC_MN | Mean shape index and fractal dimension of the patches | complexity of the edges |
| GYRATE_MN | Mean radius of gyration (m): how far the patches extend | ▼ |
| ENN_MN, ENN_CV | Mean distance (m) to the nearest patch of the same class, and its variation | ▲ |
| TCA, CPLAND, CAI_MN | Core area (ha), its % of the landscape, and the mean % of each patch that is core | amount of interior habitat |
| AI, CLUMPY, PLADJ | How aggregated the cells of the class are | ▼ |
| COHESION | Physical connectedness of the patches (0–100) | ▼ |
| DIVISION, MESH, SPLIT | The chance that two random cells are in different patches; the effective mesh size (ha); the equivalent number of equal patches (Jaeger 2000) | ▲, ▼, ▲ |
| CONTAG, SHDI, SHEI, SIDI, PR, IJI, ENT, CONDENT, MUTINF, RELMUTINF | Landscape level: aggregation, diversity and complexity of the classes (mode `classes`) | |

A note on ENN: when a large patch is cut by a road into pieces, the new pieces are close to each other, so the mean
distance to the nearest patch can fall while the habitat breaks up; read it with NP, MESH and COHESION.

## References

- Hesselbarth, M.H.K., Sciaini, M., With, K.A., Wiegand, K., Nowosad, J. (2019). landscapemetrics: an open-source R
  tool to calculate landscape metrics. Ecography 42: 1648-1657. https://doi.org/10.1111/ecog.04617
- McGarigal, K., Cushman, S.A., Ene, E. (2023). FRAGSTATS v4.3: Spatial Pattern Analysis Program for Categorical Maps.
  University of Massachusetts, Amherst. https://www.fragstats.org
- Jaeger, J.A.G. (2000). Landscape division, splitting index, and effective mesh size: new measures of landscape
  fragmentation. Landscape Ecology 15: 115-130. https://doi.org/10.1023/A:1008129329289
- Nowosad, J., Stepinski, T.F. (2019). Information theory as a consistent framework for quantification and
  classification of landscape patterns. Landscape Ecology 34: 2091-2101. https://doi.org/10.1007/s10980-019-00830-x
