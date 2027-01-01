"""새로 놓은 물 가운데 옆이나 밑이 빈 칸 자리. python 물샘.py <이름…>"""
import sys,os; H44=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H44,H44+'/../39-0',H44+'/../37-1']
import numpy as np; av=sys.argv[:]; from 놓기 import *
for k in av[1:]:
    d=np.load(H44+f'/본/_{k}.npz',allow_pickle=True); K=np.array([str(q).replace('minecraft:','') for q in d['keys']]+['?']); V=d['V']; A=d['A']; O=d['O']
    w=np.array([q.startswith('water') for q in K]); e=np.array([q.split('[')[0] in('air','cave_air','short_grass','fern','tall_grass','large_fern','bush','azure_bluet','blue_orchid','moss_carpet') for q in K]); N=w[V]&(V!=A); n=0
    for y,z,x in np.argwhere(N):
        for a,b,c in((0,0,1),(0,0,-1),(0,1,0),(0,-1,0),(-1,0,0)):
            if e[V[y+a,z+b,x+c]]: n+=1; n<=30 and print(k,K[V[y,z,x]],(int(x+O[0]),int(y+O[1]),int(z+O[2])),'->',(c,a,b),K[V[y+a,z+b,x+c]])
    print(k,'새 물',int(N.sum()),'빈 이웃',n)
