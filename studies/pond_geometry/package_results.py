from pathlib import Path
import json, html, xml.etree.ElementTree as ET, hashlib, csv, zipfile
import fiona
BASE=Path(__file__).resolve().parent;OUT=BASE/'output';GIS=OUT/'gis'
r=json.loads((OUT/'results.json').read_text());stats=r['measurements'];pairs=r['overlaps']
colors={'stourhead':'#2274a5','stowe':'#c56626','saihoji':'#288365','katsura':'#8756ac'}
# Portable QGIS project files. Only water and paths visible by default.
def sub(p,t,v=None,**attrs):
 e=ET.SubElement(p,t,attrs)
 if v is not None:e.text=str(v)
 return e
for mode in ['actual_size','normalised']:
 file=GIS/(mode+'.gpkg')
 with fiona.open(file,layer='stourhead_water') as src:wkt=src.crs_wkt
 root=ET.Element('qgis',version='3.40.0',projectname='Four gardens - '+mode)
 sub(root,'title','Four gardens - '+mode+' (artificial comparison coordinates)')
 def srs(p):
  s=sub(p,'spatialrefsys');sub(s,'wkt',wkt);sub(s,'proj4','');sub(s,'srsid','0');sub(s,'srid','0');sub(s,'authid','');sub(s,'description','Garden comparison '+mode);sub(s,'projectionacronym','');sub(s,'ellipsoidacronym','');sub(s,'geographicflag','false')
 srs(sub(root,'projectCrs'))
 tree=sub(root,'layer-tree-group',name='',checked='Qt::Checked',expanded='1')
 layers=sub(root,'projectlayers');order=sub(root,'layerorder')
 for key in colors:
  group=sub(tree,'layer-tree-group',name=key.title(),checked='Qt::Checked',expanded='1')
  for typ in ['water','path']:
   name=key+'_'+typ;lid=name+'_'+mode;source='./'+mode+'.gpkg|layername='+name
   sub(group,'layer-tree-layer',id=lid,name=name,source=source,providerKey='ogr',checked='Qt::Checked',expanded='1')
   sub(order,'layer',id=lid)
   ml=sub(layers,'maplayer',type='vector',geometry='Polygon' if typ=='water' else 'Line',hasScaleBasedVisibilityFlag='0')
   sub(ml,'id',lid);sub(ml,'datasource',source);sub(ml,'layername',name);sub(ml,'provider','ogr',encoding='UTF-8');srs(sub(ml,'srs'))
   ren=sub(ml,'renderer-v2',type='singleSymbol',symbollevels='0');symbols=sub(ren,'symbols');symbol=sub(symbols,'symbol',name='0',type='fill' if typ=='water' else 'line',alpha='0.45' if typ=='water' else '0.5')
   layer=sub(symbol,'layer',**{'class':'SimpleFill' if typ=='water' else 'SimpleLine','enabled':'1','locked':'0'})
   color=colors[key];rgb=','.join(str(int(color[i:i+2],16)) for i in (1,3,5))
   opts={'color':rgb+',90','outline_color':rgb+',255','outline_width':'0.35','outline_width_unit':'MM','style':'solid','outline_style':'solid'} if typ=='water' else {'line_color':rgb+',180','line_width':'0.2','line_width_unit':'MM','line_style':'solid'}
   op=sub(layer,'Option',type='Map')
   for k,v in opts.items():sub(op,'Option',name=k,value=v,type='QString')
 canvas=sub(root,'mapcanvas');sub(canvas,'units','meters' if mode=='actual_size' else 'unknown');ex=sub(canvas,'extent');lim=max(x['water_span_m'] for x in stats)*.85 if mode=='actual_size' else .85
 for k,v in [('xmin',-lim),('ymin',-lim),('xmax',lim),('ymax',lim)]:sub(ex,k,v)
 sub(canvas,'rotation',0);srs(sub(canvas,'destinationsrs'))
 props=sub(root,'properties');paths=sub(props,'Paths');sub(paths,'Absolute','false',type='bool')
 ET.indent(root);ET.ElementTree(root).write(GIS/(mode+'.qgs'),encoding='utf-8',xml_declaration=True)
 ET.parse(GIS/(mode+'.qgs'))
