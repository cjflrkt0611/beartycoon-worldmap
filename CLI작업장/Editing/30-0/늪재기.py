import sys; sys.path.insert(0,'../26-0'); from 공통 import *; import collections
B=(1400,2256,4096,4816,-30,70); V=C.load_box(Path(L.AR),*B); u,i=np.unique(V,return_inverse=True); np.savez_compressed('늪상자.npz',v=i.reshape(V.shape).astype(np.uint16),keys=np.array([io.REG.keys[k] for k in u]),b=np.array(B))
N=np.array(io.REG.names); T=C.tables(); hs=V.shape[0]-1-np.argmax((~T['air'][V])[::-1],0)
def show(x0,x1,z0,z1,st=2):
    for z in range(z0,z1,st): print(z,' '.join(f'{int(hs[z-4096,x-1400])-30}{N[V[hs[z-4096,x-1400],z-4096,x-1400]][:4]}' for x in range(x0,x1,st)))
show(2040,2092,4196,4224,3); print()
def cnt(x0,x1,z0,z1,y0=-14,y1=40): q=V[y0+30:y1+30,z0-4096:z1-4096,x0-1400:x1-1400]; return collections.Counter(N[q].ravel().tolist()).most_common(18)
print('청록',cnt(1820,1856,4436,4476)); print('선창집',cnt(2040,2080,4200,4218)); g=(hs-30)[4340-4096:4500-4096,1690-1400:1880-1400]; print('언덕 높이',np.percentile(g,[5,25,50,75,95,100])); print('언덕',cnt(1700,1820,4390,4490,-14,30)); print('마을물',cnt(1545,1695,4120,4325,-20,0))
for z in range(4390,4500,10): print(z,' '.join(str(int(hs[z-4096,x-1400])-30) for x in range(1690,1880,10)))
