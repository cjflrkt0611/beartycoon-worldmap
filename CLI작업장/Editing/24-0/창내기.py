"""새벽녘마을 창 내기(목록만). 기둥 사이 빈 벽판마다 그 건물 기존 창과 같은 줄·높이로 가운데 창 + 덧창·창턱.
창내기.py 번호 → QA/24-0/<번호>.json, Preview/24-0/면_<번호>.png(전|후 네 면)"""
import sys; from pathlib import Path; sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parents[1]/'23-1')]
from 창재기 import *; import f_상태 as FS, 시안그림 as S; from PIL import Image,ImageDraw
SHUT={2:'spruce',6:'dark_oak',4:'spruce',5:'dark_oak',9:'spruce',10:'dark_oak',11:'dark_oak',20:'spruce',8:'spruce',3:'spruce'}
R=lambda n,**k:io.REG.get(n,**k); FR='stripped_dark_oak_log'
def plan(no,w):
    N,solid,out=prep(w); H,Z,X=N.shape; nm=N; wall=np.isin(N,WALLS); post=N==FR; pane=N=='glass_pane'; door=np.char.endswith(N.astype(str),'_door')
    air=~solid; roof=np.char.endswith(N.astype(str),'_stairs')|np.char.endswith(N.astype(str),'_slab')
    lb,k=ND.label(pane); sp=collections.Counter((s[0].start,s[0].stop-1) for s in ND.find_objects(lb) if s); spans=sorted(s for s,c in sp.items() if not any(o!=s and o[0]<=s[0] and o[1]>=s[1] for o in sp))
    # 층은 한 줄만: 겹치는 줄은 많이 쓰인 것
    keep=[]
    for s in sorted(spans,key=lambda s:-sp[s]):
        if not any(s[0]<=o[1]+1 and o[0]<=s[1]+1 for o in keep): keep.append(s)
    win=[]; no_=collections.Counter(); blk=[]
    for d,(dx,dz) in D.items():
        ax=2 if dz else 1; L=X if dz else Z; M=Z if dz else X
        at=lambda y,ln,u:(y,ln,u) if dz else (y,u,ln); s_=dz or dx
        for ln in range(3,M-3):
            for y0,y1 in sorted(keep):
                def isw(u): return all(wall[at(y,ln,u)] and out[at(y,ln+s_,u)] for y in range(y0,y1+1))
                u=1
                while u<L-1:
                    if not isw(u): u+=1; continue
                    a=u
                    while u<L-1 and isw(u): u+=1
                    b=u-1
                    if any(pane[at(y,ln,q)] for q in(a-1,b+1) for y in(y0,y1)): no_['이미 창']+=1; continue
                    while a<=b and (wall|post)[at(y1,ln-s_,a)]: a+=1
                    while a<=b and (wall|post)[at(y1,ln-s_,b)]: b-=1
                    n=b-a+1
                    if n<1: continue
                    sides=[bool(post[at(y1,ln,q)]) for q in(a-1,b+1)]
                    if n==1 and not all(sides): continue
                    if n==2: no_['폭2']+=1; continue
                    k=max(1,round(n/5)) if n>=8 else 1; cs=[]
                    for j in range(k):
                        p0=a+n*j//k; q0=a+n*(j+1)//k-1; m=q0-p0+1; cs.append((p0+(m-1)//2,1 if m%2 or m<4 else 2))
                    for c,wd in cs:
                        us=range(c,c+wd); done=False; why=''
                        for yy in ((y0,y1),)+(((y0+1,y1),) if y1-y0==2 else ()):
                            C2=[at(y,ln-s_*t,q) for y in range(yy[0],yy[1]+1) for q in us for t in(1,2)]; F2=[at(y,ln+s_*t,q) for y in range(yy[0],yy[1]+1) for q in us for t in(1,2)]
                            if not all(air[t] and not out[t] for t in C2[::2]): why='안이 막힘 '+str(sorted({str(nm[t]) for t in C2[::2] if solid[t]})[:3]) if any(solid[t] for t in C2[::2]) else '안이 바깥'
                            elif not any(air[t] for t in C2[1::2]): why='안이 좁음'
                            elif not all(air[t] for t in F2): why='앞이 막힘'
                            elif any(not solid[at(yy[1]+1,ln,q)] or not solid[at(yy[0]-1,ln,q)] for q in us): why='위아래 빔'
                            elif any(door[max(y0-2,0):y1+2,max(at(0,ln,q)[1]-1,0):at(0,ln,q)[1]+2,max(at(0,ln,q)[2]-1,0):at(0,ln,q)[2]+2].any() for q in us): why='문 옆'
                            else: win.append((d,ln,yy[0],yy[1],c,wd)); done=True; break
                        if not done: blk.append((d,int(ln+(w.o[2] if dz else w.o[0])),int(c+(w.o[0] if dz else w.o[2])),y0+w.o[1],why)); 
    # 지붕창: 기둥 사이 한 칸 흰 벽
    dor=[]
    for d,(dx,dz) in D.items():
        side=(0,1) if dz else (1,0)
        m=(N=='white_terracotta')|(N=='spruce_planks')
        f=m&sh(out,-dz,-dx)&np.roll(post,(side[0],side[1]),(1,2))&np.roll(post,(-side[0],-side[1]),(1,2))
        lb,k=ND.label(f,np.array([[[0,0,0],[0,1,0],[0,0,0]]]*3))
        for s in ND.find_objects(lb):
            y,z,x=s[0].start,s[1].start,s[2].start; dor.append((d,y+w.o[1],s[0].stop-1+w.o[1],x+w.o[0],z+w.o[2],[str(N[q,z-dz,x-dx]) for q in range(s[0].start,s[0].stop)]))
    return win,no_,blk,dor,keep,(N,solid,out)
if __name__=='__main__':
    no=int(sys.argv[1]); w=World(no,'후',m=5); win,c,blk,dor,keep,_=plan(no,w)
    print('==',no,E[no]['label'],'줄',[(a+w.o[1],b+w.o[1]) for a,b in keep],'새 창',len(win),collections.Counter((q[0],q[2]+w.o[1]) for q in win),dict(c))
    print('  못 낸 판',len(blk),collections.Counter(b[4] for b in blk).most_common(8)); print('  한칸 판',len(dor),dor[:14])
