<p align="center"><img src="images/logo.png" width="160" alt="eHabitat+ logo"></p>

[**eHabitat+**](https://www.sciencedirect.com/science/article/pii/S157495412300119X) is a set of GRASS GIS scripts
and a Python library for the automatic delineation of habitats within protected areas (PA) and the calculation of
maps of probabilities to find areas presenting similar ecological characteristics to those found in PA within the
corresponding ecoregion. A habitat similarity index (HSI) is computed based on the ratio between the extent of similar
areas around the PA and the PA extent, as well as some landscape metrics and indices to characterize similar areas to
PA.

The habitats are mapped as **Habitat Functional Types (HFTs)**: the input variables are segmented with GRASS GIS at
nine thresholds, the threshold is chosen with Moran's I and the variance of the segments, and the segments are
classified into HFTs with a hierarchical (Ward) classification, cut at several heights of the tree.

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.5643271.svg)](https://doi.org/10.5281/zenodo.5643271)

## Contents

- [Desktop app](Desktop-app): install eHabitat+ on macOS, Windows or Ubuntu with one installer and use it in a window: input
  variables at the plot and ecoregion scales, download from MonitorEO, options of the model, run and results with an
  interactive map of the HFTs.
- [Installation](Installation): the conda environment (Linux, macOS, Windows with WSL2) to use the scripts from the
  command line.
- [Running](Running): quick start of the scripts.
- [HFT tutorial](HFT-tutorial): step by step, from the input data to the results of the HFTs.
- [Interpreting the outputs](Interpreting-the-outputs): every plot, table and map of the results.
- [How the HFT model works](How-the-HFT-model-works): the workflow and the methods of each step.

## How to cite

Cite eHabitat+ with its DOI, https://doi.org/10.5281/zenodo.5643271, and the paper in
[Ecological Informatics](https://www.sciencedirect.com/science/article/pii/S157495412300119X).
When the input variables come from MonitorEO, cite it too: Observatorio de Cambio Global de Sierra Nevada (2026).
MonitorEO [Software]. Zenodo. https://doi.org/10.5281/zenodo.23814894
