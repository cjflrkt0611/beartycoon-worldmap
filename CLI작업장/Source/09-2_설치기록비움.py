"""09-2: 건축배치 세계 bt_place 설치 기록(log)을 비우고, 되돌리기 정보(ucur)를 지운다. 되돌리기 보관 차원 undo0–4의 region·entities·poi 파일은 지운다.
(지운 파일은 백업/09-2/건축배치_정리전/dimensions/bt_place 에 있음)
실행: python -I Source/09-2_설치기록비움.py [write]"""
import sys, os, gzip, shutil
from pathlib import Path
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io
AW = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치'))
W = 'write' in sys.argv
f = AW/'data/bt_place/command_storage.dat'
name, root = io.parse(gzip.decompress(f.read_bytes()))
s = root['data'][1]['contents'][1]['s'][1]
et, arr = s['log'][1]
print('설치 기록', len(arr), '건 → 0')
s['log'] = (9, (et, []))
s.pop('ucur', None)
files = [p for k in range(5) for sub in ('region', 'entities', 'poi') for p in (AW/f'dimensions/bt_place/undo{k}'/sub).glob('*.mca')]
print('되돌리기 보관 파일', len(files), sum(p.stat().st_size for p in files)//1024, 'KB')
if W:
    assert (WS/'백업/09-2/건축배치_정리전/data/bt_place/command_storage.dat').exists()
    f.write_bytes(gzip.compress(io.serialize(name, root)))
    for p in files: p.unlink()
    name2, r2 = io.parse(gzip.decompress(f.read_bytes()))
    print('다시 읽음: log', len(r2['data'][1]['contents'][1]['s'][1]['log'][1][1]))
