import sys,json,collections; from pathlib import Path
WS=Path(__file__).resolve().parents[2]; sys.path.insert(0,str(WS/'Source')); sys.path.insert(0,str(WS/'Editing/22-0'))
import 건물대조 as G, b94_lib as L, b31_io as io
i=int(sys.argv[1]); d=G.log_entries()[i]; b=d['box']; x1,x2,z1,z2,y1,y2=min(b['x1'],b['x2']),max(b['x1'],b['x2']),min(b['z1'],b['z2']),max(b['z1'],b['z2']),b['y1'],b['y2']
item=sorted(G.BYLABEL[d['label']],key=lambda p:p['n']!=d.get('n'))[0]; S=G.load_struct(item); W,Lz=item['W'],item['L']
V,(ox,oz)=L.read_box(x1-2,z1-2,x2+2,z2+2); K=io.REG.keys
sol=[(c,s) for c,s in S.items() if not s.endswith(':air') and 'structure_void' not in s]; best=None
for k in range(4):
    if ((W,Lz) if k%2==0 else (Lz,W))!=(x2-x1+1,z2-z1+1): continue
    for dy in (0,-1,1,-2,2,item.get('bot',0),-item.get('bot',0)):
        same=sum(K[V[y1+y+dy+64,z1+z-oz,x1+x-ox]].split('[')[0]==s.split('[')[0] for c,s in sol[::3] for (x,y,z) in [G.rot(c,k,W,Lz)])
        if best is None or same>best[0]: best=(same,k,dy)
_,k,dy=best; Dz={}
for c,s in S.items():
    x,y,z=G.rot(c,k,W,Lz); Dz[(x1+x,y1+y+dy,z1+z)]=s
print(d['label'],'k',k,'dy',dy)
extra=[]; miss=[]
for x in range(x1,x2+1):
  for z in range(z1,z2+1):
    for y in range(y1-3,y2+1):
      s=K[V[y+64,z-oz,x-ox]]; ds=Dz.get((x,y,z))
      if s.startswith('minecraft:water') and (ds is None or 'water' not in ds): extra.append(dict(x=x,y=y,z=z,지금=s,설계=ds))
      if ds and 'water' in ds and not s.startswith('minecraft:water') and 'waterlogged=true' not in s: miss.append(dict(x=x,y=y,z=z,지금=s,설계=ds))
print('설계엔 물 아닌데 지금 물',len(extra)); [print(e['x'],e['y'],e['z'],e['지금'][10:],'| 설계',(e['설계'] or '설계 밖')[10:50]) for e in extra]
print('설계 물인데 지금 물 아님',len(miss)); [print(e['x'],e['y'],e['z'],e['지금'][10:40],'| 설계',e['설계'][10:]) for e in miss[:20]]
json.dump(dict(넘침=extra,빠짐=miss,k=k,dy=dy),open(Path(__file__).parent/f'물_{i}.json','w',encoding='utf8'),ensure_ascii=False)
