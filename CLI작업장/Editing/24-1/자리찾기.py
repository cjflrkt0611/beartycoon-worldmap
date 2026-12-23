"""사당 후보 자리(읽기만): 목표 둘레 ±72칸에서 평평하고 마른 땅, 지은 것과 떨어진 곳. 인자: 이름 x z"""
import sys; from pathlib import Path; W=Path(__file__).resolve().parents[2]; sys.path[:0]=[str(W/'Source'),str(W/'Editing/22-0')]
import importlib,numpy as np,b31_io as io,b94_lib as L; from scipy import ndimage as ND; C=importlib.import_module('12-13_공통'); from 건물대조 import log_entries
nm,x,z=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); R=64; V=C.load_box(L.AR,x-R,x+R,z-R,z+R,-64,200); N=np.array(io.REG.names)
G=np.array([any(n==g for g in('grass_block','dirt','coarse_dirt','podzol','sand','red_sand','stone','snow_block','mud','terracotta','gravel','moss_block','rooted_dirt','andesite','basalt','blackstone','tuff','calcite','packed_mud','mycelium','deepslate','sandstone','red_sandstone','granite','diorite','cobbled_deepslate','smooth_basalt')) or n.endswith('terracotta') for n in N]); W_=np.array([n in('water','lava','ice','packed_ice','blue_ice','seagrass','kelp','kelp_plant') for n in N]); T=np.array([n.endswith(('_log','_wood')) for n in N]); M=np.array([n.endswith(('planks','_stairs','_slab','bricks','_fence','_wall','glass_pane')) or n=='cobblestone' for n in N])
g=G[V]; top=np.where(g.any(0),len(V)-1-np.argmax(g[::-1],0),-1)-64; yy=np.arange(len(V))[:,None,None]-64; ab=yy>top[None]; wet=(W_[V]&ab).any(0); tr=(T[V]&ab).any(0); mm=(M[V]&(yy>top[None]-3)).any(0)
S=11; mx=ND.maximum_filter(top,S); mi=ND.minimum_filter(top,S); bad=ND.uniform_filter(tr.astype(float),S)*40+(ND.maximum_filter(mm.astype(int),41)*60)+(ND.maximum_filter(wet.astype(int),17)*200); sc=(mx-mi)*4+bad+np.hypot(*np.mgrid[-R:R,-R:R])*.05
air=np.array([n.endswith('air') or n in('water','lava') for n in N])[V]; void=np.where((yy<top[None]-6)&(yy>top[None]-32),air,0).sum(0); sc+=(ND.uniform_filter(void.astype(float),33)>.3)*30
for e in log_entries():
    b=e['box']; a=slice(max(b['z1']-20-z+R,0),max(b['z2']+20-z+R,0)); c=slice(max(b['x1']-20-x+R,0),max(b['x2']+20-x+R,0)); sc[a,c]+=100
sc[:10]=sc[-10:]=999; sc[:,:10]=999; sc[:,-10:]=999; i=np.unravel_index(np.argmin(sc),sc.shape); X,Z=i[1]+x-R,i[0]+z-R
print(f'{nm}\t{X} {top[i]+1} {Z}\t점수 {sc[i]:.1f}\t높이차 {mx[i]-mi[i]}\t땅 {N[V[top[i]+64,i[0],i[1]]]}\t속빈칸 {ND.uniform_filter(void.astype(float),33)[i]:.1f}')
