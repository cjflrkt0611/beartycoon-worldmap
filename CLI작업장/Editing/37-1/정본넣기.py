"""팩/ 을 정본 세계의 datapacks/bt_npc 와 resourcepacks/resources.zip 에 넣음. 직전 판은 인자로 준 새 폴더에 남김. python 정본넣기.py <직전 판 둘 폴더>"""
import os,sys,shutil,pathlib,hashlib,subprocess,datetime
if 'javaw.exe' in subprocess.run(['tasklist','/FI','IMAGENAME eq javaw.exe'],capture_output=True,text=True,errors='ignore').stdout: sys.exit('게임이 켜져 있음')
W=pathlib.Path(os.environ['APPDATA'])/'.minecraft/saves/BearTycoon_W07_건축배치'; D=W/'datapacks/bt_npc'; Z=W/'resourcepacks/resources.zip'; B=pathlib.Path(sys.argv[1]); assert not B.exists() and D.is_dir() and Z.is_file()
L=pathlib.Path('../../../handoff/교신/세계잠금.md'); raw=L.read_bytes(); assert raw.count(b'\n|')==2,'다른 잠금 있음'
def H(p): return {str(f.relative_to(p)):hashlib.sha1(f.read_bytes()).hexdigest() for f in sorted(p.rglob('*')) if f.is_file()}
st=lambda:{str(f.relative_to(W)):(f.stat().st_size,f.stat().st_mtime_ns) for f in W.rglob('*') if f.is_file() and D not in f.parents and f!=Z}
L.write_bytes(raw.rstrip()+f"\n| BearTycoon_W07_건축배치 | Max | {datetime.datetime.now():%m/%d %H:%M} | 39-0 NPC 데이터팩·리소스팩 교체(블록 0) |\n".encode())
try:
    a=st(); B.mkdir(parents=True); shutil.copytree(D,B/'bt_npc'); shutil.copy2(Z,B/'resources.zip'); assert H(D)==H(B/'bt_npc')
    shutil.rmtree(D); shutil.copytree('팩/bt_npc',D); shutil.copy2('팩/resources.zip',Z)
    import zipfile   # 숨은 곰돌이(40-1)가 같은 zip에 넣어 둔 assets/bt_hide 를 새 zip에도 옮겨 담음
    with zipfile.ZipFile(B/'resources.zip') as o,zipfile.ZipFile(Z,'a',zipfile.ZIP_DEFLATED) as n: [n.writestr(i,o.read(i)) for i in o.infolist() if i.filename.startswith('assets/bt_hide/') and i.filename not in n.namelist()]
    assert H(D)==H(pathlib.Path('팩/bt_npc')) and all(zipfile.ZipFile(Z).read(i)==zipfile.ZipFile('팩/resources.zip').read(i) for i in zipfile.ZipFile('팩/resources.zip').namelist())
    b=st(); print('넣음',len(H(D)),'파일, 리소스팩',Z.stat().st_size,'바이트, 다른 파일 바뀜',sum(a.get(k)!=b.get(k) for k in a|b),'/',len(a))
finally: L.write_bytes(raw)
