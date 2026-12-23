"""사다리→계단 시안 그림: 자른 단면(앞쪽을 걷어 낸 등각) 전|후. 바뀐 계단은 주황, 난간은 노랑으로 덧칠. python 계단그림.py → Preview/22-8_계단/<번호>.png"""
import sys; from pathlib import Path; WS=Path(__file__).resolve().parents[2]; a0=sys.argv[1:]; sys.argv=[sys.argv[0],'없음']
import re; src=(Path(__file__).parent/'모아그림.py').read_text(encoding='utf8'); src=src[:src.index("tmp, buf = [], []")]; exec(compile(src.replace('__file__','_F'),'모아그림','exec'),dict(globals(),_F=__file__),g:={}) if 0 else exec(compile(src,'모아그림','exec'))
import numpy as np
NAME={4:'ㅁ자 길드 회관(로비)',5:'탑 본채 2채(로비)',8:'탑 집(로비)',9:'ㄱ자 연금술 연구소 — 탑(로비)',109:'ㄱ자 연금술 연구소 — 날개채(로비)',23:'시계탑 2채(스팀)',49:'안뜰 집(사막)',54:'바람탑 집(사막)',55:'여관(사막)',133:'증류 연구소(스팀)',136:'부품 상점(스팀)',142:'연립주택 2채(스팀)'}
def iso(V,a,hl=None):
    n=np.array(io.REG.names); air=np.array([q.endswith('air') for q in n]); s=~air[V]; p=np.pad(s,1); ex=s&~(p[2:,1:-1,1:-1]&p[1:-1,2:,1:-1]&p[1:-1,1:-1,2:]); y,z,x=np.nonzero(ex); o=np.argsort(x+y+z,kind='stable'); y,z,x=y[o],z[o],x[o]
    C=np.array([color(q) for q in n],np.float32)[V[y,z,x]]; nm=n[V[y,z,x]]
    if hl is not None: h=hl[y,z,x]; f=np.array(['fence' in q or 'bars' in q for q in nm],bool); C[h&~f]=C[h&~f]*.35+np.array([255,140,40])*.65; C[h&f]=(240,205,60)
    X,Z,Y=V.shape[2],V.shape[1],V.shape[0]; w,H=(X+Z)*2*a//2*1+8,(X+Z)*a//2+Y*a+a+8; im=Image.new('RGB',((X+Z)*a+8,H),(246,246,246)); d=ImageDraw.Draw(im); sk=lambda c,k:tuple(int(v*k) for v in c)
    st=np.array([q.endswith('_stairs') for q in nm]); th=np.array([('fence' in q or 'bars' in q or q in('ladder','lantern','chain') or 'pane' in q) for q in nm]); fc=[io.REG.keys[i].split('facing=')[1].split(',')[0].rstrip(']') if t else '' for i,t in zip(V[y,z,x],st)]
    P=lambda x,y,z:((x-z)*a+Z*a+4,(x+z)*a/2-y*a+Y*a+4)
    def box(x0,y0,z0,x1,y1,z1,c):
        d.polygon([P(x0,y1,z0),P(x1,y1,z0),P(x1,y1,z1),P(x0,y1,z1)],fill=sk(c,1)); d.polygon([P(x0,y1,z1),P(x1,y1,z1),P(x1,y0,z1),P(x0,y0,z1)],fill=sk(c,.8)); d.polygon([P(x1,y1,z0),P(x1,y1,z1),P(x1,y0,z1),P(x1,y0,z0)],fill=sk(c,.62))
    for i in range(len(y)):
        X_,Y_,Z_,c=x[i],y[i],z[i],C[i]
        if st[i]:
            t='half=top' in io.REG.keys[V[Y_,Z_,X_]]; lo,hi=((.5,1),(0,.5)) if t else ((0,.5),(.5,1)); q={'north':(0,0,1,.5),'south':(0,.5,1,1),'west':(0,0,.5,1),'east':(.5,0,1,1)}[fc[i]]
            A=lambda:box(X_,Y_+lo[0],Z_,X_+1,Y_+lo[1],Z_+1,c); B=lambda:box(X_+q[0],Y_+hi[0],Z_+q[1],X_+q[2],Y_+hi[1],Z_+q[3],c); (B(),A()) if t else (A(),B())
        elif nm[i]=='ladder':
            f=io.REG.keys[V[Y_,Z_,X_]]; r={'facing=west':(.85,0,1,1),'facing=east':(0,0,.15,1),'facing=north':(0,.85,1,1),'facing=south':(0,0,1,.15)}[f.split('[')[1].split(',')[0].rstrip(']')]; box(X_+r[0],Y_,Z_+r[1],X_+r[2],Y_+1,Z_+r[3],(230,40,40))
        elif th[i]: box(X_+.35,Y_,Z_+.35,X_+.65,Y_+1,Z_+.65,c)
        elif '_slab' in nm[i]: t='type=top' in io.REG.keys[V[Y_,Z_,X_]]; box(X_,Y_+.5*t,Z_,X_+1,Y_+.5+.5*t,Z_+1,c)
        elif 'carpet' in nm[i] or 'pressure' in nm[i]: box(X_,Y_,Z_,X_+1,Y_+.1,Z_+1,c)
        else: box(X_,Y_,Z_,X_+1,Y_+1,Z_+1,c)
    return im
