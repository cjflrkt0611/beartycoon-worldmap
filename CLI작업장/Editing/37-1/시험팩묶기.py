"""서버39.py가 나눠 쓸 데이터팩 묶음(플레이어 → 표식)을 한 번만 만듦. python 시험팩묶기.py <서버 폴더들의 윗폴더>"""
import os,pathlib,re,sys,zipfile
O=pathlib.Path(sys.argv[1])/'시험팩'; O.mkdir(parents=True); W=pathlib.Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치'))/'datapacks'
def fix(t):
    if '@a' not in t and '@p' not in t: return t
    t='\n'.join('say 선물' if l.startswith('give ') else l for l in t.split('\n') if 'playsound' not in l and 'run particle' not in l and not l.startswith('advancement')); t=re.sub(r'@a\[','@e[tag=P,',t); t=re.sub(r'@a\b','@e[tag=P]',t); return t.replace('@p[','@e[tag=P,sort=nearest,limit=1,').replace(',gamemode=!spectator','')
for d in [pathlib.Path('팩/bt_npc'),*[q for q in W.iterdir() if q.name!='bt_npc']]:
    if d.is_file(): (O/d.name).write_bytes(d.read_bytes()); continue
    with zipfile.ZipFile(O/d.name if d.name.endswith('.zip') else O/(d.name+'.zip'),'w',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
        for f in d.rglob('*'):
            if f.is_file(): z.writestr(str(f.relative_to(d)).replace('\\','/'),fix(f.read_text(encoding='utf8')) if d.name=='bt_npc' and f.suffix=='.mcfunction' else f.read_bytes())
print(*[(q.name,q.stat().st_size) for q in O.iterdir()])