# Sources used for reference and for the actual measurements are clearly separated.
sources=[
 ('Measured geometry','OpenStreetMap / Overpass API','https://overpass-api.de/api/interpreter','sources/*_osm.json; exact requests in *_query.txt','Snapshot 2026-11-30 UTC / retrieved 2026-11-29 Chicago; contemporary data, not historical plans.'),
 ('British reference plan','National Trust: Stourhead','https://nt.global.ssl.fastly.net/binaries/content/assets/website/national/regions/wiltshire/places/stourhead/pdf/stourhead-map.pdf','sources/stourhead_visitor_map.pdf','Illustrated visitor plan; not used as a scale-accurate raster.'),
 ('British reference plan','National Trust: Stowe','https://nt.global.ssl.fastly.net/binaries/content/assets/website/national/regions/oxfordshire-buckinghamshire-berkshire/places/stowe-gardens/pdf/2022-bhh-map-updated-october.pdf','sources/stowe_visitor_map.pdf','2022 named download; illustrated visitor plan, not used for measurement.'),
 ('Japanese reference map','Bowdoin College: Saihō-ji','https://learn.bowdoin.edu/japanese-gardens/GardensPage/saijo-ji/saijo-ji.html','sources/saihoji_bowdoin_map.png','Published digital map; no historic survey date established. Not used for measurement.'),
 ('Japanese reference map','Bowdoin College: Katsura','https://learn.bowdoin.edu/japanese-gardens/GardensPage/katsura/katsura.html','sources/katsura_bowdoin_map.png','Published digital map; no historic survey date established. Not used for measurement.'),
 ('Site identification','Imperial Household Agency: Katsura','https://kyoto-gosho.kunaicho.go.jp/en/katsura-rikyu/','sources/katsura_official.html','Official site context, not measured geometry.'),
 ('Site identification','Saihō-ji official site','https://saihoji-kokedera.com/en/','','Official site context, not measured geometry.'),
 ('Data licence','OpenStreetMap copyright / ODbL','https://www.openstreetmap.org/copyright','','Derived OSM databases distributed under ODbL; published reference maps retain their respective copyrights.')]
with open(OUT/'sources.csv','w') as f:
 w=csv.writer(f);w.writerow(['role','publisher','url','local_file','note']);w.writerows(sources)
