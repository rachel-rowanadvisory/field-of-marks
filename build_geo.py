#!/usr/bin/env python3
"""Project OpenStreetMap ways (ODbL) for Karamea into a 1440x900 frame and write geo.js.
Usage: python3 -I build_geo.py <geo.json> <aero.json>   (Overpass JSON with 'out geom' for the first file)"""
import json, math, sys
W,H=1440,900
LON0,LON1,LAT0,LAT1=172.085,172.160,-41.272,-41.230   # frame: the town, the river, the coast, the airport
KM_LON=111.32*math.cos(math.radians(-41.25)); KM_LAT=110.9
S=H/((LAT1-LAT0)*KM_LAT)           # px per km, fit the height
cx=(LON0+LON1)/2
def P(lon,lat): return [round((W/2)+(lon-cx)*KM_LON*S,1), round((LAT1-lat)*KM_LAT*S,1)]
def inframe(pts): return any(-200<p[0]<W+200 and -200<p[1]<H+200 for p in pts)
geo=json.load(open(sys.argv[1])); out={'frame':[W,H],'proj':{'lon0':LON0,'lon1':LON1,'lat0':LAT0,'lat1':LAT1,'S':S},'coast':[],'river':[],'highway':[],'road':[],'stream':[],'water':[]}
for e in geo['elements']:
    t=e.get('tags',{}); g=e.get('geometry')
    if not g: continue
    pts=[P(q['lon'],q['lat']) for q in g]
    if not inframe(pts): continue
    if t.get('natural')=='coastline': out['coast'].append(pts)
    elif t.get('waterway')=='river': out['river'].append(pts)
    elif t.get('ref')=='67': out['highway'].append(pts)
    elif t.get('highway'): out['road'].append(pts)
open('geo.js','w').write('/* Karamea, drawn from public geography. Source: OpenStreetMap contributors, ODbL, fetched 17 Oct 2026 via Overpass; projected to a 1440x900 frame (%.0f px per km). Geography is place, not motif. */\nwindow.GEO=%s;\nwindow.PROJ=function(lon,lat){return [%s+(lon-%s)*%s, (%s-lat)*%s];};\n'%(S,json.dumps(out),W/2,cx,KM_LON*S,LAT1,KM_LAT*S))
print({k:len(v) for k,v in out.items() if isinstance(v,list)}, 'px/km', round(S,1))
