"""독립 찾기: 지금 정본(또는 다른 폴더)에서 26방으로 땅에 안 이어진 단단한 덩이. <몫> <나눔> [리전 rx_rz,...]"""
import sys,json,time,collections; sys.path.insert(0,'../../26-0'); from 공통 import *
AR=Path(L.AR); H=Path('.'); M=64; S=np.ones((3,3,3),bool); Y0,Y1=-64,319
THIN=('snow','vine','glow_lichen','moss_carpet','pale_moss_carpet','leaf_litter','lily_pad','hanging_roots','pale_hanging_moss','cobweb','tripwire','light','fire','soul_fire')
a,b=int(sys.argv[1]),int(sys.argv[2]); R=[tuple(map(int,q.split('_'))) for q in sys.argv[3].split(',')] if len(sys.argv)>3 else [(x,z) for x in range(12) for z in range(12)]
for rx,rz in R[a::b]:
    f=H/f'뜬_{rx}_{rz}.json'
    if f.exists() or not (AR/f'r.{rx}.{rz}.mca').exists(): continue
    t=time.time(); X,Z=rx*512,rz*512; x0,z0=X-M,Z-M; V=C.load_box(AR,x0,X+512+M,z0,Z+512+M,Y0,Y1); N=io.REG.names; T=C.tables(); n=len(N)
    so=np.append(np.array([(k=='mangrove_roots' or not(T['air'][i] or T['fluid'][i] or T['plant'][i])) and k not in THIN for i,k in enumerate(N)]),False)[V]; top=np.flatnonzero(so.any((1,2)))
    if not len(top): continue
    so=so[:top[-1]+2]; l,k=ndi.label(so,S); an=np.zeros(k+1,bool); an[0]=1
    for e in(l[0],l[:,0],l[:,-1],l[:,:,0],l[:,:,-1]): an[np.unique(e)]=1
    sz=np.bincount(l.ravel(),minlength=k+1); sl=ndi.find_objects(l); out=[]
    for i in np.flatnonzero(~an):
        s=sl[i-1]; y,z,x=s[0].start+Y0,s[1].start+z0,s[2].start+x0
        if not(X<=x<X+512 and Z<=z<Z+512): continue
        m=l[s]==i; c=collections.Counter(np.array(N)[V[:len(so)][s][m]].tolist()); fl=T['fluid'][V[:len(so)][s]]; p=np.argwhere(m)
        out.append(dict(n=int(sz[i]),lo=[x,y,z],size=[s[2].stop-s[2].start,s[0].stop-s[0].start,s[1].stop-s[1].start],kind=dict(c.most_common(6)),cells=[[int(q[2]+x),int(q[0]+y),int(q[1]+z)] for q in p[:40]]))
    json.dump(out,open(f,'w',encoding='utf8'),ensure_ascii=False); print(rx,rz,'덩이',len(out),'칸',sum(e['n'] for e in out),round(time.time()-t),'초',flush=True)