O=WS/'Preview/22-8_계단'; O.mkdir(parents=True,exist_ok=True)
def one(no):
    d=np.load(WS/f'QA/22-8/계단/{no}.npz'); K=[str(k) for k in d['keys']]
    mp=[]
    for k in K:
        n=k.split('[')[0].split(':')[-1]; mp.append(io.REG.get(n,**(dict(q.split('=') for q in k[:-1].split('[')[1].split(',')) if '[' in k else {})))
    mp=np.array(mp); V,A=mp[d['v']],mp[d['a']]; o=d['o']; p=d['p']; ch=V!=A
    lo=p.min(0)-o; hi=p.max(0)-o; m=6 if no!=23 else 2                    # 계단 둘레만, 앞(동·남)쪽 벽은 걷어 냄
    # 네 방향 가운데 계단이 덜 가리는 쪽에서 봄
    x0,x1,z0,z1=max(lo[0]-m,0),min(hi[0]+m+1,V.shape[2]),max(lo[2]-m,0),min(hi[2]+m+1,V.shape[1]); y0,y1=max(lo[1]-2,0),min(hi[1]+5,V.shape[0]); ims=[]; a=18 if y1-y0<20 else 14 if y1-y0<32 else 11
    for w_ in(0,1):
     best=None
     for r in range(4):
         R=lambda B:np.rot90(B[y0:y1,z0:z1,x0:x1],r,(2,1)); pm=np.zeros(V.shape,bool); q_=p-o; pm[q_[:,1],q_[:,2],q_[:,0]]=True; h=R(pm if w_ else np.isin(V,[i for i,n in enumerate(io.REG.names) if n=='ladder'])&ch); zz,xx=np.nonzero(h.any(0)); s=(h.any(0)); cx,cz=xx.max()+1,zz.max()+1; rem=R(V)[:, :, cx:]!=io.AIR; q=(R(V)[:,cz:,:]!=io.AIR).sum()+rem.sum()
         if best is None or q<best[0]: best=(q,r,cx,cz)
     _,r,cx,cz=best; fac=['north','west','south','east']
     def turn(B):                                                        # 블록 방향도 같이 돌림
         W_=np.rot90(B[y0:y1,z0:z1,x0:x1],r,(2,1)).copy(); 
         rot={'north':'east','east':'south','south':'west','west':'north'}
         for i in np.unique(W_):
             k=io.REG.keys[i]
             if 'facing=' in k and r and k.split('facing=')[1].split(',')[0].rstrip(']') in rot:
                 f=k.split('facing=')[1].split(',')[0].rstrip(']'); g=f
                 for _ in range(r): g=rot[g]
                 if g in rot: n=k.split('[')[0].split(':')[1]; pr=dict(q.split('=') for q in k[:-1].split('[')[1].split(',')); pr['facing']=g; W_[W_==i]=-io.REG.get(n,**pr)-1
         W_=np.where(W_<0,-W_-1,W_); return W_[:,:cz,:cx]
     h=np.rot90(ch[y0:y1,z0:z1,x0:x1]&(A!=io.AIR)[y0:y1,z0:z1,x0:x1],r,(2,1))[:,:cz,:cx]
     ims.append(iso(turn(A),a,h) if w_ else iso(turn(V),a))
    W_,H=sum(i.width for i in ims)+30,max(i.height for i in ims)+70; im=Image.new('RGB',(W_,H),(246,246,246)); im.paste(ims[0],(5,65)); im.paste(ims[1],(ims[0].width+25,65)); t=ImageDraw.Draw(im); t.text((8,8),NAME[no],font=F(18),fill='black'); t.text((8,34),'지금(빨강 = 사다리)',font=F(16),fill='black'); t.text((ims[0].width+30,34),'바꾼 모습(주황 = 계단)',font=F(18),fill='black'); im.save(O/f'{no}.png'); return no,im.size
if __name__=='__main__':
    from concurrent.futures import ThreadPoolExecutor
    for n in map(int,a0 or list(NAME)): print(one(n))
