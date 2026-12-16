"""Saihō-ji: reconstruct the prior network and add sourced geographic layers.
Run with Python + numpy, matplotlib, shapely, pyproj, fiona, networkx, scipy.
All inputs are frozen in sources/. Never modifies the recovered original notebook.
"""
from pathlib import Path
import json, csv, hashlib, xml.etree.ElementTree as ET
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.path import Path as MPath
from matplotlib.patches import PathPatch, Patch
from matplotlib.lines import Line2D
from shapely.geometry import Polygon, LineString, Point, box, mapping, shape
from shapely.ops import unary_union, polygonize, transform
from shapely import make_valid
from shapely.geometry.polygon import orient
from pyproj import Transformer
import fiona, networkx as nx
from scipy.spatial.distance import pdist, squareform
BASE=Path(__file__).resolve().parent;OUT=BASE/'output';OUT.mkdir(exist_ok=True)
SRC=BASE/'sources';CRS=6674
TO=Transformer.from_crs(4326,CRS,always_xy=True);BACK=Transformer.from_crs(CRS,4326,always_xy=True)
raw=json.loads((SRC/'base_osm.json').read_text());old=json.loads((SRC/'original_network.json').read_text())
byid={(e['type'],e['id']):e for e in raw['elements']}
fs={f['id']:f for f in old['features']}
def parts(g,t):
 if g.is_empty:return []
 if g.geom_type==t:return [g]
 if hasattr(g,'geoms'):return [p for v in g.geoms for p in parts(v,t)]
 return []
def waygeom(e,poly=False):
 c=[TO.transform(p['lon'],p['lat']) for p in e['geometry']]
 return make_valid(Polygon(c)) if poly else LineString(c)
def relation(e):
 rings={r:[] for r in ['outer','inner']}
 for m in e['members']:
  if m['type']=='way' and m.get('geometry'):
   rings['inner' if m.get('role')=='inner' else 'outer'].append(LineString([TO.transform(v['lon'],v['lat']) for v in m['geometry'] if 'lon' in v]))
 outer=unary_union(list(polygonize(unary_union(rings['outer']))));inner=unary_union(list(polygonize(unary_union(rings['inner']))))
 assert not outer.is_empty
 return make_valid(outer.difference(inner))
# Five name/position-matched anchors. Their source points are approximate markers,
# not survey control points. H5 is withheld because its name differs between sources.
controls={'H1':384169867,'H2':384167657,'H3':384167662,'H4':387167111,'H6':384169868}
X=np.array([[fs[k]['x_px'],fs[k]['y_px'],1] for k in controls],float)
Y=np.array([list(waygeom(byid['way',v],True).centroid.coords)[0] for v in controls.values()])
M=np.linalg.lstsq(X,Y,rcond=None)[0];errors=np.linalg.norm(X@M-Y,axis=1)
controlrows=[]
for i,(k,oid) in enumerate(controls.items()):
 mask=np.arange(len(X))!=i;m=np.linalg.lstsq(X[mask],Y[mask],rcond=None)[0]
 controlrows.append(dict(feature=k,osm_way=oid,source_x_px=X[i,0],source_y_px=X[i,1],target_easting=Y[i,0],target_northing=Y[i,1],fit_residual_m=float(errors[i]),leave_one_out_error_m=float(np.linalg.norm(X[i]@m-Y[i]))))
AFFINE=lambda x,y:np.array([x,y,1.])@M
h5pred=AFFINE(fs['H5']['x_px'],fs['H5']['y_px']);h5target=np.array(waygeom(byid['way',385521149],True).centroid.coords[0]);h5error=float(np.linalg.norm(h5pred-h5target))
# Fit is for overlay only; prior proximity analysis continues to use original pixels/scale.
footprint=waygeom(byid['way',218470281],True)
x0,y0,x1,y1=footprint.bounds
extent=box(x0-20,y0-40,x1+40,y1+20)
LAYERS={}
def add(layer,geom,fid,name='',source='',status='',**kwargs):
 if geom.is_empty:return
 assert geom.is_valid,(layer,fid)
 props=dict(id=str(fid),name=name,source=source,status=status,**kwargs)
 LAYERS.setdefault(layer,[]).append({'type':'Feature','geometry':mapping(geom),'properties':props})
