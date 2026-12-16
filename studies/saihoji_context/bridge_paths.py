from pathlib import Path
import json,csv
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from matplotlib.lines import Line2D
from shapely.geometry import shape,box
import numpy as np
ROOT=Path(__file__).resolve().parent
layers=json.loads((ROOT/'output/projected_layers.json').read_text())
raw=json.loads((ROOT/'sources/base_osm.json').read_text());ways={str(e['id']):e for e in raw['elements'] if e['type']=='way'}
pond=max((shape(f['geometry']) for f in layers['water']),key=lambda g:g.area)
x0,y0,x1,y1=pond.bounds;extent=box(x0-20,y0-20,x1+20,y1+20);origin=np.array(pond.centroid.coords[0])
fig,ax=plt.subplots(figsize=(10,10));records=[]
for layer,color in [('water','#b8dfe7'),('land_in_water','#e5eadb'),('architecture','#b8b0a6')]:
 for f in layers[layer]:
  g=shape(f['geometry'])
  for p in ([g] if g.geom_type=='Polygon' else getattr(g,'geoms',[])):
   if p.geom_type!='Polygon':continue
   ax.add_patch(Polygon(np.array(p.exterior.coords)-origin,facecolor=color,edgecolor='#8caaa9',lw=.6))
   for h in p.interiors:ax.add_patch(Polygon(np.array(h.coords)-origin,facecolor='#e5eadb',edgecolor='#8caaa9',lw=.6))
for f in layers['mapped_paths']:
 g=shape(f['geometry'])
 if not g.intersects(extent):continue
 oid=f['properties']['id'].lstrip('w');e=ways.get(oid,{});t=e.get('tags',{});bridge=t.get('bridge')=='yes';private=t.get('access') in ('private','no')
 col='#e28a20' if bridge else '#7546a0' if private else '#8c8c84'
 a=np.array(g.coords)-origin;ax.plot(*a.T,color=col,lw=3.5 if bridge else 2,zorder=5 if bridge else 4)
 if private or bridge:
  records.append({'osm_way':oid,'bridge':bridge,'access':t.get('access','unspecified'),'source':t.get('source','unspecified'),'url':'https://www.openstreetmap.org/way/'+oid,'node_ids':' '.join(map(str,e.get('nodes',[])))})
for f in layers['bridge_markers']:
 p=np.array(shape(f['geometry']).coords[0])-origin
 ax.annotate(f['properties']['id'],p,xytext=(7,7),textcoords='offset points',fontsize=12,weight='bold',bbox=dict(facecolor='white',alpha=.8,edgecolor='none'),zorder=8)
for f in layers['study_route']:
 a=np.array(shape(f['geometry']).coords)-origin;ax.plot(*a.T,color='#ac3f4c',lw=1,ls='--',alpha=.65)
ax.set_xlim(x0-20-origin[0],x1+20-origin[0]);ax.set_ylim(y0-20-origin[1],y1+20-origin[1]);ax.set_aspect('equal');ax.set_xlabel('East from pond centroid (m)');ax.set_ylabel('North from pond centroid (m)')
ax.legend(handles=[Line2D([0],[0],color=c,lw=3,label=l) for c,l in [('#e28a20','Mapped bridges'),('#7546a0','Mapped paths tagged private / no access'),('#8c8c84','Other mapped paths; access not established'),('#ac3f4c','Previous study route (dashed)')]],loc='upper left',fontsize=9)
fig.suptitle('Saihō-ji: evidence of interior connections',fontsize=18)
fig.text(.08,.045,'B1–B6 are approximate markers from your source plan, not surveyed bridge IDs.',fontsize=10)
fig.text(.08,.022,'© OpenStreetMap contributors. Missing island links remain gaps; no paths have been invented.',fontsize=10)
fig.tight_layout(rect=(0,.06,1,.95));fig.savefig(ROOT/'output/bridge_inner_paths.png',dpi=180)
with (ROOT/'output/bridge_path_evidence.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=records[0]);w.writeheader();w.writerows(records)
print('Exported',len(records),'mapped bridge/restricted-path records')
