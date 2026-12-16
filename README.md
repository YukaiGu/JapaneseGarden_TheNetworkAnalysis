# Japanese and British Gardens: Spatial Networks and Architectural Relationships

An exploratory comparison of **Saihō-ji, Katsura Imperial Villa, Stourhead, and Stowe**, examining how selected garden features relate to routes, nearby objects, and documented architectural relationships.

The project combines route-based distance analysis, proximity networks, architectural ensemble analysis, and contemporary map overlays. Its central question is: **Where do spatial associations along a walk align with—or differ from—documented relationships between garden features?**

These models describe approximate horizontal proximity and selected mapped geometry. They do not measure visibility, visitor attention, historical intention, or Japanese influence on British garden design.

![Selected routes across the four gardens](studies/route_networks/figures/four_route_maps.png)

## Start here

- [Results and interpretation](docs/results_interpretation.md): findings, methodological distinctions, and research implications.
- [Methods and reproduction](docs/methods.md): definitions, execution order, and limits.
- [Sources and reuse](docs/sources_and_reuse.md): attribution and third-party material.

## Analyses

| Study | Purpose | Entry point |
|---|---|---|
| Route networks | Viewpoint similarity, matched four-garden proximity, and architectural ensembles | [Notebook guide](studies/route_networks/README.md) |
| Pond geometry | Compare water shapes and nearby mapped paths at actual and normalized scales | [Study guide](studies/pond_geometry/README.md) |
| Saihō-ji geographic context | Register diagram annotations and the original similarity network onto mapped context | [Study guide](studies/saihoji_context/README.md) |

## Main findings

The Saihō-ji viewpoint model contains 50 nodes and 87 similarity edges, but only three edges span at least 50 m along the original open route. It mainly links locally related distance profiles; an edge is not evidence of a repeated view.

In the architectural-ensemble baseline, Stowe’s Lake Pavilions share substantial modeled proximity (Jaccard overlap ≈0.669), whereas the documented Hermitage–Rotunda view has zero overlap. This shows how a local proximity model can capture some compositional associations while missing distant ones. Community assignments also depend on analytical settings.

Normalized pond overlap is modest and alignment-sensitive. These four cases support focused comparisons and further close reading, rather than a general claim about national garden styles.

## Run locally

Use Python 3.11 or newer in an isolated environment:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cd studies/route_networks
jupyter lab
```

Open the numbered notebooks in order. Saved inputs and outputs are included; route notebooks do not require downloads. See [reproduction details](docs/methods.md) for the map studies. Dependencies are not version-locked; numerical and community-detection results can vary with library versions.

## Repository layout

```text
studies/
  route_networks/    # Four numbered notebooks, data, figures, tables, evidence
  pond_geometry/    # OSM comparison scripts, saved sources, GIS and figures
  saihoji_context/  # Diagram registration, network context, GIS and provenance
docs/              # Interpretation, methods, attribution, validation
```

Original Desktop files were preserved. Local duplicate ZIP archives and macOS/Jupyter cache files are excluded from Git. This repository contains third-party source material with its own reuse conditions; see the attribution document before redistribution.
