**[eHabitat+](Home)**

<details><summary><a href="Desktop-app">Desktop app</a></summary>

- [Installation](Desktop-app#installation)
  - [macOS](Desktop-app#macos)
  - [Windows](Desktop-app#windows)
  - [Ubuntu (Linux)](Desktop-app#ubuntu-linux)
  - [With a conda environment of your own](Desktop-app#with-a-conda-environment-of-your-own)
  - [Updates](Desktop-app#updates)
- [Using the app](Desktop-app#using-the-app)
  - [1. Input variables](Desktop-app#1-input-variables)
  - [2. Download from MonitorEO](Desktop-app#2-download-from-monitoreo)
  - [3. HFT mapping](Desktop-app#3-hft-mapping)
  - [4. Results](Desktop-app#4-results)
  - [5. Similarity & landscape](Desktop-app#5-similarity--landscape)
  - [6. Landscape metrics](Desktop-app#6-landscape-metrics)
  - [7. HFT comparator](Desktop-app#7-hft-comparator)
- [Other ways to open it](Desktop-app#other-ways-to-open-it)
- [Troubleshooting](Desktop-app#troubleshooting)
- [How it is made](Desktop-app#how-it-is-made)

</details>

<details><summary><a href="Installation">Installation</a></summary>

- [Linux / macOS](Installation#linux--macos)
- [Windows: WSL2 setup](Installation#windows-wsl2-setup)
- [Manual install](Installation#manual-install)
- [Before running](Installation#before-running)

</details>

<details><summary><a href="Running">Running</a></summary>

- [Habitat Functional Types (HFTs) (segm_optim folder)](Running#habitat-functional-types-hfts-_segm_optim_-folder)
- [Similarity of the HFTs in the ecoregion, landscape metrics and THDI](Running#similarity-of-the-hfts-in-the-ecoregion-landscape-metrics-and-thdi)

</details>

<details><summary><a href="HFT-tutorial">HFT tutorial</a></summary>

- [Folder layout](HFT-tutorial#folder-layout)
- [Step 1. Prepare the input data](HFT-tutorial#step-1-prepare-the-input-data)
  - [Environmental variables (`inVars`)](HFT-tutorial#environmental-variables-invars)
  - [Several sets of variables (`INVARS_FOLDER`)](HFT-tutorial#several-sets-of-variables-invars_folder)
  - [Study area (`segm_optim/pa`)](HFT-tutorial#study-area-segm_optimpa)
  - [Variables from Google Earth Engine (`get_vars_gee.py`)](HFT-tutorial#variables-from-google-earth-engine-get_vars_geepy)
- [Step 2. Activate the environment and create the GRASS database](HFT-tutorial#step-2-activate-the-environment-and-create-the-grass-database)
- [Step 3. Create the GRASS project and config.py (setup.py)](HFT-tutorial#step-3-create-the-grass-project-and-configpy-setuppy)
- [Step 4. Review config.py](HFT-tutorial#step-4-review-configpy)
- [Step 5. Choose the IDs to process (palist.csv)](HFT-tutorial#step-5-choose-the-ids-to-process-palistcsv)
- [Step 6. Run the model (run_hft.py)](HFT-tutorial#step-6-run-the-model-run_hftpy)
- [Step 7. Segmentation (segmentation_pca_par.py)](HFT-tutorial#step-7-segmentation-segmentation_pca_parpy)
- [Step 8. Statistics of the segments (get_mean_median_var.py)](HFT-tutorial#step-8-statistics-of-the-segments-get_mean_median_varpy)
- [Step 9. Threshold, HFTs and plots (moranvar.py)](HFT-tutorial#step-9-threshold-hfts-and-plots-moranvarpy)
- [Step 10. Check the results](HFT-tutorial#step-10-check-the-results)
  - [Comparing the HFTs of several runs](HFT-tutorial#comparing-the-hfts-of-several-runs)
- [Processing another study area](HFT-tutorial#processing-another-study-area)
- [Troubleshooting](HFT-tutorial#troubleshooting)

</details>

<details><summary><a href="Similarity-and-landscape-metrics">Similarity and landscape metrics</a></summary>

- [What it needs](Similarity-and-landscape-metrics#what-it-needs)
- [Running it](Similarity-and-landscape-metrics#running-it)
- [Options (config.py)](Similarity-and-landscape-metrics#options-configpy)
- [Pixel size of the similarity](Similarity-and-landscape-metrics#pixel-size-of-the-similarity)
- [Comparison areas](Similarity-and-landscape-metrics#comparison-areas)
- [Robust covariance and fit in the study area](Similarity-and-landscape-metrics#robust-covariance-and-fit-in-the-study-area)
- [Results](Similarity-and-landscape-metrics#results)
- [Subclasses](Similarity-and-landscape-metrics#subclasses)
- [Troubleshooting](Similarity-and-landscape-metrics#troubleshooting)

</details>

<details><summary><a href="Landscape-metrics">Landscape metrics</a></summary>

- [What it needs](Landscape-metrics#what-it-needs)
- [Running it](Landscape-metrics#running-it)
- [Options](Landscape-metrics#options)
- [Comparing dates](Landscape-metrics#comparing-dates)
- [Results](Landscape-metrics#results)
- [The metrics](Landscape-metrics#the-metrics)
- [References](Landscape-metrics#references)

</details>

<details><summary><a href="Interpreting-the-outputs">Interpreting the outputs</a></summary>

- [Data of the plots](Interpreting-the-outputs#data-of-the-plots)
- [Where the results are](Interpreting-the-outputs#where-the-results-are)
- [Threshold selection plot (`<id>_moran_var_mean.png`)](Interpreting-the-outputs#threshold-selection-plot-id_moran_var_meanpng)
- [Threshold tables (`<id>_optim_thresholds.csv`, `overall_optim_thresholds.csv`)](Interpreting-the-outputs#threshold-tables-id_optim_thresholdscsv-overall_optim_thresholdscsv)
- [Correlation between the variables (`cor_<id>_vars.png`)](Interpreting-the-outputs#correlation-between-the-variables-cor_id_varspng)
- [Variance explained by the HFTs (`r2_<id>_hfts.png`)](Interpreting-the-outputs#variance-explained-by-the-hfts-r2_id_hftspng)
- [Silhouette of the HFTs (`silhouette_<id>_<k>_<cut>_segms.png`)](Interpreting-the-outputs#silhouette-of-the-hfts-silhouette_id_k_cut_segmspng)
- [Run metadata (`processing_metadata.txt`)](Interpreting-the-outputs#run-metadata-processing_metadatatxt)
- [Classification tree (`hclust_<id>_<k>_<cut>_segms_mean.png`)](Interpreting-the-outputs#classification-tree-hclust_id_k_cut_segms_meanpng)
- [Tree of the HFTs of the cuts (`hft_tree_<id>_<k>.png`)](Interpreting-the-outputs#tree-of-the-hfts-of-the-cuts-hft_tree_id_kpng)
- [HFT map (`map_<id>_<k>_<cut>_segms_hclust.png`)](Interpreting-the-outputs#hft-map-map_id_k_cut_segms_hclustpng)
- [HFT polygons (`park_segm_<id>_<k>_<cut>_class.shp`)](Interpreting-the-outputs#hft-polygons-park_segm_id_k_cut_classshp)
- [Radar plot (`radarplot_<id>_<k>_<cut>_segms_mean.png`)](Interpreting-the-outputs#radar-plot-radarplot_id_k_cut_segms_meanpng)
- [Boxplots of the pixel values (`boxplot_<id>_<k>_<cut>_hft_pixels.png`)](Interpreting-the-outputs#boxplots-of-the-pixel-values-boxplot_id_k_cut_hft_pixelspng)
- [Heatmap of the HFT profiles (`heatmap_<id>_<k>_<cut>_hft_profiles.png`)](Interpreting-the-outputs#heatmap-of-the-hft-profiles-heatmap_id_k_cut_hft_profilespng)
- [PCA biplot of the HFTs (`pca_biplot_<id>_<k>_<cut>_hft.png`)](Interpreting-the-outputs#pca-biplot-of-the-hfts-pca_biplot_id_k_cut_hftpng)
- [Subclasses of the pixels of the HFTs (`hft_subclasses_<id>_<k>_<cut>.tif`, `map_<id>_<k>_<cut>_subclasses.png`)](Interpreting-the-outputs#subclasses-of-the-pixels-of-the-hfts-hft_subclasses_id_k_cuttif-map_id_k_cut_subclassespng)
- [Tables of the HFTs, to compare study areas (`hft_means_<area>_<scenario>_<id>_<k>.csv`, `hft_stats_<area>_<scenario>_<id>_<k>.csv`)](Interpreting-the-outputs#tables-of-the-hfts-to-compare-study-areas-hft_means_area_scenario_id_kcsv-hft_stats_area_scenario_id_kcsv)
- [Putting it together](Interpreting-the-outputs#putting-it-together)
- [Similarity in the ecoregion (`hri_results.csv`)](Interpreting-the-outputs#similarity-in-the-ecoregion-hri_resultscsv)
- [Similarity maps (`sim_<id>_hft<h>.tif`, `sim_maps_<id>.png`)](Interpreting-the-outputs#similarity-maps-sim_id_hfthtif-sim_maps_idpng)
- [Similar areas (`similar_<id>_hft<h>.tif`)](Interpreting-the-outputs#similar-areas-similar_id_hfthtif)
- [Indices of the study area (`thdi_res.csv`, `sim_metrics_<id>.png`)](Interpreting-the-outputs#indices-of-the-study-area-thdi_rescsv-sim_metrics_idpng)

</details>

<details><summary><a href="How-the-HFT-model-works">How the HFT model works</a></summary>

- [A1. Workflow diagram](How-the-HFT-model-works#a1-workflow-diagram)
- [A2. Setup (setup.py)](How-the-HFT-model-works#a2-setup-setuppy)
- [A3. Segmentation (segmentation_pca_par.py)](How-the-HFT-model-works#a3-segmentation-segmentation_pca_parpy)
- [A4. Statistics of the segments](How-the-HFT-model-works#a4-statistics-of-the-segments)
- [A5. Optimal segmentation threshold](How-the-HFT-model-works#a5-optimal-segmentation-threshold)
  - [Measures of every threshold](How-the-HFT-model-works#measures-of-every-threshold)
  - [Methods (`THRESHOLD_METHOD`)](How-the-HFT-model-works#methods-threshold_method)
  - [Test with the Guajares data](How-the-HFT-model-works#test-with-the-guajares-data)
- [A6. Classification of the segments into HFTs](How-the-HFT-model-works#a6-classification-of-the-segments-into-hfts)
  - [Methods (`CLASS_METHOD`)](How-the-HFT-model-works#methods-class_method)
  - [Many segments (`ward_lowmem.py`)](How-the-HFT-model-works#many-segments-ward_lowmempy)
  - [Test with the Guajares data](How-the-HFT-model-works#test-with-the-guajares-data-1)
  - [Cut of the tree and colours](How-the-HFT-model-works#cut-of-the-tree-and-colours)
  - [Subclasses of the pixels of the HFTs (`HFT_SUBCLASSES`)](How-the-HFT-model-works#subclasses-of-the-pixels-of-the-hfts-hft_subclasses)
- [A7. How the figures are computed](How-the-HFT-model-works#a7-how-the-figures-are-computed)
- [A8. Intermediate files](How-the-HFT-model-works#a8-intermediate-files)
- [A9. Reproducibility](How-the-HFT-model-works#a9-reproducibility)
- [A10. Fixed parameters and limitations](How-the-HFT-model-works#a10-fixed-parameters-and-limitations)
- [A11. Run record (hft_state.py and run_hft.py)](How-the-HFT-model-works#a11-run-record-hft_statepy-and-run_hftpy)
- [A12. Similarity of the HFTs in the ecoregion](How-the-HFT-model-works#a12-similarity-of-the-hfts-in-the-ecoregion)
- [A13. Landscape metrics and indices of the study area](How-the-HFT-model-works#a13-landscape-metrics-and-indices-of-the-study-area)
- [References](How-the-HFT-model-works#references)

</details>

[Repository](https://github.com/monitoreo-obsnev/eHabpy) · [DOI](https://doi.org/10.5281/zenodo.595844)
