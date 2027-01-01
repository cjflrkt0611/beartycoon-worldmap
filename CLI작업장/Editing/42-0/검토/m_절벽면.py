"""곧은 수직 벽: 이웃 열과 높이 차 D↑ 인 칸이 한 줄로 곧게 이어진 길이(전·후). 물 열은 물 밑바닥이 아니라 수면 높이로, 나무 뺀 땅"""
from 읽기 import *
from scipy import ndimage as ND
for k in KEYS:
    p=P(k); F=p.F; g=F['g'].astype(int); G=F['G'].astype(int); wat=F['wat']; LV=F['LV'].astype(int); G2=np.where(wat,LV,G); ch=ND.binary_dilation(F['ch'],iterations=2); R={}
    for t,A in(('전',g),('후',G2)):
        out=[]
        for D in(6,):
            for ax in(0,1):
                for s in(1,-1):
                    d=A-np.roll(A,s,ax); m=(d>=D)&ch; m2=m if ax==0 else m.T; dd=d if ax==0 else d.T; gg=A if ax==0 else A.T
                    for i in range(m2.shape[0]):
                        j=0; r=m2[i]
                        while j<len(r):
                            if r[j]:
                                e=j
                                while e<len(r) and r[e]: e+=1
                                if e-j>=4: out.append((e-j,int(np.median(dd[i,j:e])),(j+p.O[0],i+p.O[2]) if ax==0 else (i+p.O[0],j+p.O[2]),'동서' if ax==0 else '남북'))
                                j=e
                            else: j+=1
        out.sort(key=lambda v:-v[0]*v[1]); R[t]=out
    print(k,'전',len(R['전']),R['전'][:3],'\n   후',len(R['후']),R['후'][:9])
