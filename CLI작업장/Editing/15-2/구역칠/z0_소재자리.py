"""설치 기록(읽기만)에서 가운데 들 범위 안 건물 상자 목록 → 소재자리.json"""
import sys, gzip, json, os
from pathlib import Path
SRC = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source'); sys.path.insert(0, str(SRC))
import b31_io as io
W = Path(os.environ['APPDATA']) / '.minecraft/saves/BearTycoon_W07_건축배치'
b = gzip.decompress((W / 'data/bt_place/command_storage.dat').read_bytes())
_, root = io.parse(b)
log = root['data'][1]['contents'][1]['s'][1]['log'][1][1]
out = []
for e in log:
    bx = e['box'][1]; x1, z1, x2, z2 = (io.gint(bx, k) for k in ('x1', 'z1', 'x2', 'z2'))
    lab = e['label'][1]
    if max(x1, x2) >= 1250 and min(x1, x2) <= 4000 and max(z1, z2) >= 1500 and min(z1, z2) <= 3000:
        out.append(dict(이름=str(lab), x1=min(x1, x2), z1=min(z1, z2), x2=max(x1, x2), z2=max(z1, z2)))
json.dump(out, open(Path(__file__).parent / '소재자리.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
for o in out: print(o)
print(len(out))
