# Architectural ensembles

Start with `../architectural_ensembles.ipynb`, alongside `../data/` and `../ensemble_evidence.csv`. Six code cells executed sequentially in one Python namespace, with saved IPython outputs. The notebook can be rerun offline using the same dependencies as the four-garden comparison.

## Read the outputs

1. `figures/spatial_ensembles.png`: structure-only feature graph, coloured by candidate community. Edges are route-weighted shared-proximity overlap, not visibility.
2. `figures/documented_relationships.png`: explicit sourced pair relationships. The colours retain the spatial communities for comparison. Zero recorded links does not mean historical absence.
3. `figures/community_stability.png`: sensitivity of group membership to parameters; fractions are not historical confidence probabilities.
4. `tables/spatial_historical_comparison.csv`: direct comparison with source URLs and evidence-level distinctions.
5. `tables/community_membership_and_metrics.csv`: candidate groups, degree, normalized strength and secondary cost-based betweenness.
6. `tables/relationship_evidence.csv`: includes out-of-inventory relationships and separate analyst-coded themes.
7. `tables/community_stability.csv` and `leave_one_other_structure_out.csv`: parameter and inventory checks.

Each site's feature-overlap matrix and spatial/documented GraphML files are also included. Directional view relationships retain direction attributes in the documented MultiGraph export; do not treat all its edges as symmetric visual relationships.

Default radius is 0.10 times modeled route length, overlap threshold 0.10, greedy modularity resolution 1. Fifty-four settings are evaluated per site per inventory (structures-only and structures-plus-bridges). No community count is forced. Area affects symbol size only. Saihō-ji remains a closed circuit.

## Main interpretive lead

Stowe's Lake Pavilions have baseline overlap approximately 0.67 and share a candidate group; the documented Hermitage–Rotunda view has zero baseline overlap and crosses groups. The Lake Pavilions are grouped together in 25/54 structure-only parameter settings, so baseline membership is not robust across all choices. Katsura's Shokintei–Gepparo link also has zero direct baseline overlap, despite indirect group membership. This shows why community membership must not be mistaken for a direct relationship.

The evidence layer contains four explicit eligible pair relationships: two Katsura, two Stowe. Stourhead's three classical-theme pairings are analyst-derived associations of documented attributes, not explicit designed pair relationships. Saihō-ji's tea-house–pond relationship is recorded but falls outside the structure-only inventory. This uneven coverage is a research limitation, not a national difference.

The result identifies cases for close reading; it does not establish Japanese influence, original design intention, complete visibility, or comprehensive historical ensembles. Original documents, images and dated plans remain necessary.
