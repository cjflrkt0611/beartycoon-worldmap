"""시험 서버에서 자리 잡은 흐르는 물(_자리잡은물.json)을 설계 목록과 _N가에 옮김"""
from 강 import *
V=load('가'); [io.REG.get(k.split('[')[0].split(':')[-1],**(dict(a.split('=') for a in k[:-1].split('[')[1].split(',')) if '[' in k else {})) for k in json.load(open('_N_이름.json'))]; N=np.load('_N가.npy'); O=(2600,-34,2880); n=0
for x,y,z,a,b in json.load(open('_자리잡은물.json')):
    p=(y-O[1],z-O[2],x-O[0]); assert TT['air'][N[p]],(x,y,z,nx(N[p])); N[p]=S('water',level=a.split('=')[1][:-1]); n+=1
np.save('_N가.npy',N); json.dump(io.REG.keys,open('_N_이름.json','w')); d=np.load('합_강과못.npz'); m=d['c'][:,0]>=3400; y,z,x=np.nonzero(N!=V); key=lambda i:[io.REG.keys[j] for j in i]
bo=np.r_[V[y,z,x].astype(np.int64),[io.REG.keys.index(k) if isinstance(io.REG.keys,list) else io.REG.keys[k] for k in map(str,d['keys'][d['b'][m]])]]; ao=np.r_[N[y,z,x].astype(np.int64),[io.REG.keys.index(k) if isinstance(io.REG.keys,list) else io.REG.keys[k] for k in map(str,d['keys'][d['a'][m]])]]
c=np.r_[np.c_[x+O[0],y+O[1],z+O[2]],d['c'][m]].astype(np.int32); u,i=np.unique(np.r_[bo,ao],return_inverse=True); k=len(c); np.savez_compressed('합_강과못.npz',c=c,b=i[:k].astype(np.int32),a=i[k:].astype(np.int32),keys=np.array([io.REG.keys[j] for j in u])); print('옮긴 물',n,'칸',k)
