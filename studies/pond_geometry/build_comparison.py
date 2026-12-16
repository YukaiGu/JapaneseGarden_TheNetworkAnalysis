"""Reproduce a modern OSM garden-map comparison. See PROCESS.html for scope."""
from pathlib import Path
import json, math, csv, itertools, hashlib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch
from matplotlib.path import Path as MPath
from matplotlib.lines import Line2D
import shapely
from shapely.geometry import Polygon, MultiPolygon, LineString, mapping, shape, box
from shapely.ops import unary_union, polygonize, transform
from shapely.affinity import translate, scale, rotate
from pyproj import CRS, Transformer
import fiona
BASE=Path(__file__).resolve().parent
OUT=BASE/'output'; OUT.mkdir(exist_ok=True)
GIS=OUT/'gis';GIS.mkdir(exist_ok=True)
FIG=OUT/'figures';FIG.mkdir(exist_ok=True)
CONFIG={
 'stourhead':dict(name='Stourhead',color='#2274a5',water=[1431358],lat=51.106,lon=-2.327),
 'stowe':dict(name='Stowe',color='#c56626',water=[1852749,9285012],lat=52.028,lon=-1.015),
 'saihoji':dict(name='Saihō-ji',color='#288365',water=[5734670],lat=34.9924,lon=135.6845),
 'katsura':dict(name='Katsura',color='#8756ac',water=[7889727],lat=34.984,lon=135.710),
}
# No tree/rock reconstruction. Study window is a reproducible geometric crop,
# NOT a historic garden boundary. Roads and buildings are context only.
PATH_TYPES={'footway','path','steps','pedestrian'}
AUDIT=[]
def coords(a):return [(v['lon'],v['lat']) for v in a if 'lon' in v]
def relation_polygon(e):
 outer=[];inner=[]
 for m in e['members']:
  if m['type']=='way' and m.get('geometry'):
   c=coords(m['geometry'])
   if len(c)>1:(inner if m.get('role')=='inner' else outer).append(LineString(c))
 po=unary_union(list(polygonize(unary_union(outer))))
 pi=unary_union(list(polygonize(unary_union(inner)))) if inner else Polygon()
 assert not po.is_empty, f"Unclosed relation {e['id']}"
 return shapely.make_valid(po.difference(pi))
def parts(g,kind):
 if g.is_empty:return []
 if g.geom_type==kind:return [g]
 if hasattr(g,'geoms'):return [v for s in g.geoms for v in parts(s,kind)]
 return []
def draw(ax,g,color,fill=False,lw=1,alpha=1,z=2):
 for p in parts(g,'Polygon'):
  rings=[p.exterior]+list(p.interiors)
  verts=[];codes=[]
  # Orient hole rings explicitly so the nonzero fill rule preserves islands.
  p=shapely.geometry.polygon.orient(p,sign=1)
  for r in [p.exterior]+list(p.interiors):
   c=list(r.coords);verts+=c;codes += [MPath.MOVETO]+[MPath.LINETO]*(len(c)-2)+[MPath.CLOSEPOLY]
  ax.add_patch(PathPatch(MPath(verts,codes),facecolor=color if fill else 'none',edgecolor=color,lw=lw,alpha=alpha,zorder=z))
 for l in parts(g,'LineString'):
  x,y=l.xy;ax.plot(x,y,color=color,lw=lw,alpha=alpha,zorder=z)
def style(ax,unit='m'):
 ax.set_aspect('equal');ax.grid(color='#e7e8e6',lw=.5,zorder=0)
 ax.tick_params(labelsize=8,colors='#65716c');ax.set_xlabel('East / '+unit,fontsize=9);ax.set_ylabel('North / '+unit,fontsize=9)
 for s in ax.spines.values():s.set_color('#d6dcd8')
 ax.annotate('N',xy=(.95,.95),xytext=(.95,.83),xycoords='axes fraction',ha='center',fontsize=9,arrowprops={'arrowstyle':'->','color':'#4d5953'})
def savefig(fig,name):
 fig.savefig(FIG/(name+'.png'),dpi=180,facecolor='#ffffff');fig.savefig(FIG/(name+'.svg'),facecolor='#ffffff');plt.close(fig)
