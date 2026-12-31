"""38-0 빈 서버에 가짜 사람(말풍선시험.java)을 넣고 NPC를 실제로 눌러 말풍선을 끝까지 넘겨 봄. python 대화시험.py <새 폴더> <묶음> <모두> [번호…]  (시험팩은 옆 폴더 시험팩, bt_npc는 고치지 않은 원래 팩)"""
import glob,os,pathlib,re,shutil,subprocess,sys,time,json,collections; from 카드 import G,M
PART,OF=int(sys.argv[2]),int(sys.argv[3]); only=set(map(int,sys.argv[4:])); GA=sorted([g for g in G if not only or g['번호'] in only],key=lambda g:(list(g['사람'].values())[0][0]//512,list(g['사람'].values())[0][2]//512)); G_=GA[PART*len(GA)//OF:(PART+1)*len(GA)//OF]
B=pathlib.Path(sys.argv[1]); W=pathlib.Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치')); SRC=pathlib.Path('../09-4b/srv').resolve(); D='dimensions/minecraft/overworld'
RG={((int(v[0])+a)>>9,(int(v[2])+b)>>9) for g in G_ for v in g['사람'].values() for a in(-90,0,90) for b in(-90,0,90)}
(B/'w').mkdir(parents=True); shutil.copy2(W/'level.dat',B/'w'); shutil.copytree(W/'data',B/'w/data',ignore=shutil.ignore_patterns('bt_place')); shutil.copytree(B.parent/'시험팩',B/'w/datapacks',ignore=shutil.ignore_patterns('bt_npc*')); shutil.copytree('팩/bt_npc',B/'w/datapacks/bt_npc')
for s in os.listdir(W/D):
    p=W/D/s
    if s in('region','entities','poi'): (B/'w'/D/s).mkdir(parents=True); [shutil.copy2(p/f'r.{a}.{b}.mca',B/'w'/D/s) for a,b in RG if (p/f'r.{a}.{b}.mca').exists()]
    elif p.is_dir(): shutil.copytree(p,B/'w'/D/s)
(B/'eula.txt').write_text('eula=true\n'); (B/'server.properties').write_text(f'level-name=w\nonline-mode=false\nserver-ip=127.0.0.1\nserver-port={25616+PART}\npause-when-empty-seconds=-1\nview-distance=5\nsimulation-distance=5\nspawn-protection=0\n')
(B/'일.txt').write_text('\n'.join('\t'.join(map(str,(g['번호'],k,*v[:3],int(bool(g.get('물음')))))) for g in G_ for k,v in g['사람'].items()),encoding='utf8')
J=glob.glob(os.path.expandvars(r'%LOCALAPPDATA%\Packages\Microsoft.4297127D64EC6_*\LocalCache\Local\runtime\java-runtime-epsilon\windows-x64\java-runtime-epsilon\bin\java.exe'))[0]; JT=os.path.expandvars(r'%TEMP%\claude\s\160715172789\scratchpad\jt'); t0=time.time()
p=subprocess.Popen([J,'-Xmx2G','--add-opens','java.base/java.lang=ALL-UNNAMED','-Dstdout.encoding=UTF-8','-Dfile.encoding=UTF-8','-cp',JT+';'+(SRC/'cp.txt').read_text().strip(),'말풍선시험','일.txt','결과.txt','--nogui'],cwd=B,stdin=subprocess.PIPE,stdout=open(B/'out.log','w',encoding='utf8'),stderr=subprocess.STDOUT)
try: p.wait(1500)
except subprocess.TimeoutExpired: p.kill()
log=(B/'out.log').read_text(encoding='utf8',errors='replace').splitlines(); err=[l[:260] for l in log if re.search('ERROR|Exception|Failed to load|Unknown|Incorrect',l)]
R=(B/'결과.txt').read_text(encoding='utf8').splitlines() if (B/'결과.txt').exists() else []; by=collections.defaultdict(list)
for l in R:
    q=l.split('\t'); (by[int(q[0])].append(q[2:]) if q[0].isdigit() else print(l[:900]))
N=lambda s:re.sub(r'[\s▼]','',s or ''); bad=[]; lines=0; deep=collections.Counter()
for g in G_:
    n=g['번호']; Q=by[n]; T=[N(q[1]) for q in Q if q[0]=='마디']; lines+=len(T); al='|'.join(T)
    if any(q[0]=='없음' for q in Q) or not Q: bad.append((n,'없음')); continue
    need=[t for b in g['말'] if not b['있음'] for _,t in b['줄']]+[t for _,a in g.get('물음',[]) for t in a]
    bad+=[(n,'안 나온 말',t) for t in need if N(t) not in T]; bad+=[(n,'모르는 말',t) for t in T if t and t not in {N(x) for b in g['말'] for _,x in b['줄']}|{N(x) for _,a in g.get('물음',[]) for x in a}]
    for q in Q:
        if q[0] in('가만히','다른 사람이 누름','누르고 있기','멀어짐'): deep[q[0],q[1]]+=1; q[1]=='true' or bad.append((n,q))
    w=sum(b['선물'][2] for b in g['말'] if b.get('선물')); got=[int(q[1]) for q in Q if q[0]=='받은 것']
    if got!=[w]: bad.append((n,'선물',got,w))
print('묶음',PART,'자리',len(G_),'본 마디',lines,'틀림',len(bad),bad[:25],dict(deep),'오류',len(err),err[:4],'초',round(time.time()-t0))
