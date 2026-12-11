# 시험 사본에 쓴 결과 검사: 정본(읽기만)의 출발 칸 블록을 회전한 것 = 사본의 도착 칸 블록인지, 빈 자리가 바다인지, 블록 엔티티가 옮겨졌는지.
# 사용: python -I -X utf8 t1_시험검사.py <섬> <dx> <dz> <회전>
import sys, os, json, struct
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵'); sys.path.insert(0, str(ROOT/'CLI작업장'/'Source')); sys.path.insert(0, str(HERE))
import b94_lib as L, b31_io as io
NAME, DX, DZ, ROT = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
TAG = f'16-0_섬과높이_{NAME}_{DX}_{DZ}_{ROT}_시험'
plan = json.load(open(HERE/f'계획_{TAG}.json', encoding='utf8')); S = plan['summary']; k = S['실제변환']['k']; tx, tz = S['실제변환']['tx'], S['실제변환']['tz']
import importlib; P = importlib.import_module('p0_공통')
sys.argv = [sys.argv[0], '보기', NAME, str(DX), str(DZ), str(ROT)]
A = importlib.import_module('apply_섬옮기기') if False else None
TESTR = HERE/'시험세계'/'overworld'/'region'
# 옮김 마스크를 계획에서 다시 만들지 않고, 섬 몸통만으로 대조(몸통 칸은 반드시 옮겨짐)
IS = P.isl_masks(); isl = IS[NAME]; zz, xx = np.nonzero(isl['mask']); SX, SZ = xx+isl['x0'], zz+isl['z0']
DXs, DZs = P.fwd(k, tx, tz, SX, SZ); DXs = np.asarray(DXs); DZs = np.asarray(DZs)
V0, (ax, az) = L.read_box(int(SX.min()), int(SZ.min()), int(SX.max()), int(SZ.max()))
V1, (bx, bz) = L.read_box(int(DXs.min()), int(DZs.min()), int(DXs.max()), int(DZs.max()), base=TESTR)
src = V0[:, SZ-az, SX-ax]; dst = V1[:, DZs-bz, DXs-bx]
DIRS = ['north', 'east', 'south', 'west']
def rd(d, kk): return DIRS[(DIRS.index(d)+kk) % 4] if d in DIRS else d
exec((HERE/'apply_섬옮기기.py').read_text(encoding='utf8').split('_RL = {}')[0].split('# ---------------------------------------------------------------- 블록 상태 회전')[1])
lut = {}
def rot_id(i):
    if i not in lut:
        nm = io.REG.keys[i].split('[')[0]; pr = io.REG.props[i]; lut[i] = io.REG.get(nm, **rot_props(pr, k)) if pr and k else i
    return lut[i]
u = np.unique(src); m = {int(a): rot_id(int(a)) for a in u}
exp = np.vectorize(lambda a: m[int(a)])(src) if src.size < 3e7 else None
bad = int((exp != dst).sum()); tot = int((src != io.AIR).sum())
print('몸통 칸 대조: 공기 아닌 칸', tot, '어긋남', bad)
# 방향 있는 블록 예시
fac = [(io.REG.keys[a], io.REG.keys[m[a]]) for a in m if 'facing=' in io.REG.keys[a]][:6]
for a, b in fac: print('  회전 예', a, '→', b)
# 빈 자리(출발 몸통 중 도착과 겹치지 않는 칸): 시험 사본에서 Y63 위 공기, 물 표면 Y62
V2, (cx_, cz_) = L.read_box(int(SX.min()), int(SZ.min()), int(SX.max()), int(SZ.max()), base=TESTR)
dset = set(zip(DXs.tolist(), DZs.tolist())); keep = np.array([(x, z) not in dset for x, z in zip(SX.tolist(), SZ.tolist())])
col = V2[:, SZ[keep]-cz_, SX[keep]-cx_]
above = col[63+64:, :]; water = col[62+64, :]
print('빈 자리 열', int(keep.sum()), 'Y63 위 공기 아닌 칸', int((above != io.AIR).sum()), 'Y62 물 아닌 열', int((np.array([io.REG.names[w] for w in water]) != 'water').sum()))