DATA={};stats=[]
for key,cfg in CONFIG.items():
 src=BASE/'sources'/f'{key}_osm.json';raw=json.loads(src.read_text())
 els=raw['elements'];byid={(e['type'],e['id']):e for e in els}
 project=Transformer.from_crs(4326,CRS.from_proj4(f"+proj=aeqd +lat_0={cfg['lat']} +lon_0={cfg['lon']} +datum=WGS84 +units=m"),always_xy=True)
 inverse=Transformer.from_crs(project.target_crs,4326,always_xy=True)
 waters=[relation_polygon(byid['relation',i]) for i in cfg['water']]
 water=transform(project.transform,unary_union(waters))
 assert water.is_valid and water.area>100
 cx,cy=water.centroid.coords[0]; xmin,ymin,xmax,ymax=water.bounds;D=max(xmax-xmin,ymax-ymin)
 crop=box(cx-.85*D,cy-.85*D,cx+.85*D,cy+.85*D)
 qtext=(BASE/'sources'/f'{key}_query.txt').read_text()
 import re
 bb=tuple(map(float,re.search(r'\((-?[0-9.]+,-?[0-9.]+,-?[0-9.]+,-?[0-9.]+)\)',qtext).group(1).split(',')))
 geographic_crop=transform(inverse.transform,crop)
 coverage=transform(project.transform,box(bb[1],bb[0],bb[3],bb[2]))
 missing=crop.difference(coverage)
 features=[]
 for e in els:
  if e['type']!='way' or not e.get('geometry'):continue
  t=e.get('tags',{});c=coords(e['geometry'])
  if len(c)<2:continue
  typ='path' if t.get('highway') in PATH_TYPES and t.get('area')!='yes' else 'road' if t.get('highway') and t.get('area')!='yes' else 'building' if t.get('building') and len(c)>3 and c[0]==c[-1] else None
  if not typ:continue
  geom=Polygon(c) if typ=='building' else LineString(c)
  geom=transform(project.transform,shapely.make_valid(geom)).intersection(crop).intersection(coverage)
  if geom.is_empty:continue
  for part in parts(geom,'Polygon' if typ=='building' else 'LineString'):
   features.append((typ,part,dict(osm_id=str(e['id']),osm_type='way',name=t.get('name:en',t.get('name','')),highway=t.get('highway',''),access=t.get('access',''),version=str(e.get('version','')),timestamp=e.get('timestamp',''))))
 path=unary_union([g for typ,g,p in features if typ=='path'])
 center=lambda g:translate(g,-cx,-cy)
 norm=lambda g:scale(center(g),xfact=1/D,yfact=1/D,origin=(0,0))
 DATA[key]=dict(cfg=cfg,water=water,path=path,features=features,center=center,normalize=norm,D=D,crop=crop,cx=cx,cy=cy,inverse=inverse,projection=project.target_crs,water_members=waters)
 # Capture transforms now: lambdas evaluated only in this iteration; store transformed data.
 DATA[key]['missing']=center(missing);DATA[key]['center_water']=center(water);DATA[key]['normal_water']=norm(water)
 DATA[key]['center_features']=[(t,center(g),p) for t,g,p in features]
 DATA[key]['normal_features']=[(t,norm(g),p) for t,g,p in features]
 lon0,lat0=inverse.transform(cx,cy)
 stats.append(dict(garden=cfg['name'],key=key,water_area_m2=round(water.area,2),water_span_m=round(D,2),water_width_m=round(xmax-xmin,2),water_height_m=round(ymax-ymin,2),window_side_m=round(1.7*D,2),mapped_path_length_in_window_m=round(path.length,2),path_pieces=sum(t=='path' for t,g,p in features),water_centroid_lon=lon0,water_centroid_lat=lat0,osm_snapshot=raw['osm3s']['timestamp_osm_base'],water_relations=';'.join(map(str,cfg['water']))))
 AUDIT.append(dict(file=str(src.relative_to(BASE)),sha256=hashlib.sha256(src.read_bytes()).hexdigest(),elements=len(els),invalid_water=False,query_file=f'sources/{key}_query.txt'))
