"""바람 고원의 다른 물에서도 걸어 나올 수 있나(읽기만)"""
import re; s=open('검사.py',encoding='utf8').read(); from 물 import *
a=s.index("half=np.array(["); b=s.index("g1=np.where(F['allw']")
for nm_,B,(x,z),y in (('서쪽 굴 앞 못',(4300,4480,1880,2040,-20,60),(4418,1956),-3),('서쪽 굴 위 작은 물',(4260,4420,1890,2040,-20,100),(4322,1961),14),('남동 굴 물',(5400,5600,2090,2290,80,150),(5498,2184),113)):
    V=rdw(*B); nm=NM(); ky=np.array(list(io.REG.keys)+['?']).astype(str); pad=lambda a:np.append(a,False)[:len(nm)] if len(a)<len(nm) else a; airT,plT,trT,flT=[pad(TT[q]) for q in('air','plant','tree','fluid')]; wT=np.isin(nm,['water','seagrass','tall_seagrass']); fence=np.char.endswith(nm,'_fence'); exec(s[a:b])
    q=[(h,z+dz-B[2],x+dx-B[0]) for dz in range(-6,7) for dx in range(-6,7) for h in range(y-B[4]-2,y-B[4]+2) if wT[V[h,z+dz-B[2],x+dx-B[0]]] and emp[V[h+1,z+dz-B[2],x+dx-B[0]]]]
    if not q: print(nm_,'시작 없음'); continue
    sn,_,_=walk(V,q[len(q)//2]); e=[int(sn[:,0].sum()),int(sn[:,-1].sum()),int(sn[:,:,0].sum()),int(sn[:,:,-1].sum())]; print(nm_,'시작 Y',q[len(q)//2][0]+B[4],'닿는 칸',int(sn.sum()),'상자 북·남·서·동 가장자리',e)
