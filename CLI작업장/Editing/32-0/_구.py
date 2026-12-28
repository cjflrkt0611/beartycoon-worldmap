from 도구 import *
from 기계목록 import M
for k in(0,1,8):
    x,z=M[k]; m=np.load(f'_기계판{k+1}.npz')['m']; d=np.load('합_기계철거.npz'); V=rdw(x-60,x+60,z-60,z+60,-50,190); n=names(V); q=np.argwhere((np.char.find(n,'copper')>=0)&(np.char.find(n,'_ore')<0)); c=d['c']; S={tuple(a) for a in c[(abs(c[:,0]-x)<61)&(abs(c[:,2]-z)<61)].tolist()}; L=[(int(b[2])+x-60,int(b[0])-50,int(b[1])+z-60,n[tuple(b)]) for b in q]; print(k+1,[a for a in L if a[:3] not in S][:12])