rows=''.join(f"<tr><td>{x['garden']}</td><td>{x['water_span_m']:.0f} m</td><td>{x['water_area_m2']/10000:.2f} ha</td><td>{x['water_relations']}</td></tr>" for x in stats)
scorerows=''.join(f"<tr><td>{x['garden_a']} / {x['garden_b']}</td><td>{x['north_up_centroid_iou']:.1%}</td><td>{x['north_up_bbox_center_iou']:.1%}</td><td>{x['second_garden_rotated_90deg_iou']:.1%}</td></tr>" for x in pairs)
sourcerows=''.join(f'<tr><td>{a}</td><td><a href="{c}">{b}</a></td><td>{html.escape(e)}</td></tr>' for a,b,c,d,e in sources)
report=f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Four-garden GIS comparison | Process and results</title>
<style>body{{max-width:1100px;margin:44px auto;padding:0 24px;color:#24362e;background:#fafbf8;font:17px/1.65 system-ui,sans-serif}}h1{{font-size:40px;line-height:1.15}}h2{{margin-top:44px;line-height:1.3}}h3{{margin-top:28px}}.lead{{font-size:21px}}.note{{padding:18px 22px;background:#e8efea;border-left:4px solid #547762}}img{{width:100%;height:auto;background:white}}table{{border-collapse:collapse;width:100%;font-size:15px;margin:20px 0}}th,td{{padding:12px;text-align:left;vertical-align:top;border-bottom:1px solid #d6dfd6}}th{{background:#e8efea}}a{{color:#176a77}}code,pre{{background:#edf0eb;font-size:14px}}pre{{padding:18px;white-space:pre-wrap}}.meta,figcaption{{font-size:14px;color:#647469}}li{{margin:8px 0}}@media print{{body{{font-size:11pt;margin:0;max-width:none}}h2{{break-after:avoid}}img,table{{break-inside:avoid}}}}</style>
<p class="meta">Research pilot • prepared 29 November 2026, America/Chicago</p>
<h1>Stourhead, Stowe, Saihō-ji and Katsura</h1><p class="lead">A reproducible GIS overlay of contemporary water outlines and nearby mapped paths.</p>
<p class="note"><strong>Outcome:</strong> All four sites have been mapped and overlaid at actual size and at equal maximum water span. This is a <strong>pond-centred comparison</strong>, not a reconstruction of complete historical gardens. The result identifies differences in scale and partial shape resemblance; it does not establish Japanese influence.</p>
<p><a href="gis/actual_size.qgs">Open actual-size QGIS project</a> · <a href="gis/normalised.qgs">Open normalised QGIS project</a> · <a href="figures/02_overlays.png">Full-resolution overlay</a></p>
<h2>1. What the maps show</h2><figure><img src="figures/01_four_garden_maps.png" alt="Four pond-centred maps"><figcaption>Each panel has its own metre scale. Water is coloured; pedestrian paths and steps are dark; roads and buildings are grey. Paths can include surrounding access routes, not only historic garden walks. Hatching marks areas beyond the original path-download box. Water relations can extend beyond that box because complete relation geometry was returned.</figcaption></figure>
<p>The selected water systems are Stourhead's Garden Lake; Stowe's Octagon Lake and Eleven Acre Lake together; Saihō-ji's Gold Pond; and Katsura's mapped principal pond. Smaller ponds, streams, the Katsura River and unrelated water bodies are excluded. Stowe's two-lake selection is a deliberate analytical choice, not an assertion that the entire garden is equivalent to one pond garden. Saihō-ji's upper dry garden and distant parts of the British estates are not represented by this pond-centred scope.</p>
<table><tr><th>Garden</th><th>Maximum water span</th><th>Mapped water area</th><th>OSM relation IDs</th></tr>{rows}</table>
<p class="meta">Measurements describe selected water geometry, not garden area. Maximum span is the greater of east–west width and north–south height; it is not the maximum diagonal diameter. Areas exclude mapped islands. Values are approximate map-derived measurements, not surveyed precision.</p>
<h2>2. The overlays</h2><img src="figures/02_overlays.png" alt="Actual size and normalised overlays">
<p><strong>Actual-size overlay:</strong> the selected British water systems are much larger than those in these two Japanese gardens. <strong>Normalised overlay:</strong> the outlines partially overlap, but their arms, islands and orientation differ. The common centre creates some overlap by construction. Nothing in this figure demonstrates a shared design source.</p>
<p>Stourhead's selected water span is about 6.0 times Saihō-ji's and 2.7 times Katsura's. These are water-span ratios, not ratios of complete garden size.</p>
<h2>3. How sensitive is the resemblance?</h2><img src="figures/03_pairwise_water.png" alt="Six pairwise water overlays">
<p>For an explicit description of overlap, I calculated intersection over union (IoU): shared water area divided by total combined water area after transformation. It runs from 0 to 1. It is <strong>not a percentage of design influence, a significance test, or a complete garden-similarity score</strong>.</p>
<table><tr><th>Pair</th><th>North up; water centroids</th><th>North up; bounding-box centres</th><th>Second garden rotated 90°</th></tr>{scorerows}</table>
<p>The baseline Stourhead–Saihō-ji and Stourhead–Katsura values are nearly equal (29.3% and 28.6%). Changing only the centre rule reverses their order (27.1% and 32.1%). This is a useful warning against selecting a “closest Japanese model” from this overlay. The 90° column is a predetermined sensitivity check, not a fitted best alignment. No rotation was applied to the main maps.</p>
<h2>4. The entire processing workflow</h2>
<ol>
<li><strong>Identify the gardens.</strong> The supplied screenshot identifies Saihō-ji and Katsura. These were combined with Stourhead and Stowe from the chat. The screenshot's radii were not used: they are not map scales or garden boundaries.</li>
<li><strong>Find and inspect source maps.</strong> Download the National Trust visitor-map PDFs and the Japanese maps published on Bowdoin College's garden pages. Render both British PDFs and inspect the map pages. They are illustrated visitor plans; simple raster overlay would introduce perspective and scale errors. The Japanese reference maps are also not established historical survey plans.</li>
<li><strong>Acquire comparable geographic geometry.</strong> Request OSM ways and water relations with geometry and edit metadata using the Overpass API. Save the original successful responses and exact queries. The OSM snapshots are dated 30 November UTC, which is 29 November in Chicago. Save checksums in <code>sources/audit.json</code>. These are current map snapshots, not dates of garden construction.</li>
<li><strong>Reconstruct water polygons.</strong> Join outer member ways of each selected multipolygon relation. Join inner rings separately and subtract them so islands remain holes. Check that the resulting geometries are closed, nonempty and valid. Store source relation IDs.</li>
<li><strong>Project each site into metres.</strong> Convert WGS84 longitude/latitude to a separate local azimuthal-equidistant projection centred near that garden. This avoids comparing angular degrees or using a Japan/UK-wide metre projection. Projection centres and exact formulas are in <code>build_comparison.py</code>. At these small extents projection distortion is minor relative to unquantified OSM mapping error.</li>
<li><strong>Define the comparison anchor.</strong> Compute the area-weighted centroid of the selected water union, excluding island holes. Let D = max(water bounding-box width, water bounding-box height).</li>
<li><strong>Select a consistent display window.</strong> Use a square of side 1.7D centred on the water centroid. Include mapped paths tagged <code>footway</code>, <code>path</code>, <code>steps</code> or <code>pedestrian</code>; omit highway areas from line analysis. Clip context features to both the display window and downloaded coverage. This square is not a garden boundary. Some paths are access routes outside the garden; service roads and other walkable carriage routes are not in the path class.</li>
<li><strong>Produce actual-size coordinates.</strong> For each vertex, subtract the water centroid: x′ = x − cx; y′ = y − cy. All sites now share an artificial origin but retain metre dimensions and north orientation.</li>
<li><strong>Produce normalised coordinates.</strong> Divide both translated coordinates by D: u = x′/D; v = y′/D. This uniform scaling preserves shape and aspect ratio. It does not equalise whole-garden dimensions. There is no stretching, mirroring or similarity-maximising rotation.</li>
<li><strong>Compare and check sensitivity.</strong> Plot individual maps, two four-way overlays and six pairwise water comparisons. Compute water IoU. Repeat the calculation with envelope-centre alignment and with a fixed 90° rotation of the second member of each pair. Do not treat these values as causal evidence.</li>
<li><strong>Export editable files.</strong> Save three GeoPackages: true WGS84 positions, translated metre coordinates, and dimensionless normalised coordinates. Each has 16 layers: four gardens × water, path, building and road. Save four geographic GeoJSONs, PNG/SVG figures, numerical CSVs and QGIS projects with relative paths.</li>
<li><strong>Validate and inspect.</strong> Reopen every GeoPackage layer with GDAL/Fiona, check geometry validity, parse the QGIS project XML, and visually inspect the generated PNG figures. QGIS desktop itself is not installed here, so the project files have not been opened in QGIS. If a project does not load in your QGIS version, its corresponding GeoPackage can be added directly.</li>
</ol>
<h2>5. Files and how to use them</h2>
<ul><li><code>gis/geographic.gpkg</code>: actual WGS84 locations. Use with ordinary basemaps. The UK and Japanese gardens correctly remain far apart.</li>
<li><code>gis/actual_size.qgs</code> and <code>gis/actual_size.gpkg</code>: an overlay in local comparison metres.</li>
<li><code>gis/normalised.qgs</code> and <code>gis/normalised.gpkg</code>: an overlay in dimensionless water-span units.</li>
<li><code>gis/*_geographic.geojson</code>: portable per-garden geographic layers.</li>
<li><code>figures/</code>: three figures as PNG and editable SVG.</li>
<li><code>measurements.csv</code>, <code>overlap_sensitivity.csv</code>, <code>sources.csv</code>, <code>validation.json</code>: measurements, sensitivity, sources and checks.</li>
<li>At the parent folder: <code>build_comparison.py</code>, <code>package_results.py</code>, <code>fetch_osm.py</code>, <code>requirements.txt</code>, and <code>sources/</code>.</li></ul>
<p>In QGIS, open either .qgs file and toggle the four garden groups or the water/path layers. For a cleaner comparison, turn off all paths. If importing the GeoPackages directly, preserve the local coordinate system on the two overlay files. <strong>Do not assign them EPSG:4326 or a real-world map location.</strong> They deliberately use artificial comparison coordinates.</p>
<h3>Reproduce from the saved inputs</h3><pre>python -m pip install -r requirements.txt
python build_comparison.py
python package_results.py</pre><p>Run from the extracted <code>garden_overlay</code> folder. No fresh downloads are needed. <code>fetch_osm.py</code> optionally refreshes the data, but that changes the snapshot and can change results. Reference-map downloads are retained as source files; they are not needed to recompute OSM geometry.</p>
<h2>6. Limits and implications for the research question</h2>
<p>This exercise demonstrates that an overlay is feasible without reconstructing trees, stones or sightlines. It establishes a contemporary spatial baseline. It cannot establish that an eighteenth-century designer saw, knew or copied a Japanese garden. It also does not reconstruct historical walks, visitor experience, concealment, terrain or planting.</p>
<p>OSM is community mapping: accuracy, detail and completeness vary. Successful polygon validation establishes usable topology, not historical or survey accuracy. No independent positional-error estimate was available. Detailed shoreline complexity and path-length rankings are therefore not interpreted. Path lengths in the raw table are a data audit only, not total historic walk lengths. Enlarged British context downloads failed; this is shown by hatched coverage margins rather than filled by inference.</p>
<p>To move from this pilot to a historical influence study, use dated plans for a specified phase, trace the same feature classes, document georeferencing control points and residuals, and identify plausible sources of transmission in inventories, library holdings and correspondence. Keep Chinese, Japanese and broadly labelled “Oriental” references distinct. The current overlays can guide which spatial features to investigate, but do not choose a source garden for you.</p>
<h2>7. Sources and attribution</h2><table><tr><th>Role</th><th>Source</th><th>Use and limitation</th></tr>{sourcerows}</table>
<p class="meta">Geometry and derived map data: © OpenStreetMap contributors, Open Database License (ODbL). Reference maps retain National Trust / respective publisher rights. They are retained for research reference, not relicensed as original work.</p></html>'''
(OUT/'PROCESS.html').write_text(report)
(BASE/'requirements.txt').write_text('numpy\nmatplotlib\nshapely>=2.0\npyproj>=3.6\nfiona>=1.9\n')
(BASE/'START_HERE.txt').write_text('Open output/PROCESS.html for results and the full method.\nOpen output/gis/actual_size.qgs or normalised.qgs in QGIS.\nAll sources and reproducible scripts are included.\nThis is a contemporary pond-centred pilot, not a historical influence test.\n')
# Manifest excludes the archive itself.
manifest={str(p.relative_to(BASE)):hashlib.sha256(p.read_bytes()).hexdigest() for p in BASE.rglob('*') if p.is_file() and p.suffix!='.zip' and p.name!='manifest.json'}
(BASE/'manifest.json').write_text(json.dumps(manifest,indent=2))
archive=BASE.parent/'four_gardens_GIS_comparison.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
 for p in BASE.rglob('*'):
  if p.is_file():z.write(p,arcname=str(p.relative_to(BASE.parent)))
print('Packaged',archive,archive.stat().st_size,'bytes')
