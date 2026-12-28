from 도구 import *; b=(5250,5650,1340,1620,-20,190); V=rdw(*b); O=(b[0],b[4],b[2]); g=hmap(V,O)
q=lambda x,z,u=4:(x,int(g[z-O[2],x-O[0]])+u,z); print({(x,z):int(g[z-O[2],x-O[0]]) for x in range(5260,5650,60) for z in range(1350,1620,60)})
topmap(V,O,'_북동위.png',3,20)
