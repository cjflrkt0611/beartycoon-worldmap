"""37-13 빈 서버에 가짜 사람(가짜사람.java)을 넣고 NPC를 실제로 눌러 대화창을 끝까지 따라감. python 대화시험.py <새 폴더> <묶음> <모두> [번호…]  (시험팩은 옆 폴더 시험팩, bt_npc는 고치지 않은 원래 팩)"""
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
(B/'일.txt').write_text('\n'.join('\t'.join(map(str,(g['번호'],k,*v[:3]))) for g in G_ for k,v in g['사람'].items()),encoding='utf8')
J=glob.glob(os.path.expandvars(r'%LOCALAPPDATA%\Packages\Microsoft.4297127D64EC6_*\LocalCache\Local\runtime\java-runtime-epsilon\windows-x64\java-runtime-epsilon\bin\java.exe'))[0]; JT=os.path.expandvars(r'%TEMP%\claude\s\160715172789\scratchpad\jt'); t0=time.time()
p=subprocess.Popen([J,'-Xmx2G','--add-opens','java.base/java.lang=ALL-UNNAMED','-Dstdout.encoding=UTF-8','-Dfile.encoding=UTF-8','-cp',JT+';'+(SRC/'cp.txt').read_text().strip(),'가짜사람','일.txt','결과.txt','--nogui'],cwd=B,stdin=subprocess.PIPE,stdout=open(B/'out.log','w',encoding='utf8'),stderr=subprocess.STDOUT)
try: p.wait(1500)
except subprocess.TimeoutExpired: p.kill()
log=(B/'out.log').read_text(encoding='utf8',errors='replace').splitlines(); err=[l[:260] for l in log if re.search('ERROR|Exception|Failed to load|Unknown|Incorrect',l)]
R=(B/'결과.txt').read_text(encoding='utf8').splitlines() if (B/'결과.txt').exists() else []; by=collections.defaultdict(list)
for l in R:
    q=l.split('\t'); (by[int(q[0])].append(q[2:]) if q[0].isdigit() else print(l[:900]))
N=lambda s:re.sub(r'[\s/]','',s); bad=[]; pages=0
for g in G_:
    n=g['번호']; Q=by[n]; (k,)=g['사람']; T=[N(x) for q in Q for x in q[1:] if len(x)>25]; pages+=sum(q[1].startswith(('뜬 수','쪽')) for q in Q if len(q)>1); al=''.join(T)
    for b in g['말']:
        if b['있음'] and not any(''.join(N(t) for _,t in b['줄'])[:12] in t for t in T): continue   # 조건이 안 맞아 못 본 대사
        for _,t in b['줄']:
            if N(t) not in al: bad.append((n,'대사 안 보임',b['때'],t))
    for _,a in g.get('물음',[]):
        for t in a: N(t) in al or bad.append((n,'답 안 보임',t))
    for q in Q:
        if q[0]=='없음' or any('안 뜸' in x or '안 뜸' in x for x in q): bad.append((n,q))
        if len(q)>1 and q[1].startswith('뜬 수') and q[1]!='뜬 수 1': bad.append((n,'여러 번 뜸',q[1]))
        if len(q)>1 and q[1].startswith('닫기') and '닫힘' not in q[1]: bad.append((n,q))
        if q[0].startswith('가만히') and q[1]!='0': bad.append((n,q))
        if q[0].startswith(('멀리서','연 채')) and q[1] not in('null','닫힘'): bad.append((n,q))
        if q[0].startswith('번호 모두') and q[1]!='0': bad.append((n,q))
        if len(q)>2 and q[1].startswith('닫기'):
            w=sum(b['선물'][2] for b in g['말'] if b.get('선물') and ('다' if b['때']!='처음' else '처')==('처' if q[0]=='0' else '다')); 
            if int(q[2].split()[-1])!=(w if q[0] in('0','1') else 0): bad.append((n,'선물 수',q,w))
    if M[k]['이름'].replace(' ','') not in al: bad.append((n,'이름 없음'))
print('묶음',PART,'자리',len(G_),'읽은 쪽',pages,'틀림',len(bad),bad[:25],'오류',len(err),err[:4],'초',round(time.time()-t0))
