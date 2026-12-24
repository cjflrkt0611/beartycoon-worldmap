"""오른쪽 클릭 사당을 접속 규약으로 끝까지. 인자: 포트 번호들. 걸어서(순간이동은 방 안 자리잡기만) 문·제단까지"""
from 손님 import *
port=int(sys.argv[1]); ss=[int(v) for v in sys.argv[2:]]; s=Srv(f'tc{port}',port,ss)
def pts(k):
    T=(s.R/f'w/datapacks/bt_shrine/data/bt_shrine/function/s{k}/start.mcfunction').read_text(encoding='utf8'); n=lambda t:float(t[1:] or 0); o={}
    for a_,b_,c_,g,i,r in re.findall(r'summon minecraft:interaction (\S+) (\S+) (\S+) .*?"g(\d+)","i(\d+)"(.*?)\]',T): o[int(g),int(i)]=(n(a_),n(b_),n(c_))
    return o
try:
    a=s.join('pA'); s.ask('gamemode survival pA')
    for k in ss:
        ok=s.enter(k,a); time.sleep(1.3); m=s.rooms[k]; Pz=pts(k); D=Q.J(k); pr('──',k,'입장',ok); a.solid=s.solidfn(k)
        def click(g,i,near=True,wait=.42):
            x,y,z=Pz[g,i]; e=a.ids(256+x,64+y,k*256+z)
            if not e: pr('  상자 없음',g,i); return
            if k!=18: s.ask(f'execute in bt_shrine:room run tp pA {256+x} 64 {k*256+z-(0 if k in(9,17) or (k==14 and i!=99) else -1.7 if k==14 else 1.9)}'); time.sleep(.06)
            a.hit(e[-1]); time.sleep(wait-.06)
        for lv,(aa,e) in enumerate(m.st,1):
            s.to(a,k,0,0,aa+1); time.sleep(.5); d=D[lv-1] if lv-1<len(D) else D[0]; t0=time.time()
            if k==3: inv=sorted(range(5),key=lambda i:d['차례'][i]); [click(lv,i,wait=.15) for i in inv]
            elif k==5: [click(lv,i) for i,(o,n) in enumerate(zip(d['처음'],d['답'][0])) if o!=n]
            elif k==7: [click(lv,i) for i,v in enumerate(d['답']) for _ in range(v)]
            elif k==9:
                s.to(a,k,0,0,aa+8)
                for i in range(d['n']):
                    for r in range(d['n']):
                        v=d['처음'][i][r]
                        while v!=d['답'][i][r]: v=Q.ROT(v); click(lv,i*d['n']+r,wait=.33)
            elif k==10: [click(lv,i,wait=.33) for i,v in enumerate(d['수']) for _ in range(v)]
            elif k==13: [click(lv,j) for j in d['답']]
            elif k==14:
                for g,c in enumerate(d['답']):
                    i=next(i*d['H']+r for i in range(d['W']) for r in range(d['H']) if d['무리'][i][r]==g); [click(lv,i) for _ in range(c)]
                click(lv,99); s.wait(lambda:s.st(k)>lv,12)
            elif k==16:
                for r,l in enumerate(d['길이']):
                    s.wait(lambda:s.score(s.core(k),'bt_n')==0 and s.score(s.core(k),'bt_ln')==r,20); M=[s.score(s.core(k),f'bt_m{q}') for q in range(l)]; [click(1,v,wait=.34) for v in M]
            elif k==17: [click(lv,i*d['n']+r) for i,r in d['답']]
            elif k==18:
                V=[s.score(f'@e[type=interaction,tag=q18,tag=g{lv},tag=i{i},x=256,y=64,z={k*256},distance=..115,limit=1]','bt_a') for i in range(25)]; s.to(a,k,-7.5,0,e-1.5); [click(lv,i,wait=.33) for i,v in enumerate(V) for _ in range(v)]
            time.sleep(.5); o=s.st(k)==lv+1; g=Q.THEME[k][0]+'_stained_glass'; pr('  단계',lv,'풀림',o,'문 열림',not s.blk(k,0,1,e+2,g),round(time.time()-t0),'초')
            if not o: s.ask(f'execute in bt_shrine:room run scoreboard players set {s.core(k)} bt_st {lv+1}')
            else:   # 문을 걸어서 지나감
                for x in range(-2,2):
                    for y in range(5): a.solid.O[x,y,e+2]=False
                s.to(a,k,0,0,e+.3); a.v=[0,0,0]; a.phys=True; time.sleep(.3); a.wish=(0,1); time.sleep(1.5); a.wish=(0,0); time.sleep(.2); a.phys=False; pr('   걸어서 문 지난 자리 z',s.rel(a,k)[2],'문',e+2)
        s.to(a,k,0,0,m.za+.5); a.v=[0,0,0]; a.phys=True; time.sleep(.3); a.wish=(0,1); a.jump=True; s.wait(lambda:not s.dim('pA'),6); a.jump=False; a.wish=(0,0); a.phys=False; pr('  제단까지 걸어 증표 → 입구',not s.dim('pA'),s.pos('pA'),'증표',s.score('pA',f'bt_done{k}'),'모드',s.ask('data get entity pA playerGameType').strip()[-20:]); time.sleep(.3); pr('  비움',s.score(f'#st_{k}_1','bt_s'),'남은 개체(플레이어 뺌)',s.ask(f'execute in bt_shrine:room run execute if entity @e[type=!player,x=0,y=0,z={k*256-60},dx=900,dy=200,dz=250]').strip()[-40:])
finally: s.stop()
