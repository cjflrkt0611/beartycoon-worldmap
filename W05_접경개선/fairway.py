from revision import *
from waters import setb,ops,commit
route=js(WORK/'lanes.json')['after'][2];points=set()
for a,b in zip(route,route[1:]):
 for x,z in np.linspace(a,b,int(math.dist(a,b)*2)+1):
  for dx in range(-3,4):
   for dz in range(-3,4):
    if dx*dx+dz*dz<=13:points.add((round(x)+dx,round(z)+dz))
chunks=defaultdict(list)
for x,z in points:chunks[x//16,z//16].append((x,z))
stats=Counter()
for (cx,cz),p in chunks.items():
 v,_=volumes(rootat(OUT,cx,cz))
 for x,z in p:
  col=v[:,z%16,x%16]
  for y in range(57,63):
   if names[col[y+64]]!='water':setb(x,y,z,getid('water'));stats['underwater']+=1
  for y in range(63,68):
   if col[y+64]!=0:setb(x,y,z,0);stats['headroom']+=1
commit(ops);save(WORK/'fairway.json',dict(stats));print(stats)