# GeoPackage exports: keep real geographic coordinates separate from artificial overlays.
crs_m='LOCAL_CS["Garden comparison - translated metres, not geographic",LOCAL_DATUM["Water centroid origin",0],UNIT["metre",1],AXIS["East",EAST],AXIS["North",NORTH]]'
crs_n='LOCAL_CS["Garden comparison - dimensionless water span",LOCAL_DATUM["Water centroid origin",0],UNIT["normalised unit",1],AXIS["East",EAST],AXIS["North",NORTH]]'
properties={'garden':'str','kind':'str','osm_id':'str','osm_type':'str','name':'str','highway':'str','access':'str','version':'str','timestamp':'str'}
for mode in ['geographic','actual_size','normalised']:
 filename=GIS/(mode+'.gpkg')
 if filename.exists():filename.unlink()
 for key,d in DATA.items():
  cfg=d['cfg']
  if mode=='geographic':
   geom=transform(d['inverse'].transform,d['water']);features=[(t,transform(d['inverse'].transform,g),p) for t,g,p in d['features']];crs=CRS.from_epsg(4326).to_wkt()
  else:
   geom=d['center_water' if mode=='actual_size' else 'normal_water'];features=d['center_features' if mode=='actual_size' else 'normal_features'];crs=crs_m if mode=='actual_size' else crs_n
  for typ in ['water','path','building','road']:
   rows=[(geom,dict(osm_id=';'.join(map(str,cfg['water'])),osm_type='relation',name='Selected principal water system'))] if typ=='water' else [(g,p) for t,g,p in features if t==typ]
   with fiona.open(filename,'w',driver='GPKG',layer=f'{key}_{typ}',schema={'geometry':'Unknown','properties':properties},crs_wkt=crs) as sink:
    for g,p in rows:
     props={k:'' for k in properties};props.update(p);props.update(garden=cfg['name'],kind=typ)
     sink.write(dict(geometry=mapping(g),properties=props))
  if mode=='geographic':
   fc={'type':'FeatureCollection','features':[{'type':'Feature','geometry':mapping(geom),'properties':{'garden':cfg['name'],'kind':'water'}}]+[{'type':'Feature','geometry':mapping(g),'properties':dict(p,garden=cfg['name'],kind=t)} for t,g,p in features]}
   (GIS/f'{key}_geographic.geojson').write_text(json.dumps(fc,ensure_ascii=False))
# Four individual maps, identical relative crop, independent physical scales.
plt.rcParams.update({'font.family':'DejaVu Sans','axes.titleweight':'bold'})
fig,axes=plt.subplots(2,2,figsize=(13,12));fig.subplots_adjust(top=.89,bottom=.10,hspace=.32,wspace=.25)
fig.suptitle('Four gardens: pond-centred map extracts',x=.075,y=.985,ha='left',fontsize=23,fontweight='bold')
fig.text(.075,.935,'Contemporary OpenStreetMap data • North up • Each panel has its own metre scale',fontsize=12,color='#52625a')
for ax,(key,d) in zip(axes.flat,DATA.items()):
 cfg=d['cfg'];D=d['D']
 for t,g,p in d['center_features']:
  draw(ax,g,'#d7dad6' if t!='path' else '#34483f',fill=t=='building',lw=.7 if t!='path' else 1.2,alpha=.9,z=1 if t!='path' else 3)
 for m in parts(d['missing'],'Polygon'):
  ax.fill(*m.exterior.xy,facecolor='#f0eeeb',edgecolor='#d8d2c9',hatch='///',lw=0,zorder=0)
 draw(ax,d['center_water'],cfg['color'],fill=True,alpha=.28,lw=1.2);draw(ax,d['center_water'],cfg['color'],lw=1)
 ax.set_xlim(-.85*D,.85*D);ax.set_ylim(-.85*D,.85*D);style(ax)
 ax.set_title(f"{cfg['name']}  |  water span {D:.0f} m",loc='left',fontsize=13,pad=12)
fig.text(.075,.048,'Coloured areas: selected water system, with mapped islands removed. Dark lines: mapped paths/steps (including outside access). Grey: roads/buildings.',fontsize=9)
fig.text(.075,.028,'Frames are study crops, not garden boundaries. Hatching: beyond path-download coverage. © OpenStreetMap contributors, ODbL.',fontsize=10,color='#52625a')
savefig(fig,'01_four_garden_maps')
# Two overlays.
fig,axes=plt.subplots(1,2,figsize=(14,8));fig.subplots_adjust(top=.79,bottom=.16,wspace=.25)
fig.suptitle('How the four layouts overlap',x=.07,y=.985,ha='left',fontsize=24,fontweight='bold')
fig.text(.07,.92,'Water centroids aligned • North up • No rotation, mirroring or fitting to maximise similarity',fontsize=12,color='#52625a')
for ax,mode in zip(axes,['center','normal']):
 for key,d in DATA.items():
  cfg=d['cfg'];water=d[mode+'_water'];feats=d['center_features' if mode=='center' else 'normal_features']
  for t,g,p in feats:
   if t=='path':draw(ax,g,cfg['color'],lw=.65,alpha=.40,z=2)
  draw(ax,water,cfg['color'],fill=True,lw=1.3,alpha=.16,z=3);draw(ax,water,cfg['color'],lw=1.3,z=4)
 limit=.85*max(d['D'] for d in DATA.values()) if mode=='center' else .85
 ax.set_xlim(-limit,limit);ax.set_ylim(-limit,limit);style(ax,'m' if mode=='center' else 'water-span units')
 ax.set_title('A  Actual physical size' if mode=='center' else 'B  Equal maximum water span',loc='left',fontsize=14,pad=12)
 ax.plot(0,0,'+',color='#202e26',ms=8,zorder=5)