add('site_boundary',footprint,'site','OSM temple precinct','https://www.openstreetmap.org/way/218470281','Mapped modern precinct; not a historical garden boundary')
# Complete pond multipolygon, retaining island holes.
pond=relation(byid['relation',5734670]);add('water',pond,'r5734670','Gold Pond / connected pond system','https://www.openstreetmap.org/relation/5734670','Modern OSM outline; source P1/P2 labels retained separately')
for i,p in enumerate(parts(pond,'Polygon')):
 for j,hole in enumerate(p.interiors):add('land_in_water',Polygon(hole),f'island_{i}_{j}','Mapped land within pond','OSM relation 5734670','Derived from interior rings; no claim of isolation')
for e in raw['elements']:
 if e['type']!='way' or not e.get('geometry'):continue
 t=e.get('tags',{});oid=e['id'];url=f'https://www.openstreetmap.org/way/{oid}';name=t.get('name:en',t.get('name',''))
 closed=e['geometry'][0]==e['geometry'][-1]
 if t.get('natural')=='water' and closed:
  g=waygeom(e,True).intersection(extent)
  if not g.is_empty and g.intersection(pond).area<.5*g.area:add('water',g,'w'+str(oid),name or 'Mapped small pond',url,'Modern OSM outline')
 if t.get('building') and closed:
  g=waygeom(e,True).intersection(extent)
  if not g.is_empty:add('architecture',g,'w'+str(oid),name or 'Unnamed mapped building',url,'Modern mapped footprint; not a historic reconstruction',building=t['building'])
 if t.get('highway'):
  g=waygeom(e).intersection(extent)
  if g.is_empty:continue
  typ='mapped_paths' if t['highway'] in ['footway','path','steps','pedestrian'] else 'roads'
  add(typ,g,'w'+str(oid),name or t['highway'],url,'OSM access may be restricted; not an approved visitor itinerary',access=t.get('access','unknown'),highway=t['highway'])
  if t.get('bridge') and t['bridge']!='no':add('mapped_bridges',g,'w'+str(oid),name or 'Mapped bridge',url,'Modern OSM bridge',access=t.get('access','unknown'))
# Earlier saved full OSM extract supplies missing hydrography, no invented river width.
r=ET.parse(SRC/'prior_osm_extract.osm').getroot();nd={n.attrib['id']:(float(n.attrib['lon']),float(n.attrib['lat'])) for n in r.findall('node')}
for w in r.findall('way'):
 t={v.attrib['k']:v.attrib['v'] for v in w.findall('tag')}
 if not t.get('waterway'):continue
 refs=[n.attrib['ref'] for n in w.findall('nd')];assert all(n in nd for n in refs)
 g=LineString([TO.transform(*nd[n]) for n in refs]).intersection(extent)
 if g.is_empty:continue
 oid=w.attrib['id'];add('river' if t['waterway']=='river' else 'streams',g,'w'+oid,t.get('name:en',t.get('name','Mapped '+t['waterway'])),'https://www.openstreetmap.org/way/'+oid,'Centreline only; width not surveyed; from earlier saved OSM extract',waterway=t['waterway'],osm_version=w.attrib.get('version',''),osm_timestamp=w.attrib.get('timestamp',''))
