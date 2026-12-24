"""누르는 상자마다: 바닥에 서서(눈 1.62) 3칸 안에서 다른 상자·블록에 가리지 않고 겨눌 수 있는 자리가 있나"""
from 손님 import *
ss=[int(v) for v in sys.argv[1:]]; R=TMP/f'pk{ss[0]}'; rooms=K.만들기(R,{k:(.5,0,.5,.5,0,9.5,0) for k in ss},1,'@a'); nm=np.array([q.split('[')[0].split(':')[-1] for q in K.B.io.REG.keys]); fr=np.isin(nm,('air','light','lava','water','end_rod')) 
for k in ss:
    m=rooms[k]; A=~fr[m.V]; T=(R/f'data/bt_shrine/function/s{k}/start.mcfunction').read_text(encoding='utf8'); n=lambda t:float(t[1:] or 0)
    bx=[(n(a),n(b),n(c),float(w),float(h),int(g),i) for a,b,c,w,h,g,i in re.findall(r'summon minecraft:interaction (\S+) (\S+) (\S+) \{width:([\d.]+)f,height:([\d.]+)f.*?"g(\d+)","(i\d+)"',T)]
    if not bx: continue
    LO=np.array([(b[0]-b[3]/2,b[1],b[2]-b[3]/2) for b in bx]); HI=np.array([(b[0]+b[3]/2,b[1]+b[4],b[2]+b[3]/2) for b in bx]); g=np.array([b[5] for b in bx]); sol=lambda x,y,z:A[y+m.Y0,z+12,x+15]
    def ray(E,P,G):      # 처음 걸리는 상자
        d=P-E; L=np.linalg.norm(d); d=d/L
        with np.errstate(all='ignore'): t1=(LO[G]-E)/d; t2=(HI[G]-E)/d
        a=np.minimum(t1,t2).max(1); b=np.maximum(t1,t2).min(1); hit=(a<=b)&(b>=0)&(a<=3.0); a=np.where(a<0,0,a); 
        if not hit.any(): return None
        j=np.argmin(np.where(hit,a,99)); tt=a[j]
        for q in np.arange(0,tt-.02,.03):
            c=E+d*q; 
            if sol(*np.floor(c).astype(int)): return None
        return G[j]
    out=collections.defaultdict(list)
    for j,b in enumerate(bx):
        G=np.where(g==b[5])[0]; C=(LO[j]+HI[j])/2; best={}
        for ey,tag in((1.62,'서서'),(1.62+1.24,'뛰어서')):
            ok=False
            for x in np.arange(b[0]-3.2,b[0]+3.3,.45):
                for z in np.arange(b[2]-3.2,b[2]+3.3,.45):
                    X,Z=int(np.floor(x)),int(np.floor(z))
                    if not(-14<=X<14): continue
                    if sol(X,0,Z) or sol(X,1,Z) or not sol(X,-1,Z): continue
                    if any(sol(int(np.floor(x+u)),0,int(np.floor(z+v))) for u in(-.3,.3) for v in(-.3,.3)): continue
                    E=np.array([x,ey,z]); 
                    for P in(C,(LO[j]*.9+HI[j]*.1)*[0,1,0]+C*[1,0,1],np.clip(E,LO[j]+.05*(HI[j]-LO[j]),HI[j]-.05*(HI[j]-LO[j]))):
                        if ray(E,P,G)==j: ok=True; break
                    if ok: break
                if ok: break
            best[tag]=ok
        out[(b[5],best['서서'],best['뛰어서'])].append(b[6])
    for q,v in sorted(out.items()): print(k,'단계',q[0],'서서 닿음',q[1],'뛰어서',q[2],len(v),v if not q[1] else '')
