"""포탈 자리 18곳을 정본에서 다시 잼 → _인계재기_<번호>.json. python 인계재기.py 던1 광1 …"""
from 틀 import *
import os
if os.environ.get('WT'):                                     # 넣은 결과 세계에서 재기(없으면 정본)
    def rdw(*b): return CC.C.load_box(Path(os.environ['WT']),*map(int,b))[:b[5]-b[4],:b[3]-b[2],:b[1]-b[0]]
P={'던1':((3411,75,3146),(0,1)),'던2':((1022,-6,2884),(0,1)),'던3':((4968,6,3400),(0,1)),'던4':((839,31,1095),(1,0)),'던5':((5062,208,1772),(0,-1)),'던6':((4487,64,579),(0,1)),'던7':((2885,-17,4560),(-.8736,.4866)),'던8':((1731,63,4847),(1,0)),'던9':((2878,-25,1611),(0,1)),
'광1':((3241,90,3242),(0,-1)),'광3':((1136,-8,2525),(0,-1)),'광4':((4974,-5,2863),(0,1)),'광5':((1112,43,1228),(-1,0)),'광6':((4312,-7,1928),(-1,0)),'광7':((4056,-14,505),(-1,0)),'광8':((3309,-7,5210),(1,0)),'광9':((1866,-5,4467),(1,0)),'광10':((2861,-3,1372),(0,-1))}
for n in sys.argv[1:]:
    (px,py,pz),f=P[n]; f=np.array(f,float); f/=np.linalg.norm(f); b=(px-46,px+47,pz-46,pz+47,py-14,py+26); O=(b[0],b[4],b[2]); V=rdw(*b); N=names(V); sf=(TT['air']|TT['plant'])[V]|(N=='rail'); at=lambda x,y,z:(y-O[1],z-O[2],x-O[0]); g=lambda x,y,z:str(N[at(x,y,z)])
    dun=n[0]=='던'; rw,rh,cy=(2.6,3.8,4.0) if dun else (1.9,2.9,3.0); side=np.array([-f[1],f[0]]); blk=[]
    for dy in range(0,int(cy+rh)+1):
        for u in np.arange(-rw,rw+.01,.5):
            q=(int(np.floor(px+.5+side[0]*u)),py+dy,int(np.floor(pz+.5+side[1]*u)))
            if (u/rw)**2+((dy+.5-cy)/rh)**2<=1 and not sf[at(*q)]: blk.append((q,g(*q)))
    blk=sorted(set(blk)); top=0
    while py+top<b[5]-1 and sf[at(px,py+top,pz)]: top+=1
    _,D=걷기(V,O,(px,py,pz),{}); E=[k for k in D if min(k[1],k[2])<=1 or max(k[1],k[2])>=91]; R=dict(번호=n,자리=[px,py,pz],보는쪽=[round(float(v),3) for v in f],발밑=g(px,py-1,pz),발칸=g(px,py,pz),머리칸=g(px,py+1,pz),머리위빈칸=top,포탈둘레막힌칸=[f'{q} {w}' for q,w in blk],걸어이어진칸=len(D),상자끝에닿음=len(E))
    far=min(E,key=D.get) if E else max(D,key=D.get); path=[far]; k=far
    while D[k]>0:
        c=[(k[0]+a,k[1]+q,k[2]+w) for a in range(-1,24) for q,w in((0,1),(0,-1),(1,0),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1),(0,0))]; c=[j for j in c if j in D and D[j]<D[k]]; 
        if not c: break
        k=max(c,key=lambda j:D[j]); path.append(k)
    path=path[::-1]; w=lambda k:np.array([k[2]+O[0],k[0]+O[1],k[1]+O[2]]); R['끝자리']=w(far).tolist(); R['끝까지걸음']=int(D[far])
    v=(w(path[min(6,len(path)-1)])-w(path[0]))[[0,2]].astype(float); R['걸어나가는쪽맞음']=round(float(v@f/(np.linalg.norm(v)+1e-9)),2)
    if dun:  # 돌아 나오는 자리 후보: 포탈 앞쪽 9~14칸, 발밑 단단, 둘레 3x3 열림
        best=None
        for k in D:
            q=w(k)-np.array([px,py,pz]); h=q[[0,2]].astype(float); r=np.linalg.norm(h)
            if not (8 if n=='던7' else 9)<=r<=14 or abs(q[1])>(1 if n=='던7' else 3) or h@f/r<(.97 if n=='던7' else .8) or g(*(w(k)-[0,1,0])) in('water','lava','air'): continue
            o=sum((k[0],k[1]+a,k[2]+e) in D for a in(-1,0,1) for e in(-1,0,1)); s=o*3-abs(r-11)-3*abs(h@side)/r
            if best is None or s>best[0]: best=(s,k,o)
        if best: R['나오는자리']=w(best[1]).tolist(); R['나오는자리_발밑']=g(*(w(best[1])-[0,1,0])); R['나오는자리_둘레열림']=best[2]
    else:
        L=[(int(x)+O[0],int(y)+O[1],int(z)+O[2]) for y,z,x in np.argwhere(N=='rail')]; q=[(float(((np.array(a)-[px,py,pz])[[0,2]])@f),a) for a in L if abs(((np.array(a)-[px,py,pz])[[0,2]])@side)<1 and abs(a[1]-py)<=2]; q=sorted(a for a in q if a[0]>0); R['앞쪽레일']=[list(map(int,a[1])) for a in q]; R['광차후보']=min(q,key=lambda a:abs(a[0]-5))[1] if q else None
    json.dump(R,open(f'_인계재기_{n}.json','w',encoding='utf8'),ensure_ascii=False,default=int); print(json.dumps(R,ensure_ascii=False,default=int)[:900])
