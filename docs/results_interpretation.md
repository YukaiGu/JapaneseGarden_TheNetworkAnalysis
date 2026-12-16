# Results and interpretation

This synthesis separates four kinds of evidence: similarity between viewpoint distance profiles, feature proximity along routes, architectural co-occurrence, and pond-shape overlap. Their edges and numerical scores have different meanings and should not be treated as interchangeable measures of garden similarity.

## 1. Saihō-ji: similarity is mostly local in this model

The original diagram-based model retains 50 route viewpoints. Each viewpoint nominates its three nearest feature-distance profiles, subject to a weighted RMS difference of at most 15 m. Structures, bridges, and pond objects each receive one third of the total weight. The undirected union produces **87 edges in one connected component**; **three edges** connect viewpoints separated by at least 50 m along the original open-route sequence.

This suggests that the selected rule predominantly connects locally related distance profiles. All three route-separated edges link the beginning and end of the open sequence (V01–V50, V02–V50, and V01–V49). This endpoint concentration is consistent with the route returning near its start; it should be checked before interpreting the links as compositional recurrence. Winding paths can bring widely separated route positions physically close together. A connected graph does not establish a continuous visual experience, and three nearest-neighbor nominations do not constrain every node to degree three.

The earlier Stourhead model uses nine landmarks, equal feature weights, and no maximum profile-difference cutoff. Its saved 127 edges therefore cannot be compared directly with Saihō-ji’s 87 as evidence of greater complexity. Use the harmonized four-garden analysis for cross-site comparisons.

Evidence: notebooks 01–02 and [the preserved Saihō-ji graph](../studies/saihoji_context/output/prior_similarity.graphml).

## 2. Matched route proximity: repeated encounters depend on scale

The four-garden notebook reports the following leading features at radius **0.05 × route length**:

| Garden | Approximate route length | Feature with highest sampled coverage | Coverage |
|---|---:|---|---:|
| Saihō-ji | 319 m | H3, Shonan-tei | 9.4% |
| Katsura | 499 m | K01, Sotokoshikake | 14.0% |
| Stourhead | 2,065 m | F08, Palladian Bridge | 19.1% |
| Stowe | 2,016 m | T05, Cascade and Artificial Ruins | 23.3% |

Coverage describes the sampled route’s proximity to selected feature anchors. These percentages do not measure time spent looking, popularity, historical importance, or how much of the feature is visible. A relative radius is about 16 m at Saihō-ji but 103 m at Stourhead: matching route proportion does not match physical viewing conditions.

The earlier two-garden note reported 9.7% for Saihō-ji on an approximately 310 m open route. The four-garden study adds an inferred 8.56 m closure and reports 9.4%; the earlier number should not be presented as the current four-garden result. Katsura’s route includes approximately 77 m of inferred connectors, and its Shoin complex is omitted from the quantitative inventory. These choices materially limit interpretation.

Evidence: [notebook 03](../studies/route_networks/03_four_garden_route_comparison.ipynb), its [audit](../studies/route_networks/tables/audit.csv), feature metrics, and sensitivity tables.

## 3. Architectural ensembles: proximity and documented relationships can diverge

The ensemble model connects structures using route-weighted Jaccard overlap of their proximity locations. At the baseline radius 0.10L, edge cutoff 0.10, and modularity resolution 1:

| Pair | Recorded relationship in the project evidence register | Modeled overlap | Same baseline community? |
|---|---|---:|---|
| Stowe: Western–Eastern Lake Pavilions | Paired framing | 0.669 | Yes |
| Stowe: Hermitage–Rotunda | Documented view | 0.000 | No |
| Katsura: Sotokoshikake–Shokintei | Functional relationship | 0.217 | Yes |
| Katsura: Shokintei–Gepparo | Documented view | 0.000 | Yes |

The Lake Pavilions provide a case where local shared proximity aligns with a documented compositional relationship. The Hermitage–Rotunda result illustrates the model’s inability to represent a distant view through local co-occurrence alone. Zero overlap does not refute the recorded relationship.

Shokintei and Gepparo demonstrate another distinction: two nodes can belong to the same community through intermediate nodes even when they share no direct edge. A community is not a clique. The Lake Pavilions are co-assigned in only 25 of 54 tested structures-only settings, so the attractive baseline grouping should not be called robust without qualification.

These results support a case-specific research proposition: **architectural composition includes relationships that do not coincide with local proximity clusters.** The evidence register is sparse and uneven; missing recorded relationships do not establish historical absence. Its source descriptions are inherited research records, not a newly verified literature review.

Evidence: [notebook 04](../studies/route_networks/04_architectural_ensembles.ipynb), [pair comparison](../studies/route_networks/ensembles/tables/spatial_historical_comparison.csv), and [evidence register](../studies/route_networks/ensemble_evidence.csv).

## 4. Pond geometry: scale differences are large; shape rankings are conditional

The contemporary mapped water areas are approximately 74,606 m² at Stourhead, 70,909 m² at Stowe, 2,404 m² at Saihō-ji, and 6,284 m² at Katsura. Stourhead’s selected water area is about 31 times Saihō-ji’s. Normalizing maximum water span removes this absolute scale difference, enabling a narrower comparison of mapped shape.

With water centroids aligned and north held upward, normalized water intersection-over-union is highest for Stourhead–Saihō-ji (0.293), narrowly ahead of Stourhead–Katsura (0.286). Bounding-box centering reverses that order: 0.271 versus 0.321. The leading pair therefore depends on alignment. None of the baseline overlaps exceeds 0.30; these are partial overlaps, not close geometric matches.

The baseline Japanese pair scores 0.227 and the British pair 0.162. With only four selected sites, alignment sensitivity, and contemporary geometry, this does not establish a national typology or historical transmission. Path lengths are measured inside scale-dependent pond-centered windows, not complete estate boundaries or comparable visitor itineraries.

Evidence: [measurements and overlap results](../studies/pond_geometry/output/results.json).

![Actual and normalized map overlays](../studies/pond_geometry/output/figures/02_overlays.png)

## 5. Geographic registration adds context, not survey accuracy

The Saihō-ji map preserves 50 original viewpoint positions, 49 original route segments, one separately labeled inferred closure, and 37 annotations. Five approximate building matches give a 2.16 m RMS fitting residual, while the maximum leave-one-out discrepancy is 10.21 m. The latter warns that a small in-sample residual does not guarantee accurate registration elsewhere.

H5 is withheld because the diagram and map names disagree. Network distances retain the original diagram convention; they are not recalculated from the fitted coordinates. This map helps identify where source annotations and modern paths diverge, but does not validate visibility, object identity, or historical spatial conditions.

Evidence: [registration provenance](../studies/saihoji_context/output/provenance.json).

## Next research steps

Validate route connectors and feature identities against independent plans or field evidence; include omitted architectural relationships such as Katsura’s Shoin; test sensitivity to digitization and anchor definitions; and examine candidate relationships using photographs and historical documentation. A visibility study would require additional information about terrain, screening, eye position, and object extent.
