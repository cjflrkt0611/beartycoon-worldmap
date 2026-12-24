"""입구 상자 안 땅이 없는 줄(깊은 벼랑)이 있는 사당: 13호 같은 공중 돌 오류 조건"""
from 입구더 import *
for k in range(3,21):
    sx,sy,sz,p=I.SITE[k]; N=36; V=I.C.load_box(I.L.AR,sx-N,sx+N+1,sz-N,sz+N+1,sy-30,sy+40); nm=np.array([q.split(':')[-1] for q in io.REG.names]); e=(~np.isin(nm[V],('air','cave_air','water'))).sum(0)==0; print(k,'상자 바닥까지 빈 줄',int(e.sum()),end=' | ')
