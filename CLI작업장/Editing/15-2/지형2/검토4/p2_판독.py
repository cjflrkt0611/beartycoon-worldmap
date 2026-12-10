"""검토4 p2: 빈1·빈2 상자(+32) 전/후를 128칸 타일(+여유 24)로 읽어 2D 지도와 3D 검사(뜬 땅·원목 없는 잎·묻힌 줄기·반쪽 식물·땅 밑 새 빈칸·물 샘)를 잰다. 읽기만.
python -I -X utf8 p2_판독.py 빈1|빈2"""
import os, sys, json, collections, time
import numpy as np
from scipy import ndimage as nd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rd
io = rd.io
R = sys.argv[1]
bx0, bz0, bx1, bz1 = rd.BOX1 if R == '빈1' else rd.BOX2
M = 32; X0, Z0, X1, Z1 = bx0-M, bz0-M, bx1+M, bz1+M
SX, SZ = X1-X0, Z1-Z0
T = 128; PAD = 24
maps = {}
for st in ('b', 'a'):
    for k in ('GY', 'TOP', 'A1', 'A2', 'WT', 'SY', 'SID', 'LY', 'LID'):
        maps[k+st] = np.full((SZ, SX), -999 if k in ('GY', 'WT', 'SY', 'LY') else 0, np.int32)
maps['CHG'] = np.zeros((SZ, SX), np.int32)        # 열마다 바뀐 칸 수
maps['FACEd_a'] = np.zeros((SZ, SX), np.int16); maps['FACEd_b'] = np.zeros((SZ, SX), np.int16)    # 드러난 옆면(이웃보다 3칸↑) 흙 칸 수
maps['FACEs_a'] = np.zeros((SZ, SX), np.int16); maps['FACEs_b'] = np.zeros((SZ, SX), np.int16)    # 드러난 옆면 돌 칸 수
res = collections.Counter(); lists = collections.defaultdict(list)
S26 = np.ones((3, 3, 3), bool); S6 = nd.generate_binary_structure(3, 1)
DOUBLE = {'tall_grass', 'large_fern', 'peony', 'rose_bush', 'lilac', 'sunflower', 'tall_seagrass', 'pitcher_plant'}
t0 = time.time()


def col_maps(V, Lt, ox, oz, sx, sz, st, vx, vz):
    """V 안 (vx,vz)부터 sx×sz 칸을 지도 (ox,oz)에 적는다."""
    v = V[:, vz:vz+sz, vx:vx+sx]
    nat, wat, tp, air = Lt['nat'], Lt['wat'], Lt['tp'], Lt['air']
    gy = 383-np.argmax(nat[v][::-1], 0); has = nat[v].any(0)
    ii, jj = np.meshgrid(np.arange(sz), np.arange(sx), indexing='ij')
    sl = (slice(oz, oz+sz), slice(ox, ox+sx))
    maps['GY'+st][sl] = np.where(has, gy-64, -999)
    maps['TOP'+st][sl] = v[gy, ii, jj]
    maps['A1'+st][sl] = v[np.clip(gy+1, 0, 383), ii, jj]; maps['A2'+st][sl] = v[np.clip(gy+2, 0, 383), ii, jj]
    w = wat[v]; maps['WT'+st][sl] = np.where(w.any(0), 383-np.argmax(w[::-1], 0)-64, -999)
    na = ~air[v]; sy = 383-np.argmax(na[::-1], 0); maps['SY'+st][sl] = np.where(na.any(0), sy-64, -999); maps['SID'+st][sl] = v[sy, ii, jj]
    t = tp[v]; ly = 383-np.argmax(t[::-1], 0); maps['LY'+st][sl] = np.where(t.any(0), ly-64, -999); maps['LID'+st][sl] = v[ly, ii, jj]


