"""정본 사본(입구 둘레 리전만, 실제로 들어간 팩 그대로)에서 진짜 접속자로 입장·도착·포기·돌아옴. 인자: 새 폴더 이름(%TEMP%/rev18 아래) 포트 사당번호들 [세계=<풀어 놓은 배포본 폴더>]"""
import sys,os,pathlib,shutil,subprocess,time,re; _w=[v[3:] for v in sys.argv if v.startswith('세계=')]; _k=[int(v) for v in sys.argv[3:] if v.isdigit()]; sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent/'보정시험')); from 손님 import *; nm,port=sys.argv[1],int(sys.argv[2]); sys.argv=['x']; import 입구쓰기 as I
W=pathlib.Path(_w[0]) if _w else I.L.AR.parents[3]; AR=W/'dimensions/minecraft/overworld/region'; KS=_k or list(I.SITE); A={k:I.자리(k) for k in KS}; OLD1=(3231.5,92,3341.0)
def 사본(w):
    w.mkdir(parents=True); [shutil.copy2(p,w/p.name) for p in W.iterdir() if p.is_file() and p.name!='session.lock']
    for d in('datapacks','data'): (W/d).exists() and shutil.copytree(W/d,w/d)
    d=w/'dimensions/minecraft/overworld/region'; d.mkdir(parents=True,exist_ok=True); need={(int(x+i)>>9,int(z+j)>>9) for x,_,z,*_r in [*A.values(),*([OLD1] if 1 in KS else [])] for i in(-60,60) for j in(-60,60)}; [shutil.copy2(AR/f'r.{a}.{b}.mca',d) for a,b in need if (AR/f'r.{a}.{b}.mca').exists()]
class C(Srv):
    def __init__(s):
        o,f,p=K.만들기,subprocess.Popen,TMP/nm; K.만들기=lambda *a:{}
        def P(*a,**k): shutil.rmtree(p/'w'); 사본(p/'w'); return f(*a,**k)
        subprocess.Popen=P
        try: Srv.__init__(s,nm,port,[])
        finally: subprocess.Popen=f; K.만들기=o
s=C(); bad=0
def ok(t,c,x=''):
    global bad; bad+=not c; c or pr('실패',t,x)
try:
    pr(s.ask('datapack list enabled')[-330:]); B_=[s.join(f'p{i}') for i in range(3)]; time.sleep(3); pr('접속 자리',[s.pos(b.name) for b in B_])
    if 1 in KS: a=B_[0]; s.ask(f'execute in overworld run tp {a.name} {" ".join(map(str,OLD1))}'); time.sleep(2); pr('옛 자리에 있나',s.pos(a.name)); time.sleep(5); ok('옛 1호 자리는 이제 안 끌고 감',not s.dim(a.name),s.pos(a.name))
    for q in range(0,len(KS),3):
        g=list(zip(B_,KS[q:q+3]))
        s.ask(*[f'execute in overworld run tp {a.name} {A[k][3]} {A[k][4]} {A[k][5]}' for a,k in g]); time.sleep(2.5)
        for a,k in g: p=s.pos(a.name); abs(p[0]-A[k][3])<2 and abs(p[2]-A[k][5])<2 or ok(f'{k}호 앞에 섬',False,p)
        for a,k in g: x,y,z=A[k][:3]; pa=I.PAL[I.SITE[k][3]][0]; ok(f'{k}호 원판·빛 유리',s.wait(lambda:all('passed' in s.ask(f'execute in overworld run execute if block {int(x-.5)} {int(y)-1} {int(np.floor(z))+d} minecraft:{b}').lower() for d,b in((0,pa),(1,'polished_deepslate'))),20))
        s.ask(*[f'execute in overworld run tp {a.name} {A[k][0]} {A[k][1]} {A[k][2]}' for a,k in g])
        for a,k in g: ok(f'{k}호 입장',s.wait(lambda:s.dim(a.name),14))
        time.sleep(1.2)
        for a,k in g: p=s.pos(a.name); ok(f'{k}호 도착 자리',p and abs(p[0]-256)<2 and abs(p[2]-k*256)<2,p); s.st(k)==1 or k in(1,2) or ok(f'{k}호 단계',False,s.st(k))
        if 1 in KS and q==0: a=B_[0]; s.ask(f'execute in bt_shrine:room run tp {a.name} 256 60 288'); a.solid=lambda x,y,z:y<=40; a.phys=True; ok('1호 구덩이에 떨어지면 되돌아옴',s.wait(lambda:s.pos(a.name)[1]>=64 and s.pos(a.name)[2]<275,5),s.pos(a.name)); a.phys=False
        s.ask(*[f'scoreboard players set {a.name} bt_quit 1' for a,k in g])
        for a,k in g: ok(f'{k}호 포기 → 입구',s.wait(lambda:not s.dim(a.name),12))
        time.sleep(4)
        for a,k in g: p=s.pos(a.name); bx,by,bz=A[k][3:6]; ok(f'{k}호 입구 앞에 서 있고 다시 안 끌려감',p and not s.dim(a.name) and abs(p[0]-bx)<1.5 and abs(p[2]-bz)<1.5 and abs(p[1]-by)<.6,p)
        for a,k in g: x,y,z=A[k][3:6]; ok(f'{k}호 돌아온 자리 빈칸·발밑 땅','passed' in s.ask(f'execute in overworld run execute unless block {int(np.floor(x))} {int(y)-1} {int(np.floor(z))} minecraft:air').lower())
finally: s.stop()
pr(nm,'본 사당',len(KS),'실패',bad)
