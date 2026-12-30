"""정본에서 여섯 자리 리전만 복사해 실제 팩으로 세워 보고, 발밑·몸칸·보는 자리를 잰다. python 정본시험.py <새 폴더>"""
import glob,os,pathlib,re,shutil,subprocess,sys,time; from 카드 import G,M
B=pathlib.Path(sys.argv[1]); W=pathlib.Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치')); SRC=pathlib.Path('../09-4b/srv').resolve(); D='dimensions/minecraft/overworld'
RG={(int(v[0])>>9,int(v[2])>>9) for g in G for v in g['사람'].values()}
(B/'w').mkdir(parents=True); shutil.copy2(W/'level.dat',B/'w'); shutil.copytree(W/'datapacks',B/'w/datapacks'); shutil.copytree(W/'data',B/'w/data',ignore=shutil.ignore_patterns('bt_place'))
if not (B/'w/datapacks/bt_npc').exists(): shutil.copytree('팩/bt_npc',B/'w/datapacks/bt_npc')
for s in os.listdir(W/D):
    p=W/D/s
    if s in('region','entities','poi'):
        (B/'w'/D/s).mkdir(parents=True); [shutil.copy2(p/f'r.{a}.{b}.mca',B/'w'/D/s) for a,b in RG if (p/f'r.{a}.{b}.mca').exists()]
    elif p.is_dir(): shutil.copytree(p,B/'w'/D/s)
for d in os.listdir(W/'dimensions'):
    if d not in('minecraft','bt_place'): shutil.copytree(W/'dimensions'/d,B/'w/dimensions'/d)
(B/'eula.txt').write_text('eula=true\n'); (B/'server.properties').write_text('level-name=w\nonline-mode=false\nserver-ip=127.0.0.1\nserver-port=25596\npause-when-empty-seconds=-1\nview-distance=4\n')
J=glob.glob(os.path.expandvars(r'%LOCALAPPDATA%\Packages\Microsoft.4297127D64EC6_*\LocalCache\Local\runtime\java-runtime-epsilon\windows-x64\java-runtime-epsilon\bin\java.exe'))[0]
L=B/'out.log'; R=lambda:L.read_text(encoding='utf8',errors='replace'); p=subprocess.Popen([J,'-Xmx4G','-Dstdout.encoding=UTF-8','-Dstdin.encoding=UTF-8','-Dfile.encoding=UTF-8','-cp',(SRC/'cp.txt').read_text().strip(),'net.minecraft.server.Main','--nogui'],cwd=B,stdin=subprocess.PIPE,stdout=open(L,'w',encoding='utf8'),stderr=subprocess.STDOUT,text=True,encoding='utf8')
say=lambda c,t=.05:(p.stdin.write(c+'\n'),p.stdin.flush(),time.sleep(t)); t0=time.time()
while time.time()-t0<60 and p.poll() is None and 'Done (' not in R(): time.sleep(.5)
say('datapack list enabled')
for g in G: x,y,z=map(int,list(g['사람'].values())[0][:3]); say(f'forceload add {x-16} {z-16} {x+16} {z+16}')
time.sleep(5); say('schedule clear bt_npc:tick',.3)
for g in G: say(f'say 자리 {g["번호"]}'); say(f'function bt_npc:g{g["번호"]}/spawn')
time.sleep(1)
for g in G:
    say(f'say 셈 {g["번호"]}'); say(f'execute if entity @e[tag=bt_npc_g{g["번호"]}]')
    for k,(x,y,z,_,_,sit) in list(g['사람'].items())+[('보는자리',(*g['보기'],0,0,False))]:
        fx,fz=int(x//1),int(z//1); say(f'say {k} 발밑·발칸·머리칸'); yy=int(y//1); say(f'execute if block {fx} {yy-1} {fz} #minecraft:replaceable run say 발밑 빔 {k}')
        for h in (0,1):
            say(f'execute unless block {fx} {yy+h} {fz} #minecraft:replaceable run say 몸칸 막힘 {k} {h}')
            if k in M and not sit:
                say(f'execute as @e[tag=bt_npc_b_{k}] at @s unless block ~ ~{h} ~ #minecraft:replaceable run say 몸 막힘 {k}')
[say(f'data get entity @e[tag=bt_npc_b_{k},limit=1] Pos') for g in G for k in g['사람']]; say('save-all flush',3); say('stop',0)
try: p.wait(60)
except subprocess.TimeoutExpired: p.kill()
s=[re.sub(r'^\[[\d:]+\] \[[^\]]*/(\w+)\]: ',r'\1 ',l) for l in R().splitlines()]; print('\n'.join(l[:230] for l in s if not re.search('Saving|Threaded|Marked|WARNING|Running function',l))[-5000:])