# All original route IDs retained. Original open chain, and later requested closure distinguished.
xy=np.array([AFFINE(n['x_px'],n['y_px']) for n in old['route_nodes']]);xyold=np.array([[n['x_px'],n['y_px']] for n in old['route_nodes']])
for i,n in enumerate(old['route_nodes']):add('route_nodes',Point(xy[i]),n['id'],n['id'],'Original network.json / source figure 6','Approximate registered diagram point; analyst ID',order=i+1,original_chord_m=n['cumulative_chord_m'])
for i in range(len(xy)-1):add('study_route',LineString(xy[i:i+2]),f"{old['route_nodes'][i]['id']}-{old['route_nodes'][i+1]['id']}",'Prior digitised study route','Original network.json','Straight chord between original markers; not a surveyed path',from_id=old['route_nodes'][i]['id'],to_id=old['route_nodes'][i+1]['id'])
add('inferred_closure',LineString([xy[-1],xy[0]]),'V50-V01','Previously requested closing chord','prior_closed_route.json','Inferred straight chord; not verified walking geometry',from_id='V50',to_id='V01')
# Source annotations categorised without conflating them with gaze or confirmed eye-catchers.
category={'structure':'architecture_markers','bridge':'bridge_markers','pond object':'focal_objects','variation':'visual_change_markers','plant':'plant_examples','path annotation':'path_annotations','pond':'water_labels','island':'water_labels'}
feature_rows=[]
for f in old['features']:
 g=Point(AFFINE(f['x_px'],f['y_px']));layer=category[f['type']]
 status='Approximate source-plan annotation; visibility and visual salience unknown'
 if f['type'] in ['variation','plant','path annotation']:status='Schematic annotation anchor, not surveyed object or full inventory'
 if f['id']=='H5':status+='; source calls it Tanhoku-tei, nearby OSM building is labelled Kyuhokutei; identity not resolved'
 add(layer,g,f['id'],f['name'],'Shen et al. source figure / prior manual digitisation',status,source_code=f.get('source_code',f['id']),feature_type=f['type'])
 feature_rows.append(dict(id=f['id'],name=f['name'],layer=layer,source_x_px=f['x_px'],source_y_px=f['y_px'],easting=g.x,northing=g.y,longitude=BACK.transform(g.x,g.y)[0],latitude=BACK.transform(g.x,g.y)[1],status=status))
# Reproduce the original viewpoint similarity network, keeping its original distance convention.
selected=[f'H{i}' for i in range(1,8)]+[f'B{i}' for i in range(1,7)]+['P1Q1','P2Q2','P2Q3']
dm=old['distance_matrix'];indexes=[dm['column_ids'].index(k) if 'column_ids' in dm else dm['col_ids'].index(k) for k in selected]
D=np.array(dm['values'])[:,indexes];types=[fs[k]['type'] for k in selected]
counts={t:types.count(t) for t in set(types)};weights=np.array([1/(len(counts)*counts[t]) for t in types]);delta=squareform(pdist(D*np.sqrt(weights)))
G=nx.Graph();G.add_nodes_from([n['id'] for n in old['route_nodes']]);arc=np.array([n['cumulative_chord_m'] for n in old['route_nodes']])
for i,n in enumerate(old['route_nodes']):
 for j in [j for j in np.argsort(delta[i],kind='stable') if j!=i][:3]:
  if delta[i,j]<=15:
   G.add_edge(n['id'],old['route_nodes'][j]['id'],profile_difference_m=float(delta[i,j]),weight=float(1/(1+delta[i,j])),nonlocal_route=bool(abs(arc[i]-arc[j])>=50))
index={n['id']:i for i,n in enumerate(old['route_nodes'])}
for a,b,attrs in G.edges(data=True):add('proximity_similarity',LineString([xy[index[a]],xy[index[b]]]),a+'_'+b,'Prior proximity-profile similarity','Original notebook: k=3; RMS ≤15 m; equal-category weights','Not a path, sightline or observed visual similarity',from_id=a,to_id=b,**attrs)
nx.write_graphml(G,OUT/'prior_similarity.graphml')
# Export true projected GIS and WGS84 GeoJSON; no artificial EPSG assignments.
gpkg=OUT/'saihoji_multilayer.gpkg'
if gpkg.exists():gpkg.unlink()
for layer,features in LAYERS.items():
 keys=sorted({k for f in features for k in f['properties']})
 schema={'geometry':'Unknown','properties':{k:'str' for k in keys}}
 with fiona.open(gpkg,'w',driver='GPKG',layer=layer,crs='EPSG:6674',schema=schema) as dst:
  for f in features:dst.write({'geometry':f['geometry'],'properties':{k:str(f['properties'].get(k,'')) for k in keys}})
