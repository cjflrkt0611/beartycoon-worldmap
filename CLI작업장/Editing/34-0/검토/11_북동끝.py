from 공통검 import *
b=(5340,5366,1720,1750,100,200); V=rdw(*b); O=(b[0],b[4],b[2]); A=before(V,O,['다리5'])
for t,W in(('전',A),('후',V)):
    g=np.where((~E(W)).any(0),W.shape[0]-1-(~E(W))[::-1].argmax(0),0)+100; n=names(W); print(t,'x→',list(range(5344,5364)))
    for z in range(1724,1746): print(z,' '.join(f"{int(g[z-1720,x-5340]):4d}{str(n[int(g[z-1720,x-5340])-100,z-1720,x-5340])[:3]}" for x in range(5344,5364)))
