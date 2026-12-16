# Methods and reproduction

## Route networks

From `studies/route_networks`, run notebooks 01–04 in order using Restart Kernel and Run All. Each notebook initializes its own state. The original single-site notebooks use the JSON files beside them; notebooks 03–04 use `data/`. Notebook 04 also requires `ensemble_evidence.csv`, recovered with its outputs from the earlier project bundle after confirming the seven JSON inputs matched the Desktop data byte for byte.

1. **Viewpoint similarity:** weighted RMS difference between distances to the same selected feature anchors. Network edges represent similar distance profiles, not pedestrian connections.
2. **Four-site proximity:** sample selected routes at fixed physical spacing and equal relative progress; compute horizontal distances and threshold-based viewpoint–feature associations. The four-site Saihō-ji route includes an inferred closure; the original single-site model retains its open-route separation convention.
3. **Architectural ensembles:** compute route-length-weighted Jaccard overlap between feature encounter sets, then explore modularity communities and sensitivity to sampling, radius, edge cutoff, resolution, and inventory. Cost `1/J` is used for secondary feature-graph betweenness, not walking-network centrality.

Saved results reside in `figures/`, `tables/`, and `ensembles/`. Re-execution overwrites generated results. Notebook 01 additionally writes `notebook_figures/` and `viewpoint_similarity_results.json`.

## Contemporary pond comparison

From the repository root:

```bash
python studies/pond_geometry/build_comparison.py
python studies/pond_geometry/package_results.py
```

The first script reads saved OSM snapshots and exports figures, measurements, and GIS. The second writes the HTML report, QGIS projects, and package manifest. It also creates a ZIP package under `studies/`; this distribution copy is not needed in version control. `fetch_osm.py` refreshes source snapshots and is deliberately excluded from the reproduction sequence, because new map data would change the study inputs.

Water is centered on its centroid. Actual-size overlays retain metres; normalized overlays divide coordinates by maximum water bounding-box span. Comparison windows have side length 1.7 times that span. Artificial overlay coordinates are explicitly separated from geographic coordinates. IoU is water intersection area divided by union area; rotation and centering alternatives test sensitivity rather than historical fit.

## Saihō-ji context map

```bash
python studies/saihoji_context/build_map.py
python studies/saihoji_context/bridge_paths.py
```

The first script registers schematic diagram points to EPSG:6674, reproduces the original similarity graph, and exports GIS and figures. The second creates the bridge/path diagnostic from those outputs. The included original notebook under `sources/` is an archival reference; use numbered notebook 01 for the edited reading version.

## Reproducibility boundary

Inputs combine manually digitized schematic positions, modern OSM geometry, selected itineraries, and a source-coded relationship register. They are not a single historically consistent surveyed dataset. Source dates, checksums, and inferred elements are retained in the study outputs. Library versions were not originally locked. Consult [validation](validation.md) for checks performed during repository preparation.
