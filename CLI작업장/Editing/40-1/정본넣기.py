"""팩/bt_hide 를 정본 datapacks 에, 모형을 resources.zip 의 assets/bt_hide 에 넣음(블록 0). 직전 판은 준 새 폴더에. python 정본넣기.py <직전 판 둘 폴더>"""
import os,sys,shutil,pathlib,hashlib,subprocess,datetime,zipfile; os.chdir(os.path.dirname(os.path.abspath(__file__)))
if 'javaw.exe' in subprocess.run(['tasklist','/FI','IMAGENAME eq javaw.exe'],capture_output=True,text=True,errors='ignore').stdout: sys.exit('게임이 켜져 있음')
W=pathlib.Path(os.environ['APPDATA'])/'.minecraft/saves/BearTycoon_W07_건축배치'; D=W/'datapacks/bt_hide'; Z=W/'resourcepacks/resources.zip'; B=pathlib.Path(sys.argv[1]).resolve(); assert not B.exists() and D.parent.is_dir() and Z.is_file()
L=pathlib.Path('../../../handoff/교신/세계잠금.md'); raw=L.read_bytes(); assert raw.count(b'\n|')==2,'다른 잠금 있음'
def H(p): return {str(f.relative_to(p)):hashlib.sha1(f.read_bytes()).hexdigest() for f in sorted(p.rglob('*')) if f.is_file()}
st=lambda:{str(f.relative_to(W)):(f.stat().st_size,f.stat().st_mtime_ns) for f in W.rglob('*') if f.is_file() and D not in f.parents and f!=Z}
L.write_bytes(raw.rstrip()+f"\n| BearTycoon_W07_건축배치 | Max | {datetime.datetime.now():%m/%d %H:%M} | 40-1 숨은 곰돌이 데이터팩·모형 넣기(블록 0) |\n".encode())
try:
    a=st(); B.mkdir(parents=True); shutil.copy2(Z,B/'resources.zip'); D.exists() and shutil.copytree(D,B/'bt_hide')
    T=B/'새.zip'
    with zipfile.ZipFile(B/'resources.zip') as o,zipfile.ZipFile('팩/bt_hide_res.zip') as r,zipfile.ZipFile(T,'w',zipfile.ZIP_DEFLATED) as n:
        old={i.filename:o.read(i) for i in o.infolist() if not i.filename.startswith('assets/bt_hide/')}; new={i.filename:r.read(i) for i in r.infolist()}; [n.writestr(k,v) for k,v in {**old,**new}.items()]
    shutil.copy2(T,Z); T.unlink(); D.exists() and shutil.rmtree(D); shutil.copytree('팩/bt_hide',D); assert H(D)==H(pathlib.Path('팩/bt_hide'))
    with zipfile.ZipFile(Z) as z: assert z.testzip() is None and {k:z.read(k) for k in z.namelist()}=={**old,**new}
    b=st(); print('넣음: 데이터팩',len(H(D)),'파일, 리소스',len(old),'+',len(new),', 다른 파일 바뀜',sum(a.get(k)!=b.get(k) for k in a|b),'/',len(a))
finally: L.write_bytes(raw)