def faces(V, Lt, gy, st, core):
    """드러난 옆면: 이웃 지면보다 3칸↑ 높은 열의 이웃 쪽 옆면 칸 재질(흙류/돌류). gy = V 좌표(0..383)."""
    nm = Lt['nm']
    dirtish = np.array([q in ('dirt', 'coarse_dirt', 'rooted_dirt', 'grass_block', 'podzol', 'mud') for q in nm])
    rock = np.array([q in ('stone', 'andesite', 'tuff', 'cobblestone', 'mossy_cobblestone', 'granite', 'diorite', 'deepslate', 'calcite', 'gravel', 'clay') for q in nm])
    H, Zn, Xn = V.shape; yy = np.arange(H)[:, None, None]
    fd = np.zeros((Zn, Xn), np.int16); fs = np.zeros((Zn, Xn), np.int16)
    for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        gn = np.roll(np.roll(gy, -dz, 0), -dx, 1)
        m = (yy > gn[None]) & (yy <= gy[None]) & ((gy-gn) >= 3)[None]
        fd += (m & dirtish[V]).sum(0).astype(np.int16); fs += (m & rock[V]).sum(0).astype(np.int16)
    return fd, fs


for tz in range(Z0, Z1, T):
    for tx in range(X0, X1, T):
        sx, sz = min(T, X1-tx), min(T, Z1-tz)
        Vb, (RXb, RZb) = rd.read_box(tx-PAD, tz-PAD, tx+sx+PAD-1, tz+sz+PAD-1, 'before')
        Va, (RXa, RZa) = rd.read_box(tx-PAD, tz-PAD, tx+sx+PAD-1, tz+sz+PAD-1, 'after')
        assert (RXa, RZa) == (RXb, RZb)
        Lt = rd.luts()
        vx, vz = tx-RXa, tz-RZa; ox, oz = tx-X0, tz-Z0
        col_maps(Vb, Lt, ox, oz, sx, sz, 'b', vx, vz); col_maps(Va, Lt, ox, oz, sx, sz, 'a', vx, vz)
        D = Vb != Va
        dcol = D.sum(0)
        maps['CHG'][oz:oz+sz, ox:ox+sx] = dcol[vz:vz+sz, vx:vx+sx]
        nat, wat, tp, air, soft, leaf, log, art = Lt['nat'], Lt['wat'], Lt['tp'], Lt['air'], Lt['soft'], Lt['leaf'], Lt['log'], Lt['art']
        gyb = 383-np.argmax(nat[Vb][::-1], 0); gya = 383-np.argmax(nat[Va][::-1], 0)
        for st, V, gy in (('b', Vb, gyb), ('a', Va, gya)):
            fd, fs = faces(V, Lt, gy, st, None)
            maps['FACEd_'+st][oz:oz+sz, ox:ox+sx] = fd[vz:vz+sz, vx:vx+sx]; maps['FACEs_'+st][oz:oz+sz, ox:ox+sx] = fs[vz:vz+sz, vx:vx+sx]
        if not dcol.any():
            print(R, '타일', tx, tz, '변경 없음', round(time.time()-t0), flush=True); continue
        # 검사 범위: 바뀐 열 둘레 8칸(타일 핵심 안)
        near = nd.binary_dilation(dcol > 0, np.ones((17, 17), bool))
        core = np.zeros_like(near); core[vz:vz+sz, vx:vx+sx] = True
        # y 범위
        ylo = max(int(min(gyb[near].min(), gya[near].min()))-12, 0); yhi = min(int(max(gyb[near].max(), gya[near].max()))+40, 383)
        sl3 = slice(ylo, yhi+1)
        out_t = {}
        for st, V, gy in (('b', Vb, gyb), ('a', Va, gya)):
            v = V[sl3]
            # 1) 뜬 땅: 고체(자연·인공·원목) 26방 덩어리 중 바닥 층·옆 경계에 안 닿는 1–200칸
            solid = nat[v] | art[v] | log[v]
            lab, k = nd.label(solid, S26)
            ground = np.zeros(k+1, bool)
            ground[np.unique(lab[0])] = True; ground[np.unique(lab[:, 0])] = True; ground[np.unique(lab[:, -1])] = True; ground[np.unique(lab[:, :, 0])] = True; ground[np.unique(lab[:, :, -1])] = True
            sz_ = np.bincount(lab.ravel(), minlength=k+1)
            fl = ~ground & (sz_ <= 200); fl[0] = False
            # 원목만으로 된 덩어리는 나무(아래 2)에서 봄
            fl_nat = np.zeros(k+1, bool); fl_nat[np.unique(lab[(nat[v] | art[v]) & (lab > 0)])] = True
            flm = fl[lab] & fl_nat[lab] & near[None] & core[None]
            out_t['뜬땅칸_'+st] = flm
            # 2) 나무 부품 26방 덩어리: 원목 없음 → 공중(6방 이웃에 고체 없음)/기댐
            t = tp[v] & (np.arange(ylo, yhi+1)[:, None, None] > gy[None])
            labt, kt = nd.label(t, S26)
            haslog = np.zeros(kt+1, bool); haslog[np.unique(labt[log[v] & (labt > 0)])] = True
            sup = nat[v] | art[v]
            touch = np.zeros(kt+1, bool); touch[np.unique(labt[nd.binary_dilation(sup, S6) & (labt > 0)])] = True
            # 땅에 선 원목: 원목 바로 밑이 고체(자연·인공)
            lg = log[v]; below = np.zeros_like(lg); below[1:] = sup[:-1]
            grounded = np.zeros(kt+1, bool); grounded[np.unique(labt[lg & below & (labt > 0)])] = True
            nolog = ~haslog; nolog[0] = False
            air_ = ~touch & nolog; lean = touch & nolog
            nog = haslog & ~grounded; nog[0] = False      # 원목은 있으나 땅에 안 선 덩어리(공중 나무)
            out_t['잎공중_'+st] = air_[labt] & near[None] & core[None]
            out_t['잎기댐_'+st] = lean[labt] & near[None] & core[None]
            out_t['나무공중_'+st] = nog[labt] & ~touch[labt] & near[None] & core[None]
            # 사라질 잎: 비영구 잎인데 원목에서 6칸 넘음(택시 거리, 잎 통해) — 단순히 원목까지 맨해튼 거리 > 6
            if lg.any():
                dl = nd.distance_transform_cdt(~lg, metric='taxicab')
            else:
                dl = np.full(lg.shape, 99)
            nonp = np.array([io.REG.props[i].get('persistent') == 'false' for i in range(len(io.REG.names))])
            out_t['사라질잎_'+st] = leaf[v] & nonp[v] & (dl > 6) & near[None] & core[None]
            # 3) 반쪽 두 칸 식물
            half = np.array([io.REG.props[i].get('half', '') for i in range(len(io.REG.names))]); dbl = np.array([q in DOUBLE for q in Lt['nm']])
            up = dbl[v] & (half[v] == 'upper'); lo = dbl[v] & (half[v] == 'lower')
            bad_up = up.copy(); bad_up[1:] &= ~(lo[:-1] & (Lt['nm'][v[:-1]] == Lt['nm'][v[1:]])); bad_up[0] = up[0]
            bad_lo = lo.copy(); bad_lo[:-1] &= ~(up[1:] & (Lt['nm'][v[1:]] == Lt['nm'][v[:-1]]))
            out_t['반쪽식물_'+st] = (bad_up | bad_lo) & near[None] & core[None]
            # 4) 뜬 덮개 식물(밑이 공기·물·잎)
            cov = soft[v] & ~air[v] & ~np.isin(Lt['nm'][v], ['snow', 'lily_pad'])
            bl_ = np.zeros_like(cov); bl_[1:] = (air[v[:-1]] | wat[v[:-1]] | leaf[v[:-1]] | (soft[v[:-1]] & ~dbl[v[:-1]]))
            out_t['뜬덮개_'+st] = cov & bl_ & ~(up) & near[None] & core[None]
        # 5) 묻힌 줄기: 전엔 지면 위 원목, 후엔 같은 자리 원목이 지면 이하
        yy = np.arange(ylo, yhi+1)[:, None, None]
        vb, va = Vb[sl3], Va[sl3]
        bur = log[va] & log[vb] & (yy > gyb[None]) & (yy <= gya[None]) & core[None]
        bur_new_any = log[va] & (yy <= gya[None]) & ~(log[vb] & (yy <= gyb[None])) & core[None] & near[None]
        # 6) 땅 밑 새 빈칸: 후 지면 밑인데 전엔 고체, 후엔 공기
        hole = (yy < gya[None]) & ~air[vb] & ~soft[vb] & air[va] & core[None]
        # 7) 물 샘: 후 물 칸의 옆(같은 높이)이나 밑이 공기·덮개(물 아님)
        w = wat[va]
        leak = np.zeros_like(w)
        for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nb = np.roll(np.roll(va, -dz, 1), -dx, 2); leak |= w & (air[nb] | (soft[nb] & ~wat[nb]))
        bel = np.zeros_like(w); bel[1:] = air[va[:-1]]; leak |= w & bel
        leak_b = np.zeros_like(w); wbm = wat[vb]
        for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nb = np.roll(np.roll(vb, -dz, 1), -dx, 2); leak_b |= wbm & (air[nb] | (soft[nb] & ~wat[nb]))
        leak &= core[None] & near[None]; leak_b &= core[None] & near[None]
        # 기록
        def pts(m, n=40):
            z_, y_, x_ = None, None, None
            y_, z_, x_ = np.nonzero(m)
            return [[int(x_[i]+RXa), int(y_[i]+ylo-64), int(z_[i]+RZa)] for i in range(min(n, len(x_)))], len(x_)
        def comps(m):
            lab, k = nd.label(m, S26); o = []
            for i, s in enumerate(nd.find_objects(lab)):
                c = (lab[s] == i+1).sum(); o.append([int((s[2].start+s[2].stop)//2+RXa), int(s[0].start+ylo-64), int((s[1].start+s[1].stop)//2+RZa), int(c)])
            return o
        for key in ('뜬땅칸', '잎공중', '잎기댐', '나무공중', '사라질잎', '반쪽식물', '뜬덮개'):
            mb, ma = out_t[key+'_b'], out_t[key+'_a']
            res[key+'_전'] += int(mb.sum()); res[key+'_후'] += int(ma.sum())
            newm = ma & ~mb
            res[key+'_새로'] += int(newm.sum())
            if newm.any():
                for c in comps(newm): lists[key+'_새로'].append(c)
        res['묻힌줄기_전엔위'] += int(bur.sum()); res['새로묻힌원목'] += int(bur_new_any.sum())
        if bur.any(): lists['묻힌줄기'] += comps(bur)
        if bur_new_any.any(): lists['새로묻힌원목'] += comps(bur_new_any)
        res['땅밑새빈칸'] += int(hole.sum())
        if hole.any(): lists['땅밑새빈칸'] += pts(hole)[0]
        res['물샘_후'] += int(leak.sum()); res['물샘_전'] += int(leak_b.sum()); res['물샘_새로'] += int((leak & ~leak_b).sum())
        if (leak & ~leak_b).any(): lists['물샘_새로'] += pts(leak & ~leak_b)[0]
        print(R, '타일', tx, tz, dict(res), round(time.time()-t0), flush=True)
np.savez_compressed(rd.HERE/f'p2_{R}_지도.npz', origin=np.array([X0, Z0]), names=np.array([rd.short(q) for q in io.REG.names]), keys=np.array(io.REG.keys), **maps)
json.dump(dict(구역=R, 합=dict(res), 목록={k: v[:200] for k, v in lists.items()}, 목록수={k: len(v) for k, v in lists.items()}), open(rd.HERE/f'p2_{R}_결과.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print('끝', R, dict(res))
