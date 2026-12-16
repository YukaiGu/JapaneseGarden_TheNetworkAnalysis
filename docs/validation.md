# Publication validation

Checked on 16 December 2026 during repository preparation.

- All code cells in the four numbered route-analysis notebooks executed sequentially in a fresh namespace per notebook using the available Python environment and a noninteractive Matplotlib backend. Figures and tabular exports were regenerated. This checks the analytical code; it is not a full Jupyter-kernel execution or interactive rendering test.
- Confirmed the Saihō-ji graph has 50 nodes, 87 edges, one component, and three route-separated links; the links join the beginning and end of the open sequence.
- Confirmed the four-site coverage summaries, Katsura connector diagnostic, ensemble baseline overlaps, and 54 settings per site/inventory.
- Checked Python script syntax and local links in the new repository documentation.
- Preserved original notebook code and saved notebook outputs. Added editorial Markdown and descriptive filenames; normalized machine-specific input paths in displayed output text.
- Recovered the missing ensemble evidence and prior outputs from the earlier local project bundle. All seven JSON inputs present in both data folders were identical before reproduction.
- The GIS/map scripts were not re-executed: the available Python environment lacks Shapely. Their saved outputs and original validation records are retained, and the required GIS dependencies are listed in `requirements.txt`. Historical source descriptions and third-party licenses were not independently reverified in this cleanup.

The Desktop source folder was left intact. The workspace was reorganized into three study folders. The redundant ZIP remains locally under `archive/` and is excluded from publication.
