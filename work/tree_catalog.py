import json,collections,math,csv
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).parent/'tree_analysis'; assets=[]
font=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',17);small=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',13)
im=Image.new('RGB',(1500,1060),'#edf0ed');draw=ImageDraw.Draw(im)
colors={'acacia_leaves':(83,126,67),'spruce_fence':(106,78,48),'oak_wood':(125,100,64),'oak_log':(125,100,64)}
for row,season in enumerate(['summer','winter']):
 raw=json.loads((ROOT/(season+'_raw.json')).read_text(encoding='utf8'))
 for j,(z0,z1) in enumerate([(10,25),(27,44),(45,61)]):
  b=[v for v in raw['blocks'] if v[1]>62 and z0<=v[2]<=z1 and v[3]['Name'].split(':')[-1] in colors]
  coords=[v[:3] for v in b];lo=[min(v[k] for v in coords) for k in range(3)];hi=[max(v[k] for v in coords) for k in range(3)];anchor=[-1,63,[17,35,53][j]]
  mat=collections.Counter(v[3]['Name'] for v in b);ident=f'{"S" if row==0 else "W"}{j+1:02d}'
  levels=[]
  for y in range(lo[1],hi[1]+1):
   layer=[v for v in b if v[1]==y];leaves=[v for v in layer if v[3]['Name'].endswith('_leaves')]
   levels.append({'dy':y-anchor[1],'count':len(layer),'leaves':len(leaves),'wood':len(layer)-len(leaves),'bounds_xz':[min(v[0] for v in layer),min(v[2] for v in layer),max(v[0] for v in layer),max(v[2] for v in layer)]})
  asset={'id':ident,'source':raw['source'],'bounds_min':lo,'bounds_max':hi,'size_xyz':[hi[k]-lo[k]+1 for k in range(3)],'anchor':anchor,'anchor_note':'placement reference, not necessarily a bottom stem voxel','block_count':len(b),'materials':dict(mat),'layers':levels,'voxels':[[v[0]-anchor[0],v[1]-anchor[1],v[2]-anchor[2],v[3]] for v in b]}
  assets.append(asset)
  xoff=j*500;yoff=row*530;draw.text((xoff+18,yoff+12),f'{ident}  {"일반" if row==0 else "겨울"}  |  {asset["size_xyz"]}',font=font,fill='#24372c')
  draw.text((xoff+18,yoff+40),f'{len(b)} blocks | '+', '.join(f'{k.split(":")[-1]} {n}' for k,n in mat.items()),font=small,fill='#44544a')
  # Orthographic isometric positions; fences use thin stems and directional arms.
  scale=13;project=lambda x,y,z:((x-z)*scale*.866,(x+z)*scale*.5-y*scale)
  points=[project(v[0]-anchor[0],v[1]-63,v[2]-anchor[2]) for v in b];xmin=min(p[0] for p in points);xmax=max(p[0] for p in points);ymin=min(p[1] for p in points);ymax=max(p[1] for p in points)
  ox=xoff+250-(xmin+xmax)/2;oy=yoff+285-(ymin+ymax)/2
  def cube(x,y,z,wx,wy,wz,col):
   verts=[project(x+dx,y+dy,z+dz) for dx,dy,dz in [(0,0,0),(wx,0,0),(wx,0,wz),(0,0,wz),(0,wy,0),(wx,wy,0),(wx,wy,wz),(0,wy,wz)]];verts=[(a+ox,c+oy) for a,c in verts]
   for ids,mul in [([0,1,5,4],.7),([1,2,6,5],.85),([4,5,6,7],1.1)]:draw.polygon([verts[k] for k in ids],fill=tuple(min(255,int(v*mul)) for v in col))
  for x,y,z,state in sorted(b,key=lambda v:(v[0]+v[2],v[1])):
   x-=anchor[0];y-=63;z-=anchor[2];name=state['Name'].split(':')[-1];col=colors[name]
   if name.endswith('fence'):
    cube(x+.375,y,z+.375,.25,1,.25,col)
    for direction,(dx,dz,wx,wz) in {'north':(.4375,0,.125,.5),'south':(.4375,.5,.125,.5),'west':(0,.4375,.5,.125),'east':(.5,.4375,.5,.125)}.items():
     if state.get('Properties',{}).get(direction)=='true':
      for h in [.375,.75]:cube(x+dx,y+h,z+dz,wx,.15,wz,col)
   else:cube(x,y,z,1,1,1,col)
  # X/Y silhouette, same scale across all panels.
  draw.text((xoff+18,yoff+438),'정면 투영 (갈색: 목질 / 초록: 잎)',font=small,fill='#44544a')
  for x,y,z,state in b:
   xx=xoff+265+(x-anchor[0])*5;yy=yoff+513-(y-63)*5
   draw.rectangle((xx,yy,xx+4,yy+4),fill=colors[state['Name'].split(':')[-1]])
im.save(ROOT/'Tree_Catalog.png')
(ROOT/'tree_assets.json').write_text(json.dumps({'coordinate_order':'x,y,z','units':'Minecraft blocks','assets':assets},ensure_ascii=False,indent=2),encoding='utf8')
with (ROOT/'Tree_Measurements.csv').open('w',newline='',encoding='utf-8-sig') as f:
 w=csv.writer(f);w.writerow(['ID','Source','WidthX','HeightY','DepthZ','Blocks','MinXYZ','MaxXYZ','Materials'])
 for a in assets:w.writerow([a['id'],a['source'],*a['size_xyz'],a['block_count'],a['bounds_min'],a['bounds_max'],json.dumps(a['materials'])])
for a in assets:print({k:v for k,v in a.items() if k not in ['voxels','layers']})
