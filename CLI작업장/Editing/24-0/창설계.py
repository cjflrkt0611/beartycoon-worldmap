"""대칭을 먼저 맞춘 창 설계(목록·그림만, 정본에 쓰지 않음). 좌우가 같은 면: 기존 창의 거울 자리 → 짝지은 새 창만. 짝을 못 만든 곳은 '물을 곳'에 적음."""
import sys; from pathlib import Path; sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parents[1]/'23-1')]
from 창재기 import *; import f_상태 as FS, 시안그림 as S; from PIL import Image,ImageDraw
SHUT={2:'spruce',6:'dark_oak',4:'spruce',5:'dark_oak',9:'spruce',10:'dark_oak',11:'dark_oak',20:'spruce',8:'spruce',3:'spruce'}
R=lambda n,**k:io.REG.get(n,**k); FR='stripped_dark_oak_log'
class B:
    def __init__(s,no,w):
        s.no=no; s.w=w; s.N,s.solid,s.out=prep(w); N=s.N; s.H,s.Z,s.X=N.shape; s.wall=np.isin(N,WALLS); s.post=N==FR; s.pane=N=='glass_pane'; t=N.astype(str)
        s.door=np.char.endswith(t,'_door'); s.deco=np.char.endswith(t,'trapdoor')|np.char.startswith(t,'potted'); s.free=~s.solid|s.deco
        lb,k=ND.label(s.pane); sp=collections.Counter((q[0].start,q[0].stop-1) for q in ND.find_objects(lb)); s.keep=[]
        for a in sorted((q for q in sp if q[1]>q[0]),key=lambda q:-sp[q]):
            if not any(a[0]<=o[1]+1 and o[0]<=a[1]+1 for o in s.keep): s.keep.append(a)
        s.nd=ND.binary_dilation(s.door,np.ones((3,3,3)))
    def at(s,d,y,ln,u): return (y,ln,u) if D[d][1] else (y,u,ln)
    def why(s,d,ln,y0,y1,u,wd):
        s_=D[d][0] or D[d][1]
        for q in range(u,u+wd):
            for y in range(y0,y1+1):
                t=s.at(d,y,ln,q)
                if s.pane[t]: return '이미 창'
                if s.post[t]: return '기둥'
                if not s.wall[t]: return '벽 아님'
                if s.nd[t]: return '문 옆'
                b=s.at(d,y,ln-s_,q)
                if s.solid[b] : return '안쪽 '+str(s.N[b])
                if not s.free[s.at(d,y,ln+s_,q)] or s.solid[s.at(d,y,ln+2*s_,q)]: return '앞이 막힘'
            if not s.solid[s.at(d,y1+1,ln,q)] or not s.solid[s.at(d,y0-1,ln,q)]: return '위아래 빔'
        return ''
    def fit(s,d,ln,y0,y1,u,wd):
        r=s.why(d,ln,y0,y1,u,wd)
        if not r: return (d,ln,y0,y1,u,wd)
        if y1-y0==2 and not s.why(d,ln,y0+1,y1,u,wd): return (d,ln,y0+1,y1,u,wd)
        return r
    def faces(s):
        F=[]
        for d,(dx,dz) in D.items():
            s_=dz or dx
            for ln in range(3,(s.Z if dz else s.X)-3):
                g=lambda a,l:a[:,l,:] if dz else a[:,:,l]
                body=(g(s.wall|s.post|s.pane|s.door,ln))&g(s.free,ln+s_)&(g(s.out,ln+s_)|g(s.deco,ln+s_)); lb,k=ND.label(body)
                for c,sl in enumerate(ND.find_objects(lb),1):
                    m=lb[sl]==c
                    if m.shape[1]<7 or m.shape[0]<4 or m.sum()<35: continue
                    p=g(s.post,ln)[sl]&m; r=lambda z:float((z&z[:,::-1]).sum()/max(z.sum(),1)); F.append((d,ln,sl[1].start,sl[1].stop-1,sl[0].start,sl[0].stop-1,r(m),r(p)))
        return F
    def base(s):
        W=[]
        for d,(dx,dz) in D.items():
            s_=dz or dx; L=s.X if dz else s.Z
            for ln in range(3,(s.Z if dz else s.X)-3):
                for y0,y1 in s.keep:
                    isw=lambda u:all(s.wall[s.at(d,y,ln,u)] and (s.out[s.at(d,y,ln+s_,u)] or s.deco[s.at(d,y,ln+s_,u)]) for y in range(y0,y1+1)); u=1
                    while u<L-1:
                        if not isw(u): u+=1; continue
                        a=u
                        while u<L-1 and isw(u): u+=1
                        b=u-1
                        if any(s.pane[s.at(d,y,ln,q)] for q in(a-1,b+1) for y in(y0,y1)): continue
                        while a<=b and (s.wall|s.post)[s.at(d,y1,ln-s_,a)]: a+=1
                        while a<=b and (s.wall|s.post)[s.at(d,y1,ln-s_,b)]: b-=1
                        n=b-a+1
                        if n<1 or n<3 and not all(s.post[s.at(d,y1,ln,q)] for q in(a-1,b+1)): continue
                        k=max(1,round(n/5)) if n>=8 else 1
                        for j in range(k):
                            p=a+n*j//k; m=a+n*(j+1)//k-p; f=s.fit(d,ln,y0,y1,p+(m-1)//2,2 if m%2==0 else 1)
                            if isinstance(f,tuple): W.append(f)
        # 지붕창: 양옆이 기둥인 한 칸 흰 벽 2~3칸
        for d,(dx,dz) in D.items():
            sx=(0,1) if dz else (1,0); f=(s.N=='white_terracotta')&sh(s.out,-dz,-dx)&np.roll(s.post,sx,(1,2))&np.roll(s.post,(-sx[0],-sx[1]),(1,2)); lb,k=ND.label(f,np.array([[[0,0,0],[0,1,0],[0,0,0]]]*3))
            for q in ND.find_objects(lb):
                ya,yb=q[0].start,q[0].stop-1; ln,u=(q[1].start,q[2].start) if dz else (q[2].start,q[1].start)
                if yb<=ya or any(o[0]==d and o[1]==ln and o[4]==u and o[2]<=yb and o[3]>=ya for o in W): continue
                f=s.fit(d,ln,yb-1,yb,u,1)
                if isinstance(f,tuple): W.append(f)
        return W
    def design(s):
        W=s.base(); ask=[]; sym=[]; o=s.w.o
        for d,ln,a,b,ya,yb,rm,rp in s.faces():
            if rm<.85 or rp<.8: continue
            mir=lambda f:(d,ln,f[2],f[3],a+b-(f[4]+f[5]-1),f[5]); inn=[f for f in W if f[0]==d and f[1]==ln and a<=f[4]<=b and ya<=f[2]<=yb]; W=[f for f in W if f not in inn]
            g=s.pane[:,ln,:] if D[d][1] else s.pane[:,:,ln]; sub=np.zeros_like(g); sub[ya:yb+1,a:b+1]=g[ya:yb+1,a:b+1]; lb,k=ND.label(sub); ex=[(d,ln,q[0].start,q[0].stop-1,q[1].start,q[1].stop-q[1].start) for q in ND.find_objects(lb)]; exs={(f[4],f[5],f[3]) for f in ex}; must=[]
            for f in ex:
                m=mir(f)
                if (m[4],m[5],m[3]) in exs: continue
                r=s.fit(*m)
                if isinstance(r,tuple): must.append(r)
                elif r!='이미 창': ask.append((d,ln,a,b,ya,'기존 창의 짝 자리가 '+r,f,m))
            hit=lambda p,q:p[2]<=q[3] and q[2]<=p[3] and p[4]<=q[4]+q[5]+0 and q[4]<=p[4]+p[5]+0
            new=[]
            for f in inn:
                if any(hit(f,m) for m in must): continue
                m=mir(f)
                if m in inn or m==f: new.append(f); continue
                r=s.fit(*m) if not any(hit(m,q) for q in ex+must) else '기존 창과 겹침'
                if isinstance(r,tuple): new+=[f,r]
                else: ask.append((d,ln,a,b,ya,'새 창의 짝 자리가 '+r,f,m))
            W+=list(dict.fromkeys(must+new)); sym.append((d,ln,a,b,ya))
        return list(dict.fromkeys(W)),ask,sym
    def build(s,W):
        V=s.w.V.copy(); G=set(); T={}; c=0; N=s.N; nd2=s.nd|ND.binary_dilation(s.door,ND.generate_binary_structure(3,1),iterations=2); cov=np.cumsum((s.solid&~s.deco)[::-1],0)[::-1]; cov=np.vstack([cov[1:],np.zeros((1,s.Z,s.X),int)])>0; roofed=ND.uniform_filter(cov.astype(float),(0,3,3))>.999
        A=lambda t:s.out[t] and str(N[t]).endswith('air') and not nd2[t] and not roofed[t]
        for d,ln,y0,y1,u,wd in W:
            for y in range(y0,y1+1):
                for q in range(u,u+wd): t=s.at(d,y,ln,q); V[t]=R('glass_pane',north='false',south='false',east='false',west='false',waterlogged='false'); G.add(t)
        for d,ln,y0,y1,u,wd in W:
            s_=D[d][0] or D[d][1]; S1=[s.at(d,y,ln+s_,q) for q in(u-1,u+wd) for y in range(y0,y1+1)]
            if all(A(t) and t not in T for t in S1) and all(s.wall[s.at(d,y,ln,q)] and s.at(d,y,ln,q) not in G for q in(u-1,u+wd) for y in range(y0,y1+1)):
                for t in S1: T[t]=R(SHUT[s.no]+'_trapdoor',facing=d,half='bottom',open='true',powered='false',waterlogged='false')
            for q in range(u,u+wd):
                t=s.at(d,y0-1,ln+s_,q)
                if A(t) and t not in T and s.solid[s.at(d,y0-1,ln,q)] and t[0]>2:
                    T[t]=R('dark_oak_trapdoor',facing=d,half='top',open='false',powered='false',waterlogged='false'); c+=1
                    if c%3==0: T[(t[0]+1,)+t[1:]]=R(('potted_red_tulip','potted_azure_bluet','potted_dandelion','potted_fern')[c//3%4])
        for t,i in T.items(): V[t]=i
        m=World(s.no,'후',m=5); m.V=V; o=s.w.o; ch=set(map(tuple,np.argwhere(V!=s.w.V)))
        for y,z,x in sorted({(a,b+e,c+f) for a,b,c in ch for e,f in((0,0),(1,0),(-1,0),(0,1),(0,-1))}):
            i=int(V[y,z,x]); n=io.REG.names[i]; q=dict(io.REG.props[i])
            if n.endswith(('_fence','_pane','bars')) and 'north' in q:
                v=dict(q)
                for d,(dx,dz) in DV.items():
                    if (y,z,x) in ch or (y,z+dz,x+dx) in ch: v[d]='true' if FS.conn(m,x+o[0],y+o[1],z+o[2],d) else 'false'
                if v!=q: V[y,z,x]=R(n,**v)
        bad=[]
        for t in G:
            p=io.REG.props[V[t]]; h=(p['north']=='true')+(p['south']=='true'); v=(p['east']=='true')+(p['west']=='true')
            if sorted((h,v))!=[0,2]: bad.append((int(t[2]+o[0]),int(t[0]+o[1]),int(t[1]+o[2])))
        return V,G,bad
def elev(w,V,no,d,t,q=8):
    ax,sg={'south':(1,-1),'north':(1,1),'east':(2,-1),'west':(2,1)}[d]; air=np.array([n.endswith('air') or 'leaves' in n or C.PLANT(n) or n.endswith('_log') and 'stripped' not in n for n in io.REG.names])[V]
    A=np.moveaxis(V,ax,0); M=np.moveaxis(~air,ax,0)
    if sg<0: A=A[::-1]; M=M[::-1]
    k=np.argmax(M,0); has=M.any(0); ids=np.take_along_axis(A,k[None],0)[0]; h,ww=ids.shape; im=np.full((h*q,ww*q,3),(150,190,235),np.uint8); fl=(ax==1)==(sg>0)
    for y in range(h):
        for u in range(ww):
            if has[y,u]:
                uu=ww-1-u if fl else u; im[(h-1-y)*q:(h-y)*q,uu*q:uu*q+q]=np.clip(S.tex(io.REG.names[ids[y,u]],False)[::16//q,::16//q][:q,:q]*max(.45,1.08-k[y,u]*.022),0,255)
    I=Image.fromarray(im); ImageDraw.Draw(I).text((4,2),f"{no} {E[no]['label']} {dict(south='남',north='북',east='동',west='서')[d]} {t}",font=S.F,fill=(255,255,0),stroke_width=2,stroke_fill=(0,0,0)); return I
if __name__=='__main__':
    no=int(sys.argv[1]); w=World(no,'후',m=5); b=B(no,w); W,ask,sym=b.design(); V,G,bad=b.build(W); o=w.o
    L=[dict(x=int(x)+o[0],y=int(y)+o[1],z=int(z)+o[2],전=io.REG.keys[w.V[y,z,x]],후=io.REG.keys[V[y,z,x]]) for y,z,x in np.argwhere(V!=w.V)]; json.dump(L,open(WS/f'QA/24-0/{no}.json','w',encoding='utf8'),ensure_ascii=False)
    r=[[elev(w,VV,no,d,t) for d in('south','north','east','west')] for VV,t in((w.V,'지금'),(V,'새 창'))]; k=Image.new('RGB',(sum(i.width+4 for i in r[0]),r[0][0].height*2+4),'white')
    for j,row in enumerate(r):
        x=0
        for i in row: k.paste(i,(x,j*(i.height+4))); x+=i.width+4
    k.save(WS/f'Preview/24-0/면_{no}.png')
    import c_걷기 as cw; a0=cw.run(no,World(no,'후')); wv=World(no,'후'); wv.V=V[:wv.sh[0],1:1+wv.sh[1],1:1+wv.sh[2]]; a1=cw.run(no,wv); bx=E[no]['box']
    print('==',no,E[no]['label'],'새 창',len(W),collections.Counter(f[0] for f in W),'칸',len(L),'유리 이상',bad[:5],'좌우 같은 면',len(sym),'걷기',cw.lv(a0[1],bx),'→',cw.lv(a1[1],bx))
    f=lambda q:(q[0],'줄',q[1]+(o[2] if D[q[0]][1] else o[0]),'자리',q[4]+(o[0] if D[q[0]][1] else o[2]),'폭',q[5],'y',q[2]+o[1])
    for q in ask: print('   물을 곳',q[5],f(q[6]),'짝',q[7][4]+(o[0] if D[q[0]][1] else o[2]))
