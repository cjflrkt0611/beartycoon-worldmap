"""시험 세계 복사본에서 원판 35곳: 들어가기 → 방 확인 → 포기 → 원판 옆으로. 인자: 이름 포트 시작 끝 [세계 폴더]"""
from 손님 import *; import shutil
nm,port,a0,a1=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); SV=pathlib.Path(sys.argv[5] if len(sys.argv)>5 else os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_사당시험'))
class W(Srv):
    def __init__(s):
        o=K.만들기; K.만들기=lambda *a:{}; p=TMP/nm; shutil.rmtree(p,ignore_errors=True); cp=shutil.copytree(SV,TMP/(nm+'_w'),dirs_exist_ok=True)
        mk=pathlib.Path.mkdir; f=subprocess.Popen
        def P(*a,**k): shutil.rmtree(p/'w'); shutil.move(str(cp),str(p/'w')); return f(*a,**k)
        subprocess.Popen=P; 
        try: Srv.__init__(s,nm,port,[])
        finally: subprocess.Popen=f; K.만들기=o
s=W(); PZ={k:(((k-1)%5-2)*-14 if k>20 else ((k-1)%5-2)*14,12+16*((k-21)//5) if k>20 else -12-16*((k-1)//5)) for k in range(1,36)}; bad=[]
try:
    bs=[s.join(f'p{i}') for i in range(3)]; ks=list(range(a0,a1+1))
    for j in range(0,len(ks),3):
        g=list(zip(bs,ks[j:j+3])); s.ask(*[f'tp {b.name} {PZ[k][0]+.5} -60 {PZ[k][1]+.5}' for b,k in g])
        for b,k in g:
            if not s.wait(lambda:s.dim(b.name),12): bad.append((k,'안 들어감')); continue
        time.sleep(1)
        for b,k in g:
            q=s.pos(b.name); (abs(q[0]-256)<2 and abs(q[2]-k*256)<2) or bad.append((k,'자리',q)); s.st(k)==1 or k==2 or bad.append((k,'단계',s.st(k)))
        s.ask(*[f'scoreboard players set {b.name} bt_quit 1' for b,k in g]); time.sleep(.6)
        for b,k in g:
            q=s.pos(b.name); (not s.dim(b.name) and abs(q[0]-PZ[k][0]-.5)<1 and 4<abs(q[2]-PZ[k][1])<8) or bad.append((k,'돌아온 자리',q))
    pr(a0,a1,'어긋남',bad)
finally: s.stop()
