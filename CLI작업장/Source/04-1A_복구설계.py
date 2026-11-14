"""04-1A 진입로 삭제·복구 설계 (읽기 전용, 월드 쓰기 없음).
진입로마다 없앨 범위·복구 기준·바뀌는 열 수·블록 양을 계산하고, 복구 후 높이(설계 시뮬레이션)를 만든다.

복구 기준
- 바람 원본 B3(작업장 = B3 로컬 + (4104,1054))에 진입로가 없던 곳: B3 지형으로 되돌림  (E1 남서 사다리, E3 NW 다리 착지, E6 W 서벽 옛 다리 홈)
- B3에도 진입로가 있던 곳(옛 진입 A = S 고원, B = SE 고원): B1(진입로 공사 전) 고원 몸체(B1 ≥ 150)는 B1 높이로,
  그 밖(저지)은 지금 지형 유지(B1의 둑은 B3에서 이미 걷어냄). 속 빈 굴(옛 회랑)은 메움.
- 사다리·휴식참·울타리·석재 계단·다리 상판은 블록 제거(공기 또는 원래 지형).
- 다리 상판 끊김 2곳: B3 상판으로 보수(다리 개선 항목).
출력: Editing/04-1A_복구.npz (g_after, masks), QA/04-1A_복구.json
실행: python -I Source/04-1A_복구설계.py
"""
import json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd

WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; QA = WS/'QA'; ROOT = WS.parent
WIND = ROOT/'바람마을/BearTycoon_B3_Wind/WorldPainter'
OX, OZ, N = 4104, 1054, 1792

def box_mask(x0, z0, x1, z1):
    m = np.zeros((N, N), bool); m[z0-OZ:z1-OZ+1, x0-OX:x1-OX+1] = True; return m

def regions_of(m):
    zz, xx = np.nonzero(m)
    return sorted({f'r.{(x+OX)//512}.{(z+OZ)//512}.mca' for x, z in zip(xx[::7], zz[::7])} | {f'r.{(xx.min()+OX)//512}.{(zz.min()+OZ)//512}.mca', f'r.{(xx.max()+OX)//512}.{(zz.max()+OZ)//512}.mca'}) if len(zz) else []

