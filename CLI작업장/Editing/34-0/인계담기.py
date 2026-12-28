"""인계본 다시 담기: 저장소의 최신 파일 복사 → 비밀값 검사 → MANIFEST.json → (zip 인자면) 압축
python -X utf8 인계담기.py [스냅숏 폴더 이름] [zip]"""
import sys,re,json,shutil,hashlib,zipfile,pathlib,datetime
R=pathlib.Path(__file__).resolve().parents[3]; N='인계_Claude_월드맵_20261229_v1'; D=R/'handoff'/N; a=sys.argv[1:]
S='CLI작업장/Editing/34-0/'
add=[S+f for f in('공전.py','안쪽.py','별채다듬.py','둘레언덕2.py','별채마감.py','마감눈.py','다리밑.py','미확인재기.py','엔티티보기.py','자리다시.py','별채마감2.py','북둑턱.py','분수고침.py','마을뜬것.py','마지막손질.py','다리밑2.py','우물확인.py','우물이력.py','분수비교.py','_잠금.npz','합_별채고침.npz','합_다리밑흙.npz','합_학원바위.npz','합_고침학원.npz')]+[S+f for f in('합_별채고침2.npz','합_북둑턱.npz','합_다리밑흙2.npz','합_다리밑흙3.npz','합_분수.npz','합_노점틈.npz','합_우물지붕.npz')]
for p in [q for q in (D/'src').rglob('*') if q.is_file() and q.name!='README.md']: shutil.copy2(R/p.relative_to(D/'src'),p)
for f in add: (D/'src'/f).parent.mkdir(parents=True,exist_ok=True); shutil.copy2(R/f,D/'src'/f)
for f in('docs/QUALITY_BAR.md','docs/LESSONS.md','review/claude/32-0_일곱가지.md','review/claude/33-0_열한가지.md','review/claude/34-0_학원받침_다리_옛진입로.md','review/claude/34-0_별채_검토.md','review/claude/24-1_사당_푸는법.md'): shutil.copy2(R/f,D/'참고'/pathlib.Path(f).name)
g=D/'그림'; g.mkdir(exist_ok=True)
for f in('보고_별채언덕_전후.png','보고_북쪽둑_전후.png','보고_분수_전후.png'): shutil.copy2(R/'CLI작업장/Preview/34-0'/f,g/f)
if a and a[0]!='-':
    t=(D/'START_HERE.md').read_text('utf8').replace('@스냅숏@',a[0]); (D/'START_HERE.md').write_text(t,'utf8',newline='\n')
bad=re.compile(r'gh[pousr]_[A-Za-z0-9]{20,}|github_pat_|sk-[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16}|-----BEGIN|[A-Za-z0-9._%+-]+@(?!users\.noreply)[A-Za-z0-9-]+\.(?:com|net|kr|org)|(?i:password|passwd|rcon\.password)\s*[=:]\s*\S+'); n=0; hit=[]
for p in D.rglob('*'):
    if p.is_file() and p.suffix in('.md','.py','.sh','.json','.txt'):
        n+=1; hit+=[(p.relative_to(D).as_posix(),m.group()[:60]) for m in bad.finditer(p.read_text('utf8','ignore'))]
print('글 파일',n,'비밀값 의심',hit); print('빈 자리표시',[p.name for p in D.rglob('*.md') if '@스냅숏@' in p.read_text('utf8')])
fs=[p for p in sorted(D.rglob('*')) if p.is_file() and p.name!='MANIFEST.json' and '__pycache__' not in p.parts]
m={'이름':N,'버전':1,'만든 날':datetime.date.today().isoformat(),'받는 쪽':'이전 대화를 모르는 AI','파일 수':len(fs),'파일':[{'path':p.relative_to(D).as_posix(),'size':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in fs]}
(D/'MANIFEST.json').write_text(json.dumps(m,ensure_ascii=False,indent=1),'utf8',newline='\n'); print('파일',len(fs),round(sum(p.stat().st_size for p in fs)/2**20,2),'MB')
if 'zip' in a:
    z=R/'handoff'/(N+'.zip'); assert not z.exists() and not hit
    with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED) as Z: [Z.write(p,N+'/'+p.relative_to(D).as_posix()) for p in fs+[D/'MANIFEST.json']]
    print(z,round(z.stat().st_size/2**20,2),'MB')
