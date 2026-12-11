# 아칼라 270° 쓰기(11:22)를 그 쓰기 백업으로 되돌림(사용자: 아칼라 180° 더 돌림 → 처음부터 90°로 다시 옮기기 위해). 지우지 않고 옮겨 둠.
import os, sys, json, shutil, subprocess, time
from pathlib import Path
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵'); WS = ROOT/'CLI작업장'
OW = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\dimensions\minecraft\overworld'))
BK = WS/'백업/16-0/16-0_섬과높이_아칼라_-3396_148_270_전'
if b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower(): sys.exit('게임이 켜져 있음')
LOCK = ROOT/'handoff/교신/세계잠금.md'; txt = LOCK.read_text(encoding='utf8')
line = f'| BearTycoon_W07_건축배치 | Max | {time.strftime("%m-%d %H:%M")} | 아칼라 270° 되돌리기 |\n'
LOCK.write_text(txt.rstrip('\n')+'\n'+line, encoding='utf8')
try:
    aside = WS/'백업/16-0/16-0_섬과높이_아칼라_270후_치움'; done = []
    for kind in ('region', 'entities'):
        (aside/kind).mkdir(parents=True, exist_ok=True)
        for f in sorted((BK/kind).glob('*.mca')):
            shutil.copy2(OW/kind/f.name, aside/kind/f.name)      # 지금(270° 뒤) 것도 남겨 둠
            shutil.copy2(f, OW/kind/f.name); done.append(f'{kind}/{f.name}')
    nf = OW/'entities/r.0.8.mca'                                   # 270° 쓰기가 새로 만든 파일 → 치워 둠
    if nf.exists(): shutil.move(str(nf), str(aside/'entities'/'r.0.8.mca')); done.append('entities/r.0.8.mca 치움')
    AF = WS/'QA/16-0/섬과높이_적용목록.json'; shutil.copy2(AF, aside/'적용목록_되돌리기전.json')
    L = json.loads(AF.read_text(encoding='utf8')); L = [e for e in L if e['섬'] != '아칼라']; AF.write_text(json.dumps(L, ensure_ascii=False, indent=1), encoding='utf8')
    for kind in ('region', 'entities'):
        for f in (BK/kind).glob('*.mca'): assert (OW/kind/f.name).read_bytes() == f.read_bytes(), f
    print(json.dumps(dict(되돌림=done, 적용목록=[e['섬'] for e in L], 치운곳=str(aside)), ensure_ascii=False))
finally:
    LOCK.write_text(LOCK.read_text(encoding='utf8').replace(line, ''), encoding='utf8')
