from world_edit import *
N=json.loads((ROOT/'block_names_04.json').read_text());ids={n:i for i,n in enumerate(N)}
A=np.load(ROOT/'blocks_04.npy',mmap_mode='r')[:,:380,240:800]
ground=np.isin(A,[ids['minecraft:'+n] for n in ['stone','andesite','grass_block','dirt','mud','dirt_path']])
h=319-np.argmax(ground[::-1],axis=0)
passable=[0]+[i for i,n in enumerate(N) if n.endswith(('short_grass','fern','pink_petals','lily_pad'))]
body1=np.take_along_axis(A,(h+1)[None],axis=0)[0];body2=np.take_along_axis(A,(h+2)[None],axis=0)[0]
walk=np.isin(body1,passable)&np.isin(body2,passable)
r=json.loads((ROOT/'changes_04.json').read_text());result=[]
for route in r['climbing_routes']:
 sx,_,sz=route['start'];ex,_,ez=route['end'];sx-=240;ex-=240
 seen=np.zeros(h.shape,bool);seen[sz,sx]=True;q=collections.deque([(sx,sz,0)]);found=None
 while q:
  x,z,n=q.popleft()
  if (x,z)==(ex,ez):found=n;break
  for nx,nz in [(x+1,z),(x-1,z),(x,z+1),(x,z-1)]:
   if 0<=nx<h.shape[1] and 0<=nz<h.shape[0] and not seen[nz,nx] and walk[nz,nx] and abs(int(h[nz,nx])-int(h[z,x]))<=1:
    seen[nz,nx]=True;q.append((nx,nz,n+1))
 result.append({'start':route['start'],'end':route['end'],'reachable_with_one_block_steps':found is not None,'shortest_walk_steps':found})
assert all(x['reachable_with_one_block_steps'] for x in result),result
(ROOT/'exports'/'ascent_validation_04.json').write_text(json.dumps(result,indent=2));print(result)
