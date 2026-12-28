"""설치 목록에 없는 중간·큰 돌 구조물 모두 → 표와 눈높이 그림"""
from 도구 import *; d=np.load('_네모합.npz'); N,S,T=d['N'],d['S'],d['T']; D=json.load(open('../../QA/22-8/건물재기.json',encoding='utf8')); D7=np.load('_네모합.npz')
m=ND.binary_closing(S>=1,iterations=5); l,k=ND.label(m,np.ones((3,3))); sl=ND.find_objects(l); R=[]
SK=[(4815,5130,3340,3655),(1500,1900,4480,4940),(4700,5400,1550,2300),(740,1300,900,1330)]
for i,s in enumerate(sl):
    h,w=s[0].stop-s[0].start,s[1].stop-s[1].start; z0,x0=s[0].start,s[1].start
    if max(h,w)<18 or min(h,w)<12 or x0>5950 or z0>5950: continue
    if any(a<=x0+w/2<b and c<=z0+h/2<e for a,b,c,e in SK): continue
    if [1 for r in D if r['자리'][0]-6<x0+w/2<r['자리'][0]+r['크기'][0]+6 and r['자리'][2]-6<z0+h/2<r['자리'][2]+r['크기'][2]+6]: continue
    q=(l[s]==i+1)&(S[s]>=1); R.append((int(q.sum()),x0,z0,w,h,int(np.median(T[s][q])),int(T[s][q].max()),round(float(q.mean()),2)))
R=sorted(R,reverse=True); print(len(R)); [print(i,r) for i,r in enumerate(R[:60])]; json.dump([[str(i),r[1]+r[3]//2,r[2]+r[4]//2,max(r[3],r[4])//2+10,max(12,r[6]-r[5]+10)] for i,r in enumerate(R[:60])],open('_폐허자리.json','w'))
