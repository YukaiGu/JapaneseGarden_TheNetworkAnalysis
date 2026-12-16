# Evidence register: Katsura and Stowe

Collected 8 November 2026. This separates institutional historical interpretation, current map data and analyst assumptions. Map-derived areas are not architectural survey measurements. A numbered node is an analyst identifier, not an official observation location.

| Site / evidence | Source | What it supports | What it does not support |
|---|---|---|---|
| Katsura named places and route topology | [Imperial Household Agency route map](https://kyoto-gosho.kunaicho.go.jp/pdf/1A3_en.pdf) | Names, relative placement and visitor-route sequence; local PDF archived | Georeferenced coordinates, precise route lengths or historical circulation |
| Katsura architecture and views | [Official Shokintei entry](https://kyoto-gosho.kunaicho.go.jp/en/building/2A30) | A documented interpretation of relationships among the pavilion, Shoin, Gepparo, pond and scenic references | Complete route visibility or gaze observations |
| Katsura building descriptions and photographs | [Imperial Household Agency architectural overview](https://www.kunaicho.go.jp/en/learn/institution/shisetsu/kyoto/katsura-ph.html) | Identification of named structures and possible close-reading sources | A complete measured building inventory |
| Katsura geometry | [OSM API bounding box](https://www.openstreetmap.org/api/0.6/map?bbox=135.705,34.98,135.714,34.99) | Contemporary mapped path segments, named structure outlines and bridge centerlines | Historical geometry, complete path connectivity, heights or canopy obstructions |
| Stowe itinerary | [National Trust lakeside walk](https://www.nationaltrust.org.uk/visit/oxfordshire-buckinghamshire-berkshire/stowe-gardens/lakeside-walk-at-stowe) | Published 1.92 km walk from Bell Gate to Lake Pavilions, landmark sequence | Exact coordinates of our reconstructed route |
| Stowe development and meanings | [National Trust history](https://www.nationaltrust.org.uk/visit/oxfordshire-buckinghamshire-berkshire/stowe-gardens/history-of-stowe) | Successive landscape-design phases and political interpretation | Japanese influence or the original condition of every present feature |
| Stowe architectural relationships | [National Trust structures history](https://www.nationaltrust.org.uk/visit/oxfordshire-buckinghamshire-berkshire/stowe-gardens/the-history-of-stowes-statuary-and-buildings) | Feature identities, framing and a Hermitage–Rotunda relationship for close reading | A measured visibility network |
| Stowe geometry | [OSM API bounding box](https://www.openstreetmap.org/api/0.6/map?bbox=-1.035,52.02,-1.005,52.04) | Current mapped paths, named structure polygons and bridge geometry | Complete estate inventory or a historical reconstruction |

## Katsura feature inventory

K01 Sotokoshikake; K02 Shokintei; K03 Shokatei; K04 Onrindo; K05 Shoiken; K06 Gepparo. These six names link institutional identification to named OSM polygons. KB01–KB10 identify individual mapped bridge ways in the bounded garden area. Their labels are identifiers rather than confirmed traditional bridge names. Some are off the selected route. Bridge widths are unknown and no areas are assigned.

The main Shoin complex is excluded pending identity and geometry verification. Other unnamed ancillary structures, entrances, landscape features, vegetation and distant scenery are also outside this matched inventory. This is not a complete account of Katsura's composition. The map's current guided route does not establish seventeenth-century movement patterns.

## Stowe feature inventory

T01 Pebble Alcove; T02 Temple of Friendship; T03 Palladian Bridge; T04 Wooden Bridge; T05 Cascade and Artificial Ruins; T06 Rotunda; T07 Temple of Venus; T08 Hermitage; T09 Western Lake Pavilion; T10 Eastern Lake Pavilion.

Nine features have polygon-derived approximate areas. The Wooden Bridge has a mapped centerline; its width tag is preserved in the raw source but has not been treated as independently verified enough to create a footprint. No zero area is assigned. The Temple of Venus is an OSM relation with one closed outer polygon; this was resolved explicitly. Rotunda is included as a feature encountered from the lakeside sector, not as a forced visit. The wider estate, Stowe House, and numerous other monuments are not covered by this pilot.

## Reconstruction and uncertainty register

- All new feature anchors use bounding-box centres. Older anchors remain unchanged for reproducibility; changing anchor convention is a future sensitivity test.
- Both new routes use shortest mapped pedestrian paths between selected waypoints. Feature-to-path snapping distances are exported. They are not GPS traces and not instructions for unrestricted access.
- Katsura's three straight connectors join node pairs 5330455414–5330455383, 5330455453–5330455486 and 5330455442–5330455456. Their total is about 77.3 m, 15.5% of the 499.3 m itinerary. They are explicitly inferred geometry. The selected circuit omits the full entrance approach and some official tour excursions. Shoiken's nearest selected mapped path remains approximately 28 m from its anchor.
- Stowe's modeled route is about 2,016 m versus the official walk's stated 1,920 m. The approximately 5% difference is a warning about reconstruction, snapping and selected excursions; it is not a measurement error bound. Route sections are revisited.
- No numeric probability or confidence interval is assigned to uncertain geometry without empirical error data.
- No systematic building-height, terrain, canopy, seasonal or eye-tracking data were collected. The evidence supports proximity modeling; real-site visibility simulation remains pending.

## Reproducibility

`data/katsura.osm` and `data/stowe.osm` are the raw map snapshots. Normalized JSON includes the feature geometries, tags, OSM links, route nodes, route way IDs, waypoint offsets, route legs and inferred connectors. `manifest.json` hashes the archived input files. The notebook calculates all sampling, matrices and metrics offline. Map data are © OpenStreetMap contributors, [ODbL](https://www.openstreetmap.org/copyright).

The builder script in `reproduction/build_data.py` can reconstruct the new JSON from the archived OSM snapshots; the plotting notebook consumes the normalized files. Historical source links are leads for further close reading, not proof of transmission between these sites.


## Saihō-ji closure update

Original V50 and V01 are now connected at the user’s request, creating a cyclic route. The straight closing chord is approximately 8.6 m; total modeled route length is approximately 319 m. Resampling, route weights, relative thresholds, networks and encounter transitions are recalculated. `tables/Saiho-ji_original50_closed_adjacency.csv` preserves original point numbering with V50–V01 connected. Original raw source data remain archived unchanged. Katsura’s red dashed segments mean inferred path connections, not measured geometry or visibility edges; the route figure now labels them explicitly.