geo={'type':'FeatureCollection','features':[]}
for layer,features in LAYERS.items():
 for f in features:geo['features'].append({'type':'Feature','geometry':mapping(transform(BACK.transform,shape(f['geometry']))),'properties':dict(f['properties'],layer=layer)})
(OUT/'saihoji_layers.geojson').write_text(json.dumps(geo,ensure_ascii=False))
for file,rows in [('feature_register.csv',feature_rows),('alignment_control_points.csv',controlrows)]:
 with open(OUT/file,'w') as f:w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
# Scientific map output; physical coordinates, scale bar and north arrow.
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'svg.fonttype':'none'})
origin=np.array(pond.centroid.coords[0]);bounds=np.array(extent.bounds)-np.tile(origin,2)
COL={'water':'#a9dce4','river':'#267caa','streams':'#5294b0','architecture':'#b5aba0','mapped_paths':'#c4b9a7','study_route':'#a83942','focal_objects':'#bb791c','visual_change_markers':'#8661a4','plant_examples':'#437d54'}
def draw(ax,g,fill='none',edge='#888888',lw=1,alpha=1,ls='-',z=1):
 for p in parts(g,'Polygon'):
  p=orient(p,1);vs=[];cs=[]
  for ring in [p.exterior]+list(p.interiors):
   c=np.array(ring.coords)-origin;vs.extend(c);cs.extend([MPath.MOVETO]+[MPath.LINETO]*(len(c)-2)+[MPath.CLOSEPOLY])
  ax.add_patch(PathPatch(MPath(vs,cs),facecolor=fill,edgecolor=edge,lw=lw,alpha=alpha,linestyle=ls,zorder=z))
 for l in parts(g,'LineString'):
  a=np.array(l.coords)-origin;ax.plot(*a.T,color=edge,lw=lw,alpha=alpha,ls=ls,zorder=z)
def drawlayer(ax,name,**kw):
 for f in LAYERS.get(name,[]):draw(ax,shape(f['geometry']),**kw)
def baseplot(ax):
 drawlayer(ax,'site_boundary',fill='#f1f4ec',edge='#bec9b7',lw=.8,z=0)
 drawlayer(ax,'roads',edge='#ddddda',lw=1,z=1)
 drawlayer(ax,'water',fill=COL['water'],edge='#65a4b8',lw=.8,z=2)
 drawlayer(ax,'land_in_water',fill='#e4ecd9',edge='#8fac94',lw=.6,z=3)
 drawlayer(ax,'river',edge=COL['river'],lw=2,z=3)
 drawlayer(ax,'streams',edge=COL['streams'],lw=1,z=3)
 drawlayer(ax,'architecture',fill=COL['architecture'],edge='#8b8279',lw=.6,z=4)
 drawlayer(ax,'mapped_paths',edge=COL['mapped_paths'],lw=1.1,z=4)
 drawlayer(ax,'mapped_bridges',edge='#6a665f',lw=2,z=5)
 drawlayer(ax,'study_route',edge=COL['study_route'],lw=1.7,z=6)
 drawlayer(ax,'inferred_closure',edge=COL['study_route'],lw=1.6,ls='--',z=6)
 ax.set(xlim=(bounds[0],bounds[2]),ylim=(bounds[1],bounds[3]),xlabel='East from pond centroid / metres',ylabel='North from pond centroid / metres');ax.set_aspect('equal');ax.grid(alpha=.15,lw=.5)
 for sp in ax.spines.values():sp.set_color('#d5d9d1')
 ax.annotate('N',xy=(.95,.96),xytext=(.95,.84),xycoords='axes fraction',ha='center',arrowprops={'arrowstyle':'-|>','color':'#354739'},fontsize=12)
 bx=bounds[0]+15;by=bounds[1]+13;ax.plot([bx,bx+50],[by,by],color='#354739',lw=3);ax.text(bx+25,by+3,'50 m',ha='center',fontsize=9)
