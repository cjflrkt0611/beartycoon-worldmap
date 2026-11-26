"""합친 리전(M) 다시 읽어 대조: M≠정본 칸이 모두 '후≠전' 칸 안인지, 그 칸에서 M=후(고친 것 빼고), 뜬 덮개, 남은 흙길·풀."""
import sys, os, collections
from pathlib import Path
import numpy as np
ROOT = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장')
sys.path.insert(0, str(ROOT / 'Source'))
import b31_io as io
M_DIR = Path(sys.argv[1])
D = 'dimensions/minecraft/overworld/region'
P_DIR = Path(os.environ['APPDATA']) / '.minecraft/saves/BearTycoon_W07_건축배치' / D
B_DIR = ROOT / '백업/11-5'; N_DIR = ROOT / '월드/BearTycoon_W07_6000' / D
st = collections.Counter()
def nm(v): return np.array([io.REG.keys[k].split('[')[0][10:] for k in range(len(io.REG.keys))])[v]
for r in ['r.9.2', 'r.9.3', 'r.9.4', 'r.10.2', 'r.10.3']:
    rm, rp, rb, rn = [(x / f'{r}.mca').read_bytes() for x in (M_DIR, P_DIR, B_DIR, N_DIR)]
    for i in range(1024):
        pm, pp = io.payload(rm, i), io.payload(rp, i)
        if pm is None: continue
        if pm == pp: continue
        st['다른 청크'] += 1
        M = io.chunk_volume(io.parse(pm)[1]); P = io.chunk_volume(io.parse(pp)[1])
        B = io.chunk_volume(io.parse(io.payload(rb, i))[1]); N = io.chunk_volume(io.parse(io.payload(rn, i))[1])
        d = N != B; ch = M != P
        st['바뀐 칸'] += int(ch.sum()); st['후≠전 밖에서 바뀐 칸'] += int((ch & ~d).sum())
        mm = nm(M)
        st['d 칸 중 후와 다른 칸'] += int((d & (M != N)).sum())
        st['남은 흙길(청크 전체)'] += int((mm == 'dirt_path').sum())
        st['남은 짧은/큰 풀(청크 전체)'] += int(np.isin(mm, ['short_grass', 'tall_grass']).sum())
        below = np.zeros(M.shape, bool); below[1:] = np.isin(mm[:-1], ['air', 'water'])
        st['뜬 덮개(눈층·풀·작물)'] += int((np.isin(mm, ['snow', 'short_grass', 'wheat', 'potatoes', 'carrots', 'beetroots', 'moss_carpet']) & below).sum())
        st['물 칸'] += int((mm == 'water').sum())
        st['최고 높이(바뀐 칸)'] = max(st['최고 높이(바뀐 칸)'], int(np.nonzero(ch)[0].max()) - 64 if ch.any() else -999)
print(dict(st))
