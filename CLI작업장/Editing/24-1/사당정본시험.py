"""정본 사본(입구 둘레 리전만, 실제로 들어간 팩 그대로)에서 진짜 접속자로 1·2호 드나들기. 인자: 새 폴더 이름(%TEMP%/rev18 아래) 포트"""
import sys,os,pathlib,shutil,subprocess,time,re; sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent/'보정시험')); from 손님 import *; import 입구쓰기 as I
nm,port=sys.argv[1],int(sys.argv[2]); W=pathlib.Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치')); A={k:I.자리(k) for k in(1,2)}
def 사본(w):
    w.mkdir(parents=True); [shutil.copy2(p,w/p.name) for p in W.iterdir() if p.is_file() and p.name!='session.lock']
    for d in('datapacks','data'): (W/d).exists() and shutil.copytree(W/d,w/d)
    for p in W.rglob('r.5.4.mca'):
        if p.parent.name=='region': d=w/p.parent.relative_to(W); d.mkdir(parents=True,exist_ok=True); [shutil.copy2(p.parent/f'r.{q}.mca',d) for q in('5.4','5.5','6.6','6.5')]
class C(Srv):
    def __init__(s):
        o,f,p=K.만들기,subprocess.Popen,TMP/nm; K.만들기=lambda *a:{}
        def P(*a,**k): shutil.rmtree(p/'w'); 사본(p/'w'); return f(*a,**k)
        subprocess.Popen=P
        try: Srv.__init__(s,nm,port,[])
        finally: subprocess.Popen=f; K.만들기=o
s=C(); bad=0
def ok(t,c,x=''):
    global bad; bad+=not c; pr('통과' if c else '실패',t,x)
try:
    pr(s.ask('datapack list enabled')[-330:]); a=s.join('p1')
    for k in(1,2):
        x,y,z,bx,by,bz,_=A[k]; s.ask(f'execute in overworld run tp {a.name} {bx} {by} {bz}'); time.sleep(2.5); s.ask(f'execute in overworld run tp {a.name} {x} {y} {z}'); ok(f'{k}호 입장',s.wait(lambda:s.dim(a.name),12)); time.sleep(1.2); q=s.pos(a.name); ok(f'{k}호 도착 자리',abs(q[0]-256)<2 and abs(q[2]-k*256)<2,q)
        if k==1:
            c=s.core(1); s.ask(f'execute in bt_shrine:room run tp {a.name} 256 60 288'); a.solid=lambda x,y,z:y<=40; a.phys=True; ok('구덩이에 떨어지면 되돌아옴',s.wait(lambda:s.pos(a.name)[1]>=64 and s.pos(a.name)[2]<275,5),s.pos(a.name))
        s.ask(f'scoreboard players set {a.name} bt_quit 1'); ok(f'{k}호 포기 → 입구',s.wait(lambda:not s.dim(a.name),12)); time.sleep(4); q=s.pos(a.name); ok(f'{k}호 입구 앞에 서 있고 다시 안 끌려감',not s.dim(a.name) and abs(q[0]-bx)<1.5 and abs(q[2]-bz)<1.5 and abs(q[1]-by)<.6,q)
finally: s.stop()
print('실패',bad)
