"""38-0 NPC가 서버에 주는 부담 재기(사람 수를 늘려 가며 NPC 끔/켬). python 부하재기.py <새 폴더> 1,5,10,20  (시험팩은 옆 폴더 시험팩, bt_npc는 고치지 않은 원래 팩)"""
import glob,os,pathlib,re,shutil,subprocess,sys,time,json,collections; from 카드 import G,M
import math; PART=0; N_=sys.argv[2]; ORD=['새벽녘마을','삐거덕마을','뭉게굴뚝단지','모락모락마을','매마린마을','소곤잎새마을','휘파람마을','그믐달마을','재투성이마을','잠긴종마을']; A=[(g['마을'],*v[:3]) for g in G for v in g['사람'].values()]
def best(v): q=[a for a in A if a[0]==v]; return max(q,key=lambda a:sum(math.hypot(a[1]-b[1],a[3]-b[3])<62 for b in A)) if q else None
PT=[p for p in map(best,ORD) if p]; print([(p[0],sum(math.hypot(p[1]-b[1],p[3]-b[3])<62 for b in A)) for p in PT]); G_=[dict(사람={0:p[1:]}) for p in PT]
B=pathlib.Path(sys.argv[1]); W=pathlib.Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치')); SRC=pathlib.Path('../09-4b/srv').resolve(); D='dimensions/minecraft/overworld'
RG={((int(v[0])+a)>>9,(int(v[2])+b)>>9) for g in G_ for v in g['사람'].values() for a in(-150,0,150) for b in(-150,0,150)}
(B/'w').mkdir(parents=True); shutil.copy2(W/'level.dat',B/'w'); shutil.copytree(W/'data',B/'w/data',ignore=shutil.ignore_patterns('bt_place')); shutil.copytree(B.parent/'시험팩',B/'w/datapacks',ignore=shutil.ignore_patterns('bt_npc*')); shutil.copytree('팩/bt_npc',B/'w/datapacks/bt_npc')
for s in os.listdir(W/D):
    p=W/D/s
    if s in('region','entities','poi'): (B/'w'/D/s).mkdir(parents=True); [shutil.copy2(p/f'r.{a}.{b}.mca',B/'w'/D/s) for a,b in RG if (p/f'r.{a}.{b}.mca').exists()]
    elif p.is_dir(): shutil.copytree(p,B/'w'/D/s)
(B/'eula.txt').write_text('eula=true\n'); (B/'server.properties').write_text(f'level-name=w\nonline-mode=false\nserver-ip=127.0.0.1\nserver-port=25660\npause-when-empty-seconds=-1\nview-distance=8\nsimulation-distance=6\nspawn-protection=0\n')
(B/'일.txt').write_text('부하\t'+N_+'\n'+'\n'.join('\t'.join(map(str,(p[1],p[2]+1,p[3]))) for p in PT),encoding='utf8')
J=glob.glob(os.path.expandvars(r'%LOCALAPPDATA%\Packages\Microsoft.4297127D64EC6_*\LocalCache\Local\runtime\java-runtime-epsilon\windows-x64\java-runtime-epsilon\bin\java.exe'))[0]; JT=os.path.expandvars(r'%TEMP%\claude\s\160715172789\scratchpad\jt3'); t0=time.time()
p=subprocess.Popen([J,'-Xmx4G','--add-opens','java.base/java.lang=ALL-UNNAMED','-Dstdout.encoding=UTF-8','-Dfile.encoding=UTF-8','-cp',JT+';'+(SRC/'cp.txt').read_text().strip(),'말풍선시험','일.txt','결과.txt','--nogui'],cwd=B,stdin=subprocess.PIPE,stdout=open(B/'out.log','w',encoding='utf8'),stderr=subprocess.STDOUT)
try: p.wait(1500)
except subprocess.TimeoutExpired: p.kill()
log=(B/'out.log').read_text(encoding='utf8',errors='replace').splitlines(); err=[l[:260] for l in log if re.search('ERROR|Exception|Failed to load|Unknown|Incorrect',l)]
R=(B/'결과.txt').read_text(encoding='utf8').splitlines() if (B/'결과.txt').exists() else []; by=collections.defaultdict(list)
for l in R: print(l[:900])
print('오류',len(err),err[:4])
