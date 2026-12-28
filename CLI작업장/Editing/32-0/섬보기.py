from 도구 import *
d=np.load('../30-0/합_베른.npz'); c=d['c']; print('베른 목록',len(c),c.min(0),c.max(0)); K=d['keys']; print(collections.Counter(np.array([k.split(':')[1].split('[')[0] for k in K])[d['a']].tolist()).most_common(14))
x0,x1,z0,z1=2830,3400,4820,5400; V=rdw(x0,x1,z0,z1,-40,90); O=(x0,-40,z0); topmap(V,O,'_베른.png',2,50); h=hmap(V,O); np.savez_compressed('_베른.npz',v=V,keys=np.array(io.REG.keys)); im=np.clip((h+30)*3,0,255).astype(np.uint8); Image.fromarray(im).resize((1140,1160),0).save(PV/'_베른높이.png')
