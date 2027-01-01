"""목록을 세계 복사본에 써서 서버로 돌리고 다시 읽어 대조. python 시험.py <새 폴더> <목록 npz> <포트>"""
import glob,os,pathlib,re,shutil,subprocess,sys,time,json,collections,importlib.util
H=pathlib.Path(__file__).resolve().parent; B=pathlib.Path(sys.argv[1]).resolve(); FN=sys.argv[2]; PT=sys.argv[3]; W=pathlib.Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치')); D='dimensions/minecraft/overworld'; os.chdir(H)
sys.argv=['x']; SRCP=H.parents[1]/'Source'; sys.path.insert(0,str(SRCP)); import numpy as np
sp=importlib.util.spec_from_file_location('bw',SRCP/'22-7_배열쓰기.py'); M=importlib.util.module_from_spec(sp); sp.loader.exec_module(M)
d0=np.load(FN); RG=sorted({(int(a),int(b)) for a,b in np.unique(d0['c'][:,[0,2]]>>9,axis=0)}); RC=sorted({(int(a+i)>>9,int(b+j)>>9) for a,b in np.unique(d0['c'][:,[0,2]]>>4<<4,axis=0) for i in(-112,0,127) for j in(-112,0,127)}); (B/'w').mkdir(parents=True);   # RC: 옆 리전도(없으면 게임이 딴 땅을 만들어 물이 들이침)
shutil.copy2(W/'level.dat',B/'w'); shutil.copytree(W/'data',B/'w/data',ignore=shutil.ignore_patterns('bt_place'))
for s in('region','entities','poi'):
    (B/'w'/D/s).mkdir(parents=True); [shutil.copy2(f,B/'w'/D/s) for f in [W/D/s/f'r.{a}.{b}.mca' for a,b in RC] if f.exists()]
for s in os.listdir(W/D):
    if (W/D/s).is_dir() and s not in('region','entities','poi'): shutil.copytree(W/D/s,B/'w'/D/s)
M.L.AR=B/'w'/D/'region'; assert str(W) not in str(M.L.AR); print('복사본에 씀',[M.work(('write','시험',[FN],a,b)) for a,b in RG],flush=True)
SRC=(H/'../09-4b/srv').resolve(); (B/'eula.txt').write_text('eula=true\n'); (B/'server.properties').write_text('level-name=w\nonline-mode=false\nserver-ip=127.0.0.1\nserver-port='+PT+'\npause-when-empty-seconds=-1\nview-distance=4\n')
J=glob.glob(os.path.expandvars(r'%LOCALAPPDATA%\Packages\Microsoft.4297127D64EC6_*\LocalCache\Local\runtime\java-runtime-epsilon\windows-x64\java-runtime-epsilon\bin\java.exe'))[0]
L=B/'out.log'; R=lambda:L.read_text(encoding='utf8',errors='replace'); p=subprocess.Popen([J,'-Xmx4G','-Dstdout.encoding=UTF-8','-Dstdin.encoding=UTF-8','-Dfile.encoding=UTF-8','-cp',(SRC/'cp.txt').read_text().strip(),'net.minecraft.server.Main','--nogui'],cwd=B,stdin=subprocess.PIPE,stdout=open(L,'w',encoding='utf8'),stderr=subprocess.STDOUT,text=True,encoding='utf8')
say=lambda c,t=.03:(p.stdin.write(c+'\n'),p.stdin.flush(),time.sleep(t)); t0=time.time()
while time.time()-t0<50 and p.poll() is None and 'Done (' not in R(): time.sleep(.5)
cc=np.unique(d0['c'][:,[0,2]]>>4,axis=0)
for z in np.unique(cc[:,1]): x=cc[cc[:,1]==z,0]; br=np.split(x,np.nonzero(np.diff(x)>6)[0]+1); [say(f'forceload add {int(q[0])*16} {int(z)*16} {int(q[-1])*16} {int(z)*16}') for q in br]
time.sleep(9)
# 물 가장자리와 흐르는 물을 건드려 본다: 수면 위 빈칸에 돌을 놓았다 지움
k=[str(q) for q in d0['keys']]; c=d0['c']; isw=np.array([q=='minecraft:water[level=0]' for q in k])[d0['a']]; flw=np.array([q.startswith('minecraft:water[level=') and q!='minecraft:water[level=0]' for q in k])[d0['a']]; pos=set(map(tuple,c[isw].tolist())); al={tuple(p):k[a] for p,a in zip(c[isw|flw].tolist(),d0['a'][isw|flw])}
ed=[p for p in pos if (p[0],p[1]+1,p[2]) not in al and any((p[0]+a,p[1],p[2]+b) not in al for a,b in((1,0),(-1,0),(0,1),(0,-1)))]; ed=sorted(ed)[::9]; fw=sorted(tuple(p) for p in c[isw|flw].tolist() if al[tuple(p)].endswith('level=1]')); print('건드릴 자리',len(ed),len(fw),flush=True)
for x,y,z in ed: say(f'setblock {x} {y+1} {z} stone keep',.0015)
time.sleep(1); [say(f'fill {x} {y+1} {z} {x} {y+1} {z} air replace stone',.0015) for x,y,z in ed]; [say(f'setblock {x} {y} {z} air',.0015) for x,y,z in fw]; say('tick sprint 2400'); time.sleep(20)
say('gamerule random_tick_speed 40'); time.sleep(14)
for q in('falling_block','item'): say(f'execute if entity @e[type={q}]')
say('execute as @e[type=item] run data get entity @s Item'); say('execute as @e[type=item] run data get entity @s Pos'); say('execute as @e[type=falling_block] run data get entity @s Pos'); say('execute as @e[type=falling_block] run data get entity @s BlockState.Name'); say('save-all flush',4); say('stop')
try: p.wait(40)
except subprocess.TimeoutExpired: p.kill()
T=R().splitlines(); print('불러온 줄',sum('Marked' in l for l in T),[l[33:120] for l in T if 'Test ' in l]); print('떨어진 아이템',[l[33:220] for l in T if 'entity data' in l and 'Falling' not in l and '떨어지' not in l]); FB=[l.split('data: ')[1] for l in T if 'entity data' in l and ('Falling' in l or 'falling' in l or 'Sand' in l or 'Gravel' in l)]; print('떨어지는 블록',len(FB),FB[:3],FB[-2:]); print('오류',[l[:200] for l in T if re.search('ERROR|Exception',l) and 'beartycoon:' not in l][:8])
io=M.io; bad=collections.Counter(); ex={}; A=M.ids(d0['keys'])[d0['a']]; c=d0['c']; tot=0; OUTQ=[]
for a_,b_ in RG:
    raw=(M.L.AR/f'r.{a_}.{b_}.mca').read_bytes(); mr=(c[:,0]>>9==a_)&(c[:,2]>>9==b_); cr=c[mr]; Ar=A[mr]; ci=((cr[:,2]&511)>>4)*32+((cr[:,0]&511)>>4)
    for i in np.unique(ci):
        v=io.chunk_volume(io.parse(io.payload(raw,int(i)))[1]); m=ci==i; q=cr[m]; now=v[q[:,1]+64,q[:,2]&15,q[:,0]&15]; f=now!=Ar[m]
        wt_=np.array([n=='water' for n in io.REG.names]); tot+=0
        for a,b,e in zip(Ar[m][f],now[f],q[f]): t=(io.REG.keys[a][10:],io.REG.keys[b][10:]); bad[t]+=1; ex.setdefault(t,e.tolist())
        # 목록 밖으로 새로 생긴 물
        raw0=(W/D/'region'/f'r.{a_}.{b_}.mca'); OUTQ.append((a_,b_,int(i),v,q))