# Main annotated map with feature key outside map, so geometry stays readable.
fig=plt.figure(figsize=(15,10.7));ax=fig.add_axes([.06,.13,.63,.73]);keyax=fig.add_axes([.73,.16,.25,.70]);keyax.axis('off')
fig.text(.06,.955,'Saihō-ji | water, route and focal features',fontsize=23,weight='bold');fig.text(.06,.91,'Recovered 50-point study route registered to mapped geography • modern context, source-plan annotations',fontsize=12,color='#536653')
baseplot(ax)
for i,(x,y) in enumerate(xy-origin):
 ax.scatter(x,y,s=9,color=COL['study_route'],edgecolor='white',linewidth=.3,zorder=7)
 if i==0 or (i+1)%5==0:ax.annotate(f'V{i+1:02}',(x,y),xytext=(4,4),textcoords='offset points',fontsize=6.5,color='#8a2730',zorder=10)
for layer,marker,color in [('architecture_markers','s','#4c4743'),('bridge_markers','s','#6e665d'),('focal_objects','*','#bb791c'),('visual_change_markers','D','#8661a4')]:
 for f in LAYERS[layer]:
  fid=f['properties']['id'];p=np.array(shape(f['geometry']).coords[0])-origin
  if layer=='architecture_markers' and fid not in [f'H{i}' for i in range(1,8)]:continue
  ax.scatter(*p,s=65 if marker=='*' else 24,marker=marker,color=color,facecolors='none' if layer=='visual_change_markers' else color,linewidths=.8,zorder=8)
  ax.annotate(fid,p,xytext=(5,4),textcoords='offset points',fontsize=7.5,color=color,zorder=10,bbox=dict(facecolor='white',alpha=.7,edgecolor='none',pad=.5))
# River labelled using a point on the real geometry.
rivergeom=unary_union([shape(f['geometry']) for f in LAYERS['river']]);rp=rivergeom.interpolate(.7,normalized=True);ax.annotate('Saihō-ji River',(rp.x-origin[0],rp.y-origin[1]),xytext=(-45,-15),textcoords='offset points',color=COL['river'],fontsize=9,arrowprops={'arrowstyle':'-','color':COL['river']})
handles=[Patch(facecolor=COL['water'],edgecolor='#65a4b8',label='Ponds / water area'),Line2D([0],[0],color=COL['river'],lw=2,label='River / stream centrelines'),Patch(facecolor=COL['architecture'],label='Mapped building footprints'),Line2D([0],[0],color=COL['mapped_paths'],lw=2,label='Other mapped paths'),Line2D([0],[0],color=COL['study_route'],lw=2,label='Prior study route'),Line2D([0],[0],color=COL['study_route'],ls='--',label='Inferred V50–V01 closure'),Line2D([0],[0],marker='*',color=COL['focal_objects'],ls='',ms=9,label='Source focal-object markers'),Line2D([0],[0],marker='D',color=COL['visual_change_markers'],markerfacecolor='none',ls='',label='Source change annotations')]
keyax.legend(handles=handles,loc='upper left',frameon=False,fontsize=10,labelspacing=.8,borderaxespad=0)
keyax.text(0,.57,'Original feature IDs',weight='bold',fontsize=12)
labels=['H1  Kanno-do / Kannon-dō','H2  Shoan-do tea house','H3  Shonan-tei tea house','H4  Chinjyu-do','H5  Tanhoku-tei*','H6  Kojyo-kan / Kōjōkan','H7  Side door','B1–B6  Source bridge markers','P1Q1  Yodomari stone','P2Q2  Boat marker','P2Q3  Stones in pond','O1  Water-change annotations','O2  Tree-change annotation','O3  Wall-change annotation']
for i,t in enumerate(labels):keyax.text(0,.53-i*.029,t,fontsize=9.5)
keyax.text(0,.065,'*Nearby OSM footprint is named\nKyuhokutei; identity needs checking.',fontsize=8.5,color='#6b6157')
fig.text(.06,.075,'Markers are approximate diagram annotations, not observed gaze or verified sightlines. River width is not represented.',fontsize=10)
fig.text(.06,.045,f'Alignment fit RMS {np.sqrt(np.mean(errors**2)):.1f} m; leave-one-out error up to {max(v["leave_one_out_error_m"] for v in controlrows):.1f} m. These are fit diagnostics, not survey accuracy.',fontsize=9,color='#536653')
fig.text(.06,.02,'Sources: prior digitisation of Shen et al. (2024), Fig. 6; © OpenStreetMap contributors (ODbL). Original data preserved.',fontsize=9,color='#536653')
fig.savefig(OUT/'saihoji_multilayer_map.png',dpi=190,facecolor='white');fig.savefig(OUT/'saihoji_multilayer_map.svg',facecolor='white');plt.close(fig)
# Companion network rendering preserves prior edge meanings.
fig,ax=plt.subplots(figsize=(11,9));fig.subplots_adjust(top=.86,bottom=.15);baseplot(ax)
for f in LAYERS['proximity_similarity']:
 a=f['properties'];draw(ax,shape(f['geometry']),edge='#66519a' if a['nonlocal_route'] else '#478c94',lw=1.0 if a['nonlocal_route'] else .7,alpha=.65,z=5)
