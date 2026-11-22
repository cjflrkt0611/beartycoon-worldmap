"""09-2 검수(읽기만): 저장한 건축배치 세계를 정리 전 백업·작업장 세계와 비교한다.
 - 남은 dirt_path·short_grass·tall_grass 수
 - 엘프 고목 원목 변경 수, 고목 둘레 잎 변화
 - 물·용암 칸 변경(건물 상자 밖), 지면 높이(맨 위 땅 블록) 변경 열(건물 상자 밖)
 - 건물 상자 안 작업장과 다른 칸 = 작업장의 나무·잔디·흙길 자리뿐인지
(남은 나무·떠 있는 잎은 09-2_건축배치정리.py plan 재실행으로 센다)
실행: python -I Source/09-2_검수.py → QA/09-2/검수.json"""
import sys, os, json, collections
from pathlib import Path
import numpy as np
from multiprocessing import Pool
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io
AR = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\dimensions\minecraft\overworld\region'))
BR = WS/'백업/09-2/건축배치_정리전/overworld/region'
WR = WS/'월드/BearTycoon_W07_6000/dimensions/minecraft/overworld/region'
QA = WS/'QA/09-2'
BOX = json.load(open(QA/'건물상자.json', encoding='utf8'))
EL = np.load(WS/'Editing/09-2/elder_wood.npy').astype(np.int32)
def work(f):
    rx, rz = map(int, f.split('.')[1:3]); st = collections.Counter()
    ra, rb = (AR/f).read_bytes(), (BR/f).read_bytes()
    rw = (WR/f).read_bytes() if (WR/f).exists() else None
    N = io.REG.names
    for i in range(1024):
        pa, pb = io.payload(ra, i), io.payload(rb, i)
        if pa is None: continue
        va = io.chunk_volume(io.parse(pa)[1]); vb = io.chunk_volume(io.parse(pb)[1])
        N = io.REG.names; P = io.REG.props
        lut = lambda c: np.array([c(j, n) for j, n in enumerate(N)], bool)
        path, sg, tg = lut(lambda j, n: n == 'dirt_path'), lut(lambda j, n: n == 'short_grass'), lut(lambda j, n: n == 'tall_grass')
        st['남은_dirt_path'] += int(path[va].sum()); st['남은_short_grass'] += int(sg[va].sum()); st['남은_tall_grass'] += int(tg[va].sum())
        cz, cx = divmod(i, 32); X, Z = rx*512+cx*16, rz*512+cz*16
        # 상자 마스크
        bm = np.zeros((384, 16, 16), bool)
        for b in BOX:
            x0, y0, z0, x1, y1, z1 = b['boxm']
            if x1 < X or x0 > X+15 or z1 < Z or z0 > Z+15: continue
            bm[max(y0, -64)+64:min(y1, 319)+65, max(z0, Z)-Z:min(z1, Z+15)-Z+1, max(x0, X)-X:min(x1, X+15)-X+1] = True
        fl = lut(lambda j, n: n in ('water', 'lava') or P[j].get('waterlogged') == 'true')
        lava = lut(lambda j, n: n == 'lava')
        st['물용암_바뀐칸(상자밖)'] += int(((fl[va] != fl[vb]) & ~bm).sum())
        st['물이된칸(상자밖)'] += int((fl[va] & ~fl[vb] & ~bm).sum()); st['물이빠진칸(상자밖)'] += int((~fl[va] & fl[vb] & ~bm).sum())
        st['용암_바뀐칸(상자밖)'] += int(((lava[va] != lava[vb]) & ~bm).sum())
        OPENX = {'air', 'cave_air', 'void_air', 'water', 'lava', 'snow', 'short_grass', 'tall_grass', 'fern', 'large_fern', 'bush', 'firefly_bush', 'leaf_litter', 'vine', 'moss_carpet', 'sweet_berry_bush', 'dead_bush', 'short_dry_grass', 'tall_dry_grass', 'sugar_cane', 'glow_lichen', 'cocoa', 'bee_nest', 'mangrove_roots'}
        gr = lut(lambda j, n: not (n in OPENX or n.endswith('_leaves') or n.endswith('_log') or n.endswith('_wood') or n.endswith('_carpet') or n.endswith('_mushroom') or n.endswith('tulip') or n in ('dandelion', 'poppy', 'allium', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'lily_of_the_valley', 'blue_orchid', 'wildflowers', 'pink_petals', 'sunflower', 'lilac', 'rose_bush', 'peony')))
        def top(v):
            g = gr[v]; t = 383-np.argmax(g[::-1], 0); t[~g.any(0)] = -1; return t
        ta, tb = top(va), top(vb); colbox = bm.any(0)
        dcol = (ta != tb) & ~colbox
        st['지면높이_바뀐열(상자밖)'] += int(dcol.sum())
        if dcol.any(): st['지면높이_바뀐열_예'] = st.get('지면높이_바뀐열_예', 0) or 0
        # 상자 안: 작업장과 다른 칸이 작업장의 나무·잔디·흙길 자리인지
        if bm.any() and rw is not None:
            pw = io.payload(rw, i)
            if pw is not None:
                vw = io.chunk_volume(io.parse(pw)[1]); N = io.REG.names; P = io.REG.props
                same = lambda a, b: N[a] == N[b] and all(P[a][q] == P[b][q] for q in P[a].keys() & P[b].keys())
                d = (va != vw) & bm
                if d.any():
                    ys, zs, xs = np.nonzero(d)
                    for a, w in zip(va[ys, zs, xs].tolist(), vw[ys, zs, xs].tolist()):
                        if same(a, w): continue
                        nw = N[w]
                        ok = nw.endswith('_leaves') or nw.endswith('_log') or nw.endswith('_wood') or nw in ('short_grass', 'tall_grass', 'dirt_path', 'vine', 'cocoa', 'bee_nest', 'snow', 'dirt', 'rooted_dirt', 'grass_block', 'mangrove_roots')
                        st['상자안_작업장과다름_나무잔디흙길자리' if ok else '상자안_작업장과다름_그밖'] += 1
                        if not ok: st[f'그밖:{nw}>{N[a]}'] += 1
    # 엘프 고목 원목
    m = (EL[:, 0] // 512 == rx) & (EL[:, 2] // 512 == rz)
    if m.any():
        E = EL[m]
        for i in np.unique((E[:, 2] % 512 // 16)*32 + E[:, 0] % 512 // 16):
            k = ((E[:, 2] % 512 // 16)*32 + E[:, 0] % 512 // 16) == i; e = E[k]
            va = io.chunk_volume(io.parse(io.payload(ra, int(i)))[1]); vb = io.chunk_volume(io.parse(io.payload(rb, int(i)))[1])
            st['고목_원목칸'] += len(e); st['고목_원목_바뀐칸'] += int((va[e[:, 1]+64, e[:, 2] % 16, e[:, 0] % 16] != vb[e[:, 1]+64, e[:, 2] % 16, e[:, 0] % 16]).sum())
    return f, dict(st)
if __name__ == '__main__':
    fs = sorted(p.name for p in AR.glob('r.*.mca'))
    tot = collections.Counter(); per = {}
    with Pool(6) as p:
        for f, st in p.imap_unordered(work, fs):
            tot.update(st); per[f] = {k: v for k, v in st.items() if v and not k.startswith('그밖:') or k.startswith('그밖:')}
    json.dump(dict(합계=dict(tot), 리전=per), open(QA/'검수.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    print({k: v for k, v in tot.most_common()})
