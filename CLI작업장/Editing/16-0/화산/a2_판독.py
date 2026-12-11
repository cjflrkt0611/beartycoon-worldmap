# 화산 판독 상자 전체를 열마다 판독해 npz로 (읽기만)
# 결과: 판독.npz — HS(맨 위 아무 블록 y), HG(자연 지면 y), GB(지면 블록 번호), TOPB(맨 위 블록 번호),
#        WN/WTOP/WBOT(물·물기둥 칸 수·위·아래), WL(물에 잠긴 블록 수), WP(물 식물 수), LN/LTOP(용암), ARTN/ARTTOP(인공 블록), TREEN, BIO(지면 위 바이옴)
import sys, time, json, collections, subprocess
import numpy as np
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\화산')
import hc
from hc import io, CAT
if b'javaw.exe' in subprocess.run(['tasklist', '/FI', 'IMAGENAME eq javaw.exe', '/NH'], capture_output=True).stdout.lower():
    sys.exit('게임이 켜져 있어 읽지 않음')
X0, Z0, X1, Z1 = hc.BX0, hc.BZ0, hc.BX1, hc.BZ1
SX, SZ = X1-X0, Z1-Z0
A = {k: np.full((SZ, SX), -999, np.int16) for k in ('HS', 'HG', 'WTOP', 'WBOT', 'LTOP', 'ARTTOP')}
for k in ('GB', 'TOPB', 'BIO'): A[k] = np.full((SZ, SX), -1, np.int32)
for k in ('WN', 'WL', 'WP', 'LN', 'ARTN', 'TREEN', 'LILY'): A[k] = np.zeros((SZ, SX), np.int16)
names = collections.Counter(); wl_names = collections.Counter()
t0 = time.time(); nch = 0
for X, Z, vol, bio, root in hc.iter_chunks(X0, Z0, X1, Z1, biomes=True):
    CAT.refresh()
    sz = slice(Z-Z0, Z-Z0+16); sx = slice(X-X0, X-X0+16)
    nonair = ~CAT.air[vol]
    hs = hc.top_index(nonair)
    A['HS'][sz, sx] = np.where(hs >= 0, hs-64, -999)
    zz, xx = np.meshgrid(np.arange(16), np.arange(16), indexing='ij')
    A['TOPB'][sz, sx] = np.where(hs >= 0, vol[np.maximum(hs, 0), zz, xx], -1)
    g = CAT.ground[vol]
    hg = hc.top_index(g)
    A['HG'][sz, sx] = np.where(hg >= 0, hg-64, -999)
    A['GB'][sz, sx] = np.where(hg >= 0, vol[np.maximum(hg, 0), zz, xx], -1)
    w = CAT.water[vol]
    A['WN'][sz, sx] = w.sum(0)
    t = hc.top_index(w); b = hc.bottom_index(w)
    A['WTOP'][sz, sx] = np.where(t >= 0, t-64, -999); A['WBOT'][sz, sx] = np.where(b >= 0, b-64, -999)
    wl = CAT.wlog[vol]; A['WL'][sz, sx] = wl.sum(0)
    A['WP'][sz, sx] = CAT.wplant[vol].sum(0)
    A['LILY'][sz, sx] = CAT.lily[vol].sum(0)
    la = CAT.lava[vol]; A['LN'][sz, sx] = la.sum(0)
    t = hc.top_index(la); A['LTOP'][sz, sx] = np.where(t >= 0, t-64, -999)
    ar = CAT.art[vol]; A['ARTN'][sz, sx] = ar.sum(0)
    t = hc.top_index(ar); A['ARTTOP'][sz, sx] = np.where(t >= 0, t-64, -999)
    A['TREEN'][sz, sx] = CAT.tree[vol].sum(0)
    # 지면 바로 위 칸의 바이옴 (4×4×4)
    yy = np.clip(hg+1, 0, 383)
    sec = yy//16; cell = ((yy % 16)//4)*16+(zz//4)*4+(xx//4)
    A['BIO'][sz, sx] = bio[sec, cell]
    u, n = np.unique(vol, return_counts=True)
    for a_, c_ in zip(u, n): names[int(a_)] += int(c_)
    if wl.any():
        u, n = np.unique(vol[wl], return_counts=True)
        for a_, c_ in zip(u, n): wl_names[int(a_)] += int(c_)
    nch += 1
CAT.refresh()
keys = list(io.REG.keys); bnames = list(io.BIO.names)
np.savez_compressed(hc.HERE/'판독.npz', origin=np.array([X0, Z0]), **A)
nm_c = collections.Counter()
for i, c in names.items(): nm_c[io.REG.names[i]] += c
art_c = collections.Counter({io.REG.names[i]: c for i, c in names.items() if CAT.art[i]})
json.dump(dict(keys=keys, bio=bnames, 이름별=dict(nm_c.most_common()), 인공으로분류=dict(art_c.most_common()),
               잠긴블록={keys[i]: c for i, c in wl_names.most_common()}, 청크=nch, 초=round(time.time()-t0, 1)),
          open(hc.HERE/'판독_표.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
print('청크', nch, '초', round(time.time()-t0, 1))
