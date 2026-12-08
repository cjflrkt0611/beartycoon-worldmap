"""가운데 들 지형 2판을 쓰기 전 백업으로 되돌림. 2판 결과는 백업/15-2/가운데들지형_4판_후 에 따로 둔다(지우지 않음)."""
import sys, shutil, hashlib, subprocess, time
from pathlib import Path
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source'); import b94_lib as L
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵'); WS = ROOT/'CLI작업장'
if b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower(): sys.exit('게임이 켜져 있어 쓰지 않음')
bk = WS/'백업/15-2/가운데들지형_전/region'; keep = WS/'백업/15-2/가운데들지형_4판_후/region'; keep.mkdir(parents=True, exist_ok=True)
h = lambda p: hashlib.sha1(p.read_bytes()).hexdigest()
LOCK = ROOT/'handoff/교신/세계잠금.md'; tag = '가운데들지형_되돌림'
LOCK.write_text(LOCK.read_text(encoding='utf8').rstrip('\n')+f'\n| BearTycoon_W07_건축배치 | Max 15-2 | {time.strftime("%m-%d %H:%M")} | {tag} |\n', encoding='utf8')
try:
    for f in sorted(bk.glob('*.mca')):
        cur = L.AR/f.name
        if not (keep/f.name).exists(): shutil.copy2(cur, keep/f.name)
        assert h(keep/f.name) == h(cur)
        shutil.copy2(f, cur)
        print(f.name, '되돌림', h(cur) == h(f))
finally:
    LOCK.write_text('\n'.join(l for l in LOCK.read_text(encoding='utf8').splitlines() if f'| {tag} |' not in l)+'\n', encoding='utf8')