fig.legend([Line2D([0],[0],color=d['cfg']['color'],lw=3) for d in DATA.values()],[d['cfg']['name'] for d in DATA.values()],loc='upper center',bbox_to_anchor=(.5,.88),ncol=4,frameon=False)
fig.text(.07,.07,'Normalisation makes the longest north–south/east–west water extent equal to 1. It does not equalise entire garden sizes.',fontsize=11)
fig.text(.07,.04,'Present-day map comparison only. Overlap is sensitive to water selection and alignment; it is not evidence of historical influence.',fontsize=10,color='#52625a')
fig.text(.07,.015,'Map geometry © OpenStreetMap contributors, ODbL. Path coverage is incomplete; see the individual maps.',fontsize=8,color='#52625a')
savefig(fig,'02_overlays')
# Pairwise water-only comparisons; scores are descriptive, not hypothesis tests.
pairs=list(itertools.combinations(DATA,2));scores=[]
fig,axes=plt.subplots(2,3,figsize=(14,10));fig.subplots_adjust(top=.88,bottom=.10,hspace=.32,wspace=.25)
fig.suptitle('Pairwise water-outline overlays',x=.07,y=.985,ha='left',fontsize=23,fontweight='bold')
fig.text(.07,.935,'Same maximum water span • Centroid alignment • North up • Islands retained as holes',fontsize=12,color='#52625a')
for ax,(a,b) in zip(axes.flat,pairs):
 A=DATA[a]['normal_water'];B=DATA[b]['normal_water'];iou=A.intersection(B).area/A.union(B).area
 for k,g in [(a,A),(b,B)]:draw(ax,g,DATA[k]['cfg']['color'],fill=True,lw=1.5,alpha=.28);draw(ax,g,DATA[k]['cfg']['color'],lw=1.2)
 ax.set_xlim(-.7,.7);ax.set_ylim(-.7,.7);style(ax,'normalised')
 ax.set_title(f"{CONFIG[a]['name']} + {CONFIG[b]['name']}\nWater overlap (IoU): {iou:.0%}",fontsize=12,loc='left')
 # Sensitivity only: rotation by 90 degrees; no optimisation.
 rb=rotate(B,90,origin=(0,0));alt=A.intersection(rb).area/A.union(rb).area
 # Alignment by envelope centre instead of area centroid.
 def bboxcenter(g):
  x0,y0,x1,y1=g.bounds;return translate(g,-(x0+x1)/2,-(y0+y1)/2)
 aa,bb=bboxcenter(A),bboxcenter(B);bc=aa.intersection(bb).area/aa.union(bb).area
 scores.append(dict(garden_a=CONFIG[a]['name'],garden_b=CONFIG[b]['name'],north_up_centroid_iou=iou,north_up_bbox_center_iou=bc,second_garden_rotated_90deg_iou=alt))
fig.text(.07,.045,'IoU = intersection area / union area. This is a descriptive result under chosen transformations, not a probability of influence.',fontsize=10)
fig.text(.07,.02,'Map geometry © OpenStreetMap contributors, ODbL. Contemporary water outlines only.',fontsize=8,color='#52625a')
savefig(fig,'03_pairwise_water')
for name,rows in [('measurements',stats),('overlap_sensitivity',scores)]:
 with open(OUT/(name+'.csv'),'w') as f:
  w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
(BASE/'sources'/'audit.json').write_text(json.dumps(AUDIT,indent=2))
(OUT/'results.json').write_text(json.dumps({'measurements':stats,'overlaps':scores},indent=2,ensure_ascii=False))
# Simple offline SVG-based interactive map without external dependencies.
webdata={}
for k,d in DATA.items():
 webdata[k]={'name':d['cfg']['name'],'color':d['cfg']['color'],'D':d['D'],'water':mapping(d['center_water']),'paths':[mapping(g) for t,g,p in d['center_features'] if t=='path']}
(OUT/'viewer_data.json').write_text(json.dumps(webdata,ensure_ascii=False))
# Validate every saved GPKG geometry and counts using a fresh GDAL read.
validation=[]
for file in GIS.glob('*.gpkg'):
 for layer in fiona.listlayers(file):
  with fiona.open(file,layer=layer) as src:
   rows=list(src);assert all(shape(r['geometry']).is_valid for r in rows)
   validation.append({'file':file.name,'layer':layer,'features':len(rows),'crs':str(src.crs)})
(OUT/'validation.json').write_text(json.dumps(validation,indent=2))
print(json.dumps({'measurements':stats,'overlaps':scores,'validated_layers':len(validation)},indent=2,ensure_ascii=False))
