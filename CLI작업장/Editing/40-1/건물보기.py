import sys; sys.path.insert(0,'../40-1'); from 읽기 import *
for t,b,Y in (('풍차동',(3660,3712,3240,3320,80,170),None),('탑집남',(3050,3084,3604,3640,85,142),None),('망루서',(2564,2604,3286,3354,66,156),None),('마구간',(2826,2884,3468,3530,86,128),None),('망루북동',(3540,3610,2850,2890,58,148),None),('북쪽건물',(3200,3235,2990,3035,85,130),None)):
    G=땅(*b); n=G.W.sum((1,2)); ins=[(int(y+b[4]),int((G.W[y]&~(np.flip(np.maximum.accumulate(np.flip(G.air==0,0),0),0)[y]==0)).sum())) for y in range(G.V.shape[0])]; print(t,[(y,c) for y,c in ins if c>25])
