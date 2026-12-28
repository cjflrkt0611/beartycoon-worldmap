"""바뀐 열 마스크의 곧은 경계(바뀐 열/안 바뀐 열이 한 줄로 32칸 넘게 맞닿고 겉 재질이 다른 곳)"""
from 공검 import *
for n in('사막','황혼','바람'):
    A,B=[dict(np.load(HERE/f'지도_{n}_{w}.npz')) for w in('전','후')]; o=A['o']; nm=A['names'].astype(str); nb=B['names'].astype(str); SA,SB=nm[A['top']],nb[B['top']]; ch=(SA!=SB)|(A['hg']!=B['hg']); H=B['hg']; print('=====',n,'바뀐 열',int(ch.sum()))
    den=ND.uniform_filter(ch.astype(np.float32),(1,1)); R=[]
    for ax in(1,0):
        c=ch if ax==1 else ch.T; L_=[]
        # 줄마다 왼쪽 6칸 바뀐 비율과 오른쪽 6칸 비율 차이를 48칸 길이로
        f=c.astype(np.float32); a=ND.uniform_filter1d(f,6,axis=1); l=np.roll(a,3,1); r=np.roll(a,-3,1); e=(r-l); g=ND.uniform_filter1d(e,48,axis=0); q=abs(g)>.5; lab,k=ND.label(q); 
        for i,s in enumerate(ND.find_objects(lab),1):
            j=np.unravel_index(np.argmax(abs(g[s])*(lab[s]==i)),g[s].shape); z,x=j[0]+s[0].start,j[1]+s[1].start; L_.append((round(float(g[z,x]),2),s[0].stop-s[0].start,('x=' if ax else 'z=')+str(int(x+(o[0] if ax else o[1]))),'가운데 '+str(int(z+(o[1] if ax else o[0])))))
        R+=sorted(L_,key=lambda t:-t[1])[:14]
    for r in sorted(R,key=lambda t:-t[1])[:22]: print('  ',r)