import functools; rb=functools.lru_cache(None)(lambda a,b:(W/D/'region'/f'r.{a}.{b}.mca').read_bytes()); wn=np.array([n=='water' for n in io.REG.names]); sp_=0; sx=[]; SET=[]
for a_,b_,i,v,q in OUTQ:
    v0=io.chunk_volume(io.parse(io.payload(rb(a_,b_),i))[1]); wn=np.array([n=='water' for n in io.REG.names]); n_=wn[v]&~wn[v0]; n_[q[:,1]+64,q[:,2]&15,q[:,0]&15]=0
    L0=np.array([io.REG.keys[j].startswith('minecraft:water[level=') and not io.REG.keys[j].endswith('level=0]') for j in range(len(io.REG.keys))]); am=np.array([n in('air','cave_air') for n in io.REG.names]); des=v0.copy(); mm=(d0['c'][:,0]>>4==a_*32+i%32)&(d0['c'][:,2]>>4==b_*32+i//32); qq=d0['c'][mm]; des[qq[:,1]+64,qq[:,2]&15,qq[:,0]&15]=A[mm]; fz=np.argwhere(L0[v]&am[des]); [SET.append((int(e[2])+(i%32)*16+a_*512,int(e[0])-64,int(e[1])+(i//32)*16+b_*512,io.REG.keys[v[tuple(e)]],io.REG.keys[v0[tuple(e)]])) for e in fz]
    if n_.any(): sp_+=int(n_.sum()); p=np.argwhere(n_)[0]; sx.append((int(p[2])+(i%32)*16+a_*512,int(p[0])-64,int(p[1])+(i//32)*16+b_*512))
json.dump(SET,open('_자리잡은물_'+os.path.basename(FN)[1:-4]+'.json','w')); print('자리 잡은 흐르는 물',len(SET))
print('목록 밖 새 물',sp_,sx[:10])
print('대조',len(c),'달라짐',sum(bad.values()),[(k_,n,ex[k_]) for k_,n in bad.most_common(14)],'초',round(time.time()-t0))
