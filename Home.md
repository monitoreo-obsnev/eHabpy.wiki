<p align="center"><img src="images/logo.png" width="160" alt="eHabitat+ logo"></p>

[**eHabitat+**](https://www.sciencedirect.com/science/article/pii/S157495412300119X) is a set of GRASS GIS scripts
and a Python library for the automatic delineation of habitats within protected areas (PA) and the calculation of
maps of probabilities to find areas presenting similar ecological characteristics to those found in PA within the
corresponding ecoregion. A habitat similarity index (HSI) is computed based on the ratio between the extent of similar
areas around the PA and the PA extent, as well as some landscape metrics and indices to characterize similar areas to
PA.

The habitats are mapped as **Habitat Functional Types (HFTs)**: the input variables are segmented with GRASS GIS at
several thresholds (by default the nine from 0.1 to 0.9), the threshold is chosen with Moran's I and the variance of the segments, and the segments are
classified into HFTs with a hierarchical (Ward) classification, cut at several heights of the tree. Then every HFT
is compared with the rest of its ecoregion (Mahalanobis distance of every pixel to the HFT, as a χ² probability),
which gives maps of similarity, the similar areas and their landscape metrics, and the indices of habitat diversity
of the study area (THDI).

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.595844.svg)](https://doi.org/10.5281/zenodo.595844)

## Contents

- [Desktop app](Desktop-app): install eHabitat+ on macOS, Windows or Ubuntu with one installer and use it in a window: input
  variables at the plot and ecoregion scales, download from MonitorEO, options of the model, run and results with an
  interactive map of the HFTs.
- [Installation](Installation): the conda environment (Linux, macOS, Windows with WSL2) to use the scripts from the
  command line.
- [Running](Running): quick start of the scripts.
- [HFT tutorial](HFT-tutorial): step by step, from the input data to the results of the HFTs.
- [Similarity and landscape metrics](Similarity-and-landscape-metrics): the similarity of every HFT in its ecoregion,
  with an optional coarser pixel, the landscape metrics of the similar areas and the THDI (`similarity.py`,
  `thdi.R`).
- [Interpreting the outputs](Interpreting-the-outputs): every plot, table and map of the results.
- [How the HFT model works](How-the-HFT-model-works): the workflow and the methods of each step, with the diagrams of
  the whole workflow ([A1](How-the-HFT-model-works#a1-workflow-diagram)) and of the segmentation
  ([A3](How-the-HFT-model-works#a3-segmentation-segmentation_pca_parpy)).

## Workflow

The scripts, the files they read and write, and how `run_hft.py` and `similarity.py` run them (the same diagram as
[A1](How-the-HFT-model-works#a1-workflow-diagram), where each step is explained; the segmentation of every area is in
the diagram of [A3](How-the-HFT-model-works#a3-segmentation-segmentation_pca_parpy)):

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

## How to cite

Cite eHabitat+ with the DOI of all its versions, https://doi.org/10.5281/zenodo.595844 (it leads to the last one; each release
has its own DOI in Zenodo), and the paper in
[Ecological Informatics](https://www.sciencedirect.com/science/article/pii/S157495412300119X).
When the input variables come from MonitorEO, cite it too: Observatorio de Cambio Global de Sierra Nevada (2026).
MonitorEO [Software]. Zenodo. https://doi.org/10.5281/zenodo.23814894
