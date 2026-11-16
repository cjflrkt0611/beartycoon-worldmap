"""07-0B 바람 옮길 칸(읽기만): 세이브 복사본 → 맵 좌표 칸 목록 + 블록 엔티티.
본체(lab==1: 본섬+구름다리+정자 섬) 중 본섬 바위 열(labr 최대 섬)은 바위 윗면-3 아래를 버린다(고원이 받침). 정자 섬·구름다리·작은 뜬 섬(lab>1)은 통째로(띄움).
변환: 회전 없음, 맵X = 세이브X+5041, 맵Z = 세이브Z+1750, 맵Y = 세이브Y+114.
출력: Editing/07-0B_칸_바람.npz, Editing/07-0B_블록엔티티_바람.pkl, QA/07-0B_세이브칸_바람.json
실행: python -I Source/07-0B_세이브칸_바람.py"""
import sys, json, pickle
from pathlib import Path
from collections import Counter
import numpy as np
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
from b7b import *
from b70_place import load_vol
DX, DZ, DY = 5041, 1750, 114
vol, keys, X0, Y0, Z0 = load_vol('바람', '전체')
lab = np.load(WS/'Editing/07-0A_바람_lab.npz')['lab']
P = np.load(WS/'Editing/07-0A_바람_부분.npz'); rtop = P['rtop']; labr = P['labr']
assert int(P['X0']) == X0 and int(P['Z0']) == Z0
kc = np.array([cat(k) for k in keys], np.int8)
s = np.bincount(labr.ravel()); s[0] = 0; isl = labr == np.argmax(s)
ys = np.arange(vol.shape[0])[:, None, None]+Y0
nonair = kc[vol] != 0
main = nonair & (lab == 1)
cut = isl & (rtop > -999)
keepm = main & ~(cut[None] & (ys < (rtop-3)[None]))
flo = nonair & (lab > 1)
part = np.zeros(vol.shape, np.uint8); part[keepm] = 1; part[flo] = 2
# 본섬 열 안 정자(본섬 아닌 섬) 구분: part 1 중 isl 열 = 본섬(3)
part[(part == 1) & isl[None]] = 3
yy, zz, xx = np.nonzero(part)
st = vol[yy, zz, xx].astype(np.int32)
mx, my, mz = xx+X0+DX, yy+Y0+DY, zz+Z0+DZ
grp = lab[yy, zz, xx].astype(np.int32)
BE = []
for cx, cz, root in save_chunks('바람', X0, X0+vol.shape[2]-1, Z0, Z0+vol.shape[1]-1):
    if 'block_entities' not in root: continue
    for e in root['block_entities'][1][1]:
        x, y, z = be_pos(e)
        if not (X0 <= x < X0+vol.shape[2] and Z0 <= z < Z0+vol.shape[1] and Y0 <= y < Y0+vol.shape[0]): continue
        if not part[y-Y0, z-Z0, x-X0]: continue
        set_int(e, 'x', x+DX); set_int(e, 'y', y+DY); set_int(e, 'z', z+DZ); BE.append(e)
seen = Counter()
for cx, cz, root in save_chunks('바람', X0, X0+vol.shape[2]-1, Z0, Z0+vol.shape[1]-1, kind='entities'):
    for e in root.get('Entities', (9, (0, [])))[1][1]: seen[sval(e, 'id')] += 1
# 본섬 열 정보(맵): 바위 윗면
iz, ix = np.nonzero(cut)
np.savez_compressed(WS/'Editing/07-0B_칸_바람.npz', mx=mx.astype(np.int32), my=my.astype(np.int32), mz=mz.astype(np.int32), st=st, keys=np.array(keys, dtype=object),
                    part=part[yy, zz, xx], grp=grp, isl_mx=(ix+X0+DX).astype(np.int32), isl_mz=(iz+Z0+DZ).astype(np.int32), isl_rtop=(rtop[iz, ix]+DY).astype(np.int32))
pickle.dump(BE, open(WS/'Editing/07-0B_블록엔티티_바람.pkl', 'wb'))
info = dict(칸=int(len(mx)), 본섬칸=int((part == 3).sum()), 본체다른칸=int((part == 1).sum()), 뜬섬칸=int((part == 2).sum()), 뜬섬수=int(len(np.unique(lab[flo]))),
            버린본섬바위=int((main & ~keepm).sum()), 블록엔티티=len(BE), 블록엔티티종류=dict(Counter(sval(e, 'id') for e in BE)), 엔티티_범위안=dict(seen),
            맵상자=dict(X=[int(mx.min()), int(mx.max())], Y=[int(my.min()), int(my.max())], Z=[int(mz.min()), int(mz.max())]),
            명령블록=int(sum('command_block' in keys[i] for i in st)), 물=int(sum(keys[i].split('[')[0].endswith('water') for i in st)))
(WS/'QA/07-0B_세이브칸_바람.json').write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding='utf8')
print(info)