def main():
    D = np.load(ED/'04-1A_판독.npz'); nm = json.loads((ED/'04-1A_판독_이름.json').read_text(encoding='utf8'))
    g = D['ws_g'].astype(int); b3 = D['b3_g'].astype(int)
    b1 = np.load(WIND/'b1_terrain_data.npz')['height'].astype(int)
    cave = D['ws_cave_n'].astype(int)
    P = np.load(ED/'04-1A_인공블록.npy').astype(int)
    S = json.loads((WIND/'settings.json').read_text(encoding='utf8'))
    # 다리 발자국(인공 블록 제외용)
    bridge = np.zeros((N, N), bool)
    for b in S['bridges']:
        (x0, z0), (x1, z1) = b['start_xz'], b['end_xz']
        bridge[min(z0, z1)-4:max(z0, z1)+5, min(x0, x1)-4:max(x0, x1)+5] = True
    pm = np.zeros((N, N), bool); pm[P[:, 2]-OZ, P[:, 0]-OX] = True
    def art_in(m, excl_bridge=True):
        sel = m[P[:, 2]-OZ, P[:, 0]-OX]
        if excl_bridge: sel &= ~bridge[P[:, 2]-OZ, P[:, 0]-OX]
        q = P[sel]; bc = np.bincount(q[:, 3], minlength=10)
        return dict(total=int(len(q)), ladder=int(bc[1]), plank_slab=int(bc[2]), fence=int(bc[3]), stonebrick=int(bc[4]), y=[int(q[:, 1].min()), int(q[:, 1].max())] if len(q) else None)
    cut = np.abs(b3-b1) >= 2
    target = g.copy(); E = {}
    cave_lo = D['ws_cave_lo'].astype(int); art_hi = D['ws_art_hi'].astype(int)
    def add(key, name, m_terrain, tgt, m_art, m_cave=None, method='', note=''):
        # 인공 블록이 맨 위인 열(휴식참·다리 상판): 블록을 걷으면 그 아래 바닥(가장 낮은 빈칸 바로 아래)이 드러남
        top_art = m_art & ~bridge & (art_hi >= g) & (cave_lo > -64) & ~m_terrain
        tgt = tgt.copy(); tgt[top_art] = cave_lo[top_art]-1
        m_terrain = m_terrain | top_art
        dm = m_terrain & (tgt != g)
        target[dm] = tgt[dm]
        cv = 0
        if m_cave is not None:
            cv = int(cave[m_cave].sum())
        E[key] = dict(name=name, method=method, terrain_cols=int((dm & ~top_art).sum()), art_top_cols=int(top_art.sum()), raise_blocks=int(np.clip(tgt-g, 0, None)[dm & ~top_art].sum()), lower_blocks=int(np.clip(g-tgt, 0, None)[dm & ~top_art].sum()),
                      max_change=int(np.abs(tgt-g)[dm].max()) if dm.any() else 0, gallery_fill_blocks=cv, art=art_in(m_art), regions=regions_of(dm | m_art & pm), note=note,
                      box=[int(np.nonzero(m_art | dm)[1].min()+OX), int(np.nonzero(m_art | dm)[0].min()+OZ), int(np.nonzero(m_art | dm)[1].max()+OX), int(np.nonzero(m_art | dm)[0].max()+OZ)])
        return dm
    # E1 남서 사다리 (W 고원 = 고원①)
    m = box_mask(4405, 2062, 4436, 2100)
    add('E1', '남서 사다리 진입로 (고원① 남서면): 협곡 홈 + 사다리 Y77–219 + 휴식참 12', m & (np.abs(g-b3) >= 1), b3, m,
        method='B3 되돌림(홈 메움, 사다리·휴식참·울타리 제거). 입구 앞 흙길 (4337,2098)–(4419,2096)은 접경 길 끝으로 남기고 고원① 동굴 입구 쪽으로 다시 잇는 위치만 기록')
    # E2 남동 사다리 (SE 고원 = 고원②)
    m = box_mask(5340, 2244, 5362, 2262)
    add('E2', '남동 사다리 진입로 (고원② 남면): 사다리 Y81–225 + 휴식참 13', m & (np.abs(g-b3) >= 1) & (g < 100), b3, m,
        method='블록 제거(사다리·휴식참·울타리). 사다리가 붙은 절벽은 W07에서 이미 B1 높이로 메운 자연 절벽이라 지형은 그대로',
        note='고원② 동굴 입구를 이 자리 동쪽 (5404,2238) 둘레로 낸다')
    # E3 NW 툰드라 다리 (03-1 패드 → NW 고원)
    m = box_mask(4744, 1265, 4760, 1352)
    m_t = np.zeros((N, N), bool)   # 착지부 아래·둘레는 03-1 설산 결과(B3와 다름)라 지형은 건드리지 않음
    add('E3', 'NW 다리 (03-1 패드 Z1262 → NW 고원 북끝, X4752 Z1270–1349, 상판 Y234–237)', m_t, b3, m,
        method='다리 상판·난간 블록만 제거(지형 변경 0). 03-1 끝 패드(Y236)와 산맥길은 03-1 결과라 그대로 둠(패드 끝은 전망 턱이 됨). NW 고원 북끝 착지 자리는 난간 없는 절벽 끝이 되므로 B에서 끝 1–2칸만 자연 암반 턱으로 다듬음',
        note='11/14 폐기 결정(설산–바람 연결 없음)과 결정 6(진입용 다리 삭제)에 따름')
    # E4 옛 진입 A (S 고원 남면)
    mA = box_mask(4893, 2236, 5205, 2398)
    body = b1 >= 150
    tA = np.where(body, b1, g)
    m_tA = mA & cut & body & (np.abs(g-b1) >= 2)
    m_gA = mA & (cave >= 2) & ~bridge
    add('E4', '옛 진입 A 잔재 (S 고원 남면): 깎인 나선 턱·석재 계단·울타리·속 굴', m_tA, tA, mA, m_cave=m_gA,
        method='B1(진입로 공사 전) 고원 몸체 높이로 메움 → 남면 절벽이 다른 면처럼 이어짐. 속 굴 메움. 저지 쪽은 지금 산록 유지')
    # E5 옛 진입 B (SE 고원 남·동면)
    mB = box_mask(5268, 2108, 5592, 2292) & ~box_mask(5340, 2244, 5362, 2262)
    m_tB = mB & cut & body & (np.abs(g-b1) >= 2)
    m_gB = mB & (cave >= 2) & ~bridge
    add('E5', '옛 진입 B 잔재 (고원② 남동부): 덜 메운 턱(Y105–114)·정상 구멍(최대 129칸)·석재 계단·속 굴', m_tB, np.where(body, b1, g), mB, m_cave=m_gB,
        method='B1 고원 몸체 높이로 메움(남동 모서리 낮은 턱 포함), 속 굴 메움. 고원② 동굴은 메운 뒤의 암반에 판다')
    # E6 W 고원 서벽 옛 다리 홈 + 내려가는 길
    m = box_mask(4335, 1866, 4440, 1950)
    add('E6', 'W 고원(고원①) 서벽 옛 02R 다리 접속부: 서벽 홈(최대 29칸) + 석재 계단 + Y200–218로 내려가는 흙길', m & (np.abs(g-b3) >= 2), b3, m,
        method='B3 되돌림. 정상 흙길은 끝을 정상 안쪽에서 자연스럽게 끝냄')
    # 다리 상판 끊김 보수 (다리 개선)
    nb3 = nm['b3']; spr = np.array(['spruce' in x for x in nb3])
    gap = np.zeros((N, N), bool)
    for b in S['bridges']:
        (x0, z0), (x1, z1) = b['start_xz'], b['end_xz']
        zs, xs = slice(min(z0, z1)-3, max(z0, z1)+4), slice(min(x0, x1)-3, max(x0, x1)+4)
        gap[zs, xs] |= spr[D['b3_gid'][zs, xs]] & (b3[zs, xs]-g[zs, xs] > 2)
    gdeck = []
    lab, n = nd.label(gap)
    for i in range(1, n+1):
        zz, xx = np.nonzero(lab == i)
        gdeck.append(dict(box=[int(xx.min()+OX), int(zz.min()+OZ), int(xx.max()+OX), int(zz.max()+OZ)], cols=len(zz), deck_y=[int(b3[zz, xx].min()), int(b3[zz, xx].max())], now_y=[int(g[zz, xx].min()), int(g[zz, xx].max())],
                         regions=regions_of(lab == i)))
    target[gap] = b3[gap]
    # 요약
    tot_cols = int((target != g).sum())
    allm = target != g
    res = dict(entrances=E, deck_gaps=gdeck, total_terrain_cols=tot_cols, total_raise=int(np.clip(target-g, 0, None).sum()), total_lower=int(np.clip(g-target, 0, None).sum()),
               regions=sorted(set(sum([e['regions'] for e in E.values()], []) + sum([d['regions'] for d in gdeck], []))))
    T = np.load(WIND/'terrain_data.npz'); rg = T['regions']
    res['summit_area_ge200'] = {nmx: dict(now=int(((rg == i) & (g >= 200)).sum()), after=int(((rg == i) & (target >= 200)).sum()), b1=int(((rg == i) & (b1 >= 200)).sum()))
                                for i, nmx in ((6, 'S'), (5, 'SE'), (4, 'W'))}
    print(res['summit_area_ge200'])
    np.savez_compressed(ED/'04-1A_복구.npz', g_after=target.astype(np.int16), changed=allm, gap=gap)
    (QA/'04-1A_복구.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf8')
    for k, e in E.items(): print(k, {kk: vv for kk, vv in e.items() if kk not in ('name', 'method', 'note')})
    print(gdeck); print('total', tot_cols, res['total_raise'], res['total_lower'], res['regions'])

if __name__ == '__main__':
    main()
