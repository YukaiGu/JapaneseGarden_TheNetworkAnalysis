import urllib.request,urllib.parse,json,pathlib,time
from concurrent.futures import ThreadPoolExecutor
BASE=pathlib.Path(__file__).parent
boxes={'stourhead':(51.100,-2.331,51.113,-2.309),'stowe':(52.023,-1.030,52.038,-1.004),'saihoji':(34.989,135.681,34.995,135.687),'katsura':(34.980,135.706,34.988,135.713)}
def fetch(k,b):
 box=','.join(map(str,b));q=f'[out:json][timeout:35];(way[highway]({box});way[natural=water]({box});relation[natural=water]({box});way[water]({box});way[leisure]({box});relation[leisure]({box});way[landuse=religious]({box});way[amenity=place_of_worship]({box});way[building]({box}););out meta geom;'
 (BASE/'sources'/f'{k}_query.txt').write_text(q)
 for attempt in range(2):
  try:
   req=urllib.request.Request('https://overpass-api.de/api/interpreter',data=urllib.parse.urlencode({'data':q}).encode(),headers={'User-Agent':'GardenComparison/1.0'})
   data=urllib.request.urlopen(req,timeout=55).read();j=json.loads(data)
   (BASE/'sources'/f'{k}_osm.json').write_bytes(data)
   print(k,len(j['elements']),len(data),flush=True);return
  except Exception as e: print(k,'attempt',attempt,str(e),flush=True)
with ThreadPoolExecutor(2) as ex: list(ex.map(lambda kv:fetch(*kv),boxes.items()))