ax.scatter(*(xy-origin).T,s=14,color=COL['study_route'],edgecolor='white',linewidth=.4,zorder=8)
fig.suptitle('Prior viewpoint network in its garden context',fontsize=19,y=.97,weight='bold');fig.text(.08,.91,'Proximity-profile edges • original k=3 / RMS ≤15 m rule • not visibility',fontsize=12,color='#536653')
fig.text(.08,.075,f'{G.number_of_nodes()} nodes · {G.number_of_edges()} similarity edges. Purple links span ≥50 m along the original open-chain itinerary.',fontsize=10)
fig.text(.08,.04,'Water, river, buildings and paths are geographic context. © OpenStreetMap contributors; source plan: Shen et al. (2024).',fontsize=9)
fig.savefig(OUT/'saihoji_network_context.png',dpi=180,facecolor='white');fig.savefig(OUT/'saihoji_network_context.svg',facecolor='white');plt.close(fig)
report={'original_notebook':'/Users/guyuanoo/Desktop/garden/garden_distance_analysis.ipynb','original_data':'/Users/guyuanoo/Desktop/garden/garden_network.json','source_plan':'/Users/guyuanoo/Desktop/garden/DataArchive/tabe_a_2229413_f0006_b.jpg','source_doi':'https://doi.org/10.1080/13467581.2023.2229413','crs':'EPSG:6674 JGD2011 / Japan Plane Rectangular CS VI','affine_pixel_to_projected':M.tolist(),'fit_RMS_m':float(np.sqrt(np.mean(errors**2))),'max_leave_one_out_m':max(v['leave_one_out_error_m'] for v in controlrows),'H5_withheld_position_error_m':h5error,'control_points':controlrows,'layer_counts':{k:len(v) for k,v in LAYERS.items()},'prior_similarity_edges':G.number_of_edges(),'prior_route_nodes':50,'original_route_edges':49,'inferred_closure_edges':1,'context_snapshot_UTC':raw['osm3s']['timestamp_osm_base'],'older_river_source':'Saved OSM XML; acquisition time not recorded; element timestamps retained','scope':'Modern map context + registered schematic annotations; not a historical reconstruction or visibility analysis','source_checksums':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in SRC.iterdir() if p.is_file()}}
# Round-trip QA.
for layer in fiona.listlayers(gpkg):
 with fiona.open(gpkg,layer=layer) as s:
  rows=list(s);assert len(rows)==len(LAYERS[layer]);assert all(shape(f['geometry']).is_valid for f in rows)
report['validation']='All GeoPackage layers reopened, feature counts and geometries checked; original 50 route nodes and all 37 annotations preserved.'
(OUT/'provenance.json').write_text(json.dumps(report,indent=2,ensure_ascii=False));(OUT/'projected_layers.json').write_text(json.dumps(LAYERS,ensure_ascii=False))
print(json.dumps({k:report[k] for k in ['fit_RMS_m','max_leave_one_out_m','H5_withheld_position_error_m','layer_counts','prior_similarity_edges','validation']},indent=2,ensure_ascii=False))
