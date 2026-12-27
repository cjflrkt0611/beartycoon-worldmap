"""마을 짜임: 건물 사이 거리·지은 땅 비율·길 칸(읽기만)"""
import json; import numpy as np; D=json.load(open('../../QA/22-8/건물재기.json',encoding='utf8')); B={e['번호']:e for e in D}
S={'새벽녘 가운데':[0,1,2,3,4,6,8,9,10,11,20],'잎새(고목 아래)':[30,31,32,33,34,35,37,44],'화산 바깥 마을':[72,73,74,75,76,77,78,79,80,81,82,83,85],'황혼·늪·사막 등 견줄 곳':None}
def rc(e): x,y,z=e['자리']; w,h,l=e['크기']; return x-w/2,x+w/2,z-l/2,z+l/2
for n,L in S.items():
    if not L: continue
    R=[rc(B[i]) for i in L if i in B]; g=[]
    for i,a in enumerate(R): g.append(min(np.hypot(max(b[0]-a[1],a[0]-b[1],0),max(b[2]-a[3],a[2]-b[3],0)) for j,b in enumerate(R) if j!=i))
    A=sum((a[1]-a[0])*(a[3]-a[2]) for a in R); bx=(max(a[1] for a in R)-min(a[0] for a in R))*(max(a[3] for a in R)-min(a[2] for a in R)); print(n,len(R),'채 · 옆 건물까지',np.round(sorted(g)),'가운데값',np.median(g),'· 지은 땅 %.1f%%'%(100*A/bx))
