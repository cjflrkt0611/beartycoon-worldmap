"""그림.py <npz> <v|v0> <이름> <x0,x1,z0,z1,y1> <눈;볼곳;화각> ... → Preview/31-0/_g_<이름>_<n>.png"""
import sys; sys.path[:0]=['../28-0','../26-0']; from 그림도구 import *; import 그림도구 as T
f,k,nm,b=sys.argv[1:5]; d=np.load(f); O=[int(q) for q in d['o']]; x0,x1,z0,z1,y1=map(int,b.split(',')); V=ids(d['keys'])[d[k][:y1-O[1],z0-O[2]:z1-O[2],x0-O[0]:x1-O[0]]]; S=Sc(V,(x0,O[1],z0)); P_=W/'Preview/31-0'
for i,a in enumerate(sys.argv[5:]):
    e,l,fv=a.split(';'); e,l=[tuple(map(float,q.split(','))) for q in(e,l)]; pic(S,e,l,float(fv),size=(760,470),title=None).save(P_/f'_g_{nm}_{i}.png')
