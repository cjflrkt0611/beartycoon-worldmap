"""사용자가 직접 풀어 볼 시험 세계: 평지에 원판 서른다섯 개(남쪽 = 새 21~35호, 북쪽 = 1~20호). 인자: 임시 폴더 → saves/BearTycoon_사당시험. --임시 = 만들기만(보정시험/c_world.py 로 시험한 뒤 옮김)"""
import sys,os,re,time,subprocess,pathlib,glob,gzip,shutil,json; R=pathlib.Path(sys.argv[1]); H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H)); import 사당팩 as K, 입구쓰기 as I
T=pathlib.Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves'))/'BearTycoon_사당시험'; assert not T.exists() or '--다시' in sys.argv or '--임시' in sys.argv; w=R/'w'; (w/'datapacks').mkdir(parents=True)
P={s:(((s-1)%5-2)*-14 if s>20 else ((s-1)%5-2)*14,12+16*((s-21)//5) if s>20 else -12-16*((s-1)//5)) for s in range(1,36)}; D={s:(x+.5,-60,z+.5,x+.5,-60,z+(6.5 if s<=20 else -5.5),180 if s<=20 else 0) for s,(x,z) in P.items()}; K.만들기(w/'datapacks/bt_shrine',D,8,'@a',1200)
J=glob.glob(os.path.expandvars(r'%LOCALAPPDATA%\Packages\Microsoft.4297127D64EC6_*\LocalCache\Local\runtime\java-runtime-epsilon\windows-x64\java-runtime-epsilon\bin\java.exe'))[0]
(R/'eula.txt').write_text('eula=true\n'); (R/'server.properties').write_text('level-name=w\nlevel-type=minecraft\\:flat\nonline-mode=false\nserver-ip=127.0.0.1\nserver-port=25588\ngamemode=creative\nspawn-monsters=false\ngenerate-structures=false\npause-when-empty-seconds=-1\n'); L=R/'out.log'
p=subprocess.Popen([J,'-Xmx2G','-Dstdout.encoding=UTF-8','-Dstdin.encoding=UTF-8','-Dfile.encoding=UTF-8','-cp',(H.parents[1]/'Editing/09-4b/srv/cp.txt').read_text().strip(),'net.minecraft.server.Main','--nogui'],cwd=R,stdin=subprocess.PIPE,stdout=open(L,'w',encoding='utf8'),stderr=subprocess.STDOUT,text=True,encoding='utf8'); rd=lambda:L.read_text(encoding='utf8',errors='replace'); t=time.time()
while 'Done (' not in rd() and p.poll() is None and time.time()-t<120: time.sleep(.5)
c=['forceload add -48 -80 48 64','gamerule minecraft:advance_time false','gamerule minecraft:advance_weather false','gamerule minecraft:spawn_mobs false','time set noon','setworldspawn 0 -60 0','gamerule minecraft:respawn_radius 0']
for s,(x,z) in P.items():
    pal=I.PAL[I.SITE[s][3]] if s<=20 else [K.Q.THEME[s][1]]; x=int(x); c+=[f'fill {x-2} -61 {z-2} {x+2} -61 {z+2} minecraft:polished_deepslate',f'fill {x-1} -61 {z-1} {x+1} -61 {z+1} minecraft:{pal[0]}',f'fill {x-1} -62 {z-1} {x+1} -62 {z+1} minecraft:sea_lantern',f'summon minecraft:text_display {x+.5} -57 {z+.5} {{billboard:"center",text:{json.dumps({"text":f"{s}호 {K.NAME[s]}","color":"gold" if s>20 else "aqua"},ensure_ascii=False)},brightness:{{sky:15,block:15}},transformation:{{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[1.8f,1.8f,1.8f]}}}}']
c+=[f'summon minecraft:text_display 0.5 -57.5 {z}.5 {{billboard:"center",text:{json.dumps({"text":t,"color":"white"},ensure_ascii=False)},brightness:{{sky:15,block:15}}}}' for z,t in((5,'앞쪽: 새 사당 21~35호'),(-5,'뒤쪽: 사당 1~20호'))]
p.stdin.write(''.join(q+'\n' for q in c)); p.stdin.flush(); time.sleep(5); p.stdin.write('forceload remove all\nsave-all flush\nstop\n'); p.stdin.flush(); p.wait(60); print([l[-200:] for l in rd().splitlines() if re.search('Unknown|Incorrect|Failed|No such|Expected|Invalid',l)][:8]); print(rd().count('Summoned new'),'표지',rd().count('Successfully filled'),'채움')
f=w/'level.dat'; b=bytearray(gzip.decompress(f.read_bytes())); i=b.find(b'allowCommands'); print('명령 허용 자리',i,b[i+13] if i>0 else None); 
if i>0: b[i+13]=1
i=b.find(b'LevelName'); n=int.from_bytes(b[i+9:i+11],'big'); nm='BearTycoon_사당시험'.encode(); b[i+9:i+11+n]=len(nm).to_bytes(2,'big')+nm; f.write_bytes(gzip.compress(bytes(b)))
if '--임시' in sys.argv: print('만들기만',w); sys.exit()
if T.exists(): shutil.rmtree(T)
shutil.copytree(w,T,ignore=shutil.ignore_patterns('session.lock')); print(T,sum(q.stat().st_size for q in T.rglob('*') if q.is_file())//1024,'KB')
