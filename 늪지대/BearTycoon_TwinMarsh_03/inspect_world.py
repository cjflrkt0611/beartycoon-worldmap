from world_edit import *
import pickle
chunks=load()
names=['minecraft:air'];lookup={names[0]:0}
A=np.zeros((320,1280,1024),np.uint8)
for (cx,cz),d in chunks.items():
 for s in val(d,'sections')[1]:
  if 'block_states' not in s:continue
  y=val(s,'Y')*16
  if y>=256 or y< -64:continue
  pal,a=unpack(val(s,'block_states'),4096,4);ids=[]
  for p in pal:
   n=val(p,'Name')
   if n not in lookup:lookup[n]=len(names);names.append(n)
   ids.append(lookup[n])
  A[y+64:y+80,cz*16:cz*16+16,cx*16:cx*16+16]=np.array(ids,np.uint8)[a].reshape(16,16,16)
np.save(ROOT/'blocks.npy',A)
(ROOT/'block_names.json').write_text(json.dumps(names))
with open(ROOT/'chunks.pkl','wb') as f:pickle.dump(chunks,f)
solid=(A!=0)&(A!=lookup['minecraft:water'])
H=319-np.argmax(solid[::-1],axis=0)-64
top=np.take_along_axis(A,(H+64)[None],axis=0)[0]
water=(A==lookup['minecraft:water']).any(axis=0)
colors={'grass_block':(88,128,65),'mud':(85,75,65),'stone':(125,128,130),'andesite':(115,119,122),'water':(49,100,119),'oak_leaves':(43,84,43),'cherry_leaves':(219,145,176),'stone_bricks':(174,164,149),'mossy_stone_bricks':(130,145,114),'green_terracotta':(65,108,50),'lime_terracotta':(125,155,68),'dirt_path':(161,139,89)}
rgb=np.array([colors.get(n.split(':')[1],(100,99,77)) for n in names],dtype=np.uint8)[top]
rgb[water]=(47,94,111)
shade=np.clip(.85+(np.roll(H,1,0)-H)*.035+(np.roll(H,1,1)-H)*.04,.45,1.2)
rgb=np.uint8(np.clip(rgb*shade[:,:,None],0,255))
im=Image.fromarray(rgb);im.save(ROOT/'before_map.png')
for name in ['stone_bricks','cobblestone','green_terracotta','cherry_log']:
 ys,zs,xs=np.where(A==lookup['minecraft:'+name]);print(name,'bounds',[(int(v.min()),int(v.max())) for v in [xs,ys-64,zs]])
 for z0 in range(0,1280,64):
  mask=(zs>=z0)&(zs<z0+64)
  if mask.any():print(' ',z0,'x',xs[mask].min(),xs[mask].max(),'y',(ys[mask]-64).min(),(ys[mask]-64).max(),'n',mask.sum())
print('names',names)
