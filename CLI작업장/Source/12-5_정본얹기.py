r"""12-5 정본에 바뀐 칸만 얹기(청크 단위).
python -I -X utf8 12-5_정본얹기.py <후 리전 폴더> <바뀐칸 npz 폴더> <백업 이름(백업\12-5\<이름>)> [--실행] [--빼기 x1,z1,x2,z2 ...]
방법: 바뀐칸_<리전>.npz 의 칸이 든 청크만 고른다. 그 청크가 정본과 기준 백업(output\월드정본\…_20261127_1429)에서
      **바이트까지 같을 때만**(정본이 백업 뒤로 안 바뀜) 후 리전의 청크로 통째 바꾼다. 다르면 그 청크는 건너뛰고 보고.
      얹은 뒤 정본을 다시 읽어 npz의 모든 칸이 '후' 블록인지 센다. 다른 청크는 레코드를 그대로 옮긴다.
--빼기: 이 상자(x1,z1,x2,z2)에 든 칸의 청크는 얹지 않는다(예: 게임 확인 대기 항목)."""
import os, sys, shutil, subprocess, glob
from pathlib import Path
import numpy as np
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵')
sys.path.insert(0, str(ROOT / 'CLI작업장' / 'Source'))
import b31_io as io
D = Path('dimensions/minecraft/overworld/region')
JB = Path(os.environ['APPDATA']) / '.minecraft/saves/BearTycoon_W07_건축배치' / D
BASE = ROOT / 'output/월드정본/BearTycoon_W07_건축배치_정본_20261127_1429' / D
if '--기준' in sys.argv:   # 반영 전 백업 폴더 이름(output/월드정본 아래)을 바꿔 줄 때
    BASE = ROOT / 'output/월드정본' / sys.argv[sys.argv.index('--기준') + 1] / D
AFTER, NPZ, BK = Path(sys.argv[1]), Path(sys.argv[2]), ROOT / 'CLI작업장/백업/12-5' / sys.argv[3]
RUN = '--실행' in sys.argv
EXC = []
if '--빼기' in sys.argv:
    for a in sys.argv[sys.argv.index('--빼기') + 1:]:
        if a.startswith('--'):
            break
        EXC.append(tuple(int(v) for v in a.split(',')))
if RUN and b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower():
    sys.exit('게임이 켜져 있습니다.')


def state_key(i):
    return io.REG.keys[i]


tot = dict(리전=0, 청크=0, 칸=0, 건너뜀청크=0, 뺀칸=0, 후일치=0, 후불일치=0)
for f in sorted(glob.glob(str(NPZ / '바뀐칸_r.*.npz'))):
    r = os.path.basename(f)[4:-4]
    d = np.load(f, allow_pickle=True)
    x, y, z, aft = d['x'].astype(int), d['y'].astype(int), d['z'].astype(int), d['후']
    keep = np.ones(len(x), bool)
    for (x1, z1, x2, z2) in EXC:
        keep &= ~((x >= x1) & (x <= x2) & (z >= z1) & (z <= z2))
    tot['뺀칸'] += int((~keep).sum())
    rx, rz = (int(v) for v in r.split('.')[1:])
    ci = ((x >> 4) & 31) + ((z >> 4) & 31) * 32
    exc_ch = set(ci[~keep].tolist())
    chunks = sorted(set(ci[keep].tolist()) - exc_ch)
    raw_j = (JB / f'{r}.mca').read_bytes(); raw_b = (BASE / f'{r}.mca').read_bytes(); raw_a = (AFTER / f'{r}.mca').read_bytes()
    if '--다른청크모두' in sys.argv:   # 바이옴만 바뀐 청크도 얹기: 후 리전이 기준과 다른 청크 전부
        extra = [i for i in range(1024) if i not in exc_ch and io.payload(raw_a, i) != io.payload(raw_b, i)]
        tot['바이옴만청크'] = tot.get('바이옴만청크', 0) + len(set(extra) - set(chunks))
        chunks = sorted(set(chunks) | set(extra))
    if not chunks:
        continue
    patches, skip = {}, []
    for i in chunks:
        pj, pb = io.payload(raw_j, i), io.payload(raw_b, i)
        if pj != pb:
            skip.append(i); continue
        patches[i] = io.payload(raw_a, i)
    tot['리전'] += 1; tot['청크'] += len(patches); tot['건너뜀청크'] += len(skip)
    sel = keep & np.isin(ci, list(patches))
    tot['칸'] += int(sel.sum())
    print(r, '청크', len(patches), '건너뜀', skip[:6], '칸', int(sel.sum()))
    if not RUN:
        continue
    BK.mkdir(parents=True, exist_ok=True)
    if not (BK / f'{r}.mca').exists():
        shutil.copy2(JB / f'{r}.mca', BK / f'{r}.mca')
    io.write_region(JB / f'{r}.mca', raw_j, patches)
    raw_n = (JB / f'{r}.mca').read_bytes()
    # 다시 읽어 확인
    for i in patches:
        n, root = io.parse(io.payload(raw_n, i))
        vol = io.chunk_volume(root)
        m = sel & (ci == i)
        ids = vol[y[m] + 64, z[m] & 15, x[m] & 15]
        got = np.array([state_key(int(k)) for k in ids])
        want = np.array([a if a.startswith('minecraft:') else 'minecraft:' + a for a in aft[m]])
        ok = (got == want)
        tot['후일치'] += int(ok.sum()); tot['후불일치'] += int((~ok).sum())
        if (~ok).any() and tot['후불일치'] < 12:
            j = np.nonzero(~ok)[0][0]
            print('  불일치 예', got[j], '≠', want[j])
    tot['후청크일치'] = tot.get('후청크일치', 0) + sum(1 for i in patches if io.payload(raw_n, i) == patches[i])
    # 얹지 않은 청크는 그대로인지
    same = sum(1 for i in range(1024) if i not in patches and io.payload(raw_n, i) == io.payload(raw_j, i))
    print('  그대로인 청크', same, '/', 1024 - len(patches))
print(tot, '실행' if RUN else '계획만')
