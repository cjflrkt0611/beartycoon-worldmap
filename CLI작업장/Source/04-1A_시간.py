"""04-1A 설계 시간표 (읽기 전용). 걷기 4.3, 달리기 5.6, 사다리·덩굴 2.35 [추정] 블록/초,
기포 기둥 상승 평균 10 블록/초 [추정: 26.2 위 방향 기둥 최대 0.7블록/틱], 낙하 = 자바 중력(틱마다 vy=(vy-0.08)*0.98).
선반은 1:3.3(높이 1당 수평 3.3)으로 길이를 잡는다. 휴식참 1곳 = 1.5초.
현재 시간: QA/04-1A_실측.json(걷기 그래프 최단경로). 대안 C(고원①–중앙 24블록 암교)는 그래프에 임시 띠를 넣어 다시 잰다.
출력: QA/04-1A_시간.json
"""
import json, math
from pathlib import Path
import numpy as np
import importlib.util

WS = Path(__file__).resolve().parents[1]; ED = WS/'Editing'; QA = WS/'QA'
WALK, RUN, LAD, BUBV = 4.3, 5.6, 2.35, 10.0
SHELF = 3.3

def fall_s(h):
    y = 0.0; v = 0.0; t = 0
    while y < h:
        v = (v+0.08)*0.98; y += v; t += 1
    return t/20

def seg_time(segs, run=False):
    tot = 0.0; rows = []
    for name, mode, val, extra in segs:
        if mode == 'walk': t = val/(RUN if run else WALK)
        elif mode == 'shelf': t = val*SHELF/(RUN if run else WALK)
        elif mode == 'ladder': t = val/LAD+extra*1.5
        elif mode == 'bubble': t = val/BUBV+1.0
        elif mode == 'fall': t = fall_s(val)+extra
        else: raise ValueError(mode)
        rows.append((name, mode, val, round(t, 1))); tot += t
    return round(tot, 1), rows

C1_UP_SLOW = [('입구까지(R12 길 4303,1977에서)', 'walk', 12, 0), ('진입 굴(물받이 웅덩이·물안개)', 'walk', 79, 0),
              ('S1 북벽 선반 23칸 오름', 'shelf', 23, 0), ('F1 커튼 뒤 P2 둘레', 'walk', 10, 0),
              ('S2 덩굴·사다리 25칸(휴식참 1)', 'ladder', 25, 1), ('P3 둘레', 'walk', 6, 0),
              ('S3 남·서·북벽 선반 28칸(채광창 W1 지남)', 'shelf', 28, 0),
              ('S4 F4 커튼 뒤', 'walk', 10, 0), ('S4 사다리 33칸(휴식참 1)', 'ladder', 33, 1),
              ('S5 덩굴 21칸(휴식참 1)', 'ladder', 21, 1), ('S6 균열 선반 10칸 → 정상 지면', 'shelf', 10, 0)]
C1_UP_FAST = C1_UP_SLOW[:7]+[('S4 F4 커튼 속 기포 기둥 33칸', 'bubble', 33, 0), ('기둥 출구 → P5 둘레', 'walk', 6, 0)]+C1_UP_SLOW[9:]
C2_UP_SLOW = [('입구까지(R10 길 끝 5352,2252)', 'walk', 3, 0), ('입구 굴 → R1', 'walk', 30, 0),
              ('T1 R1 동벽 선반 28칸', 'shelf', 28, 0), ('T1 낮은 굴 → R2', 'walk', 8, 0),
              ('T2 좁은 굴', 'walk', 12, 0), ('T2 덩굴 굴뚝 28칸(휴식참 1)', 'ladder', 28, 1),
              ('T3 R3 커튼 뒤', 'walk', 12, 0), ('T3 사다리 23칸(휴식참 1)', 'ladder', 23, 1), ('T3 선반 11칸', 'shelf', 11, 0),
              ('T4 R4 동벽 선반 12칸', 'shelf', 12, 0), ('T4 사다리 12칸', 'ladder', 12, 0),
              ('T5 운석 잔해 비탈', 'walk', 8, 0), ('T5 덩굴 벽 30칸(휴식참 1)', 'ladder', 30, 1), ('바위 틈 → 정상 지면', 'walk', 3, 0)]
C2_UP_FAST = C2_UP_SLOW[:7]+[('T3 커튼 안 기포 굴뚝 34칸', 'bubble', 34, 0), ('굴뚝 출구 → R4 둘레', 'walk', 6, 0)]+C2_UP_SLOW[9:]
C1_DOWN = [('정상 → P6 둘레(균열 선반)', 'walk', 20, 0), ('P6→P5 뛰어내림 21', 'fall', 21, 1.2), ('P5→P4 뛰어내림 33', 'fall', 33, 1.2),
           ('P4→P3 뛰어내림 28', 'fall', 28, 1.2), ('P3→P2 뛰어내림 25', 'fall', 25, 1.2), ('P2→P1 뛰어내림 25', 'fall', 25, 1.2), ('웅덩이 사이 이동 4칸×4', 'walk', 16, 0)]
C1_DOWN_FAST = [('균열 가장자리에서 뛰어듦 → P1 깊은 웅덩이 141칸(한 방향 낙하로)', 'fall', 141, 1.5)]
C1_EXIT = [('P1 → 진입 굴 → 입구', 'walk', 79, 0), ('입구 → 길', 'walk', 12, 0)]
C2_DOWN = [('정상 → 운석 구멍으로 뛰어듦 → R5 웅덩이 31', 'fall', 31, 1.2), ('R5→R4 낙하 굴 24', 'fall', 24, 1.2), ('R4→R3 낙하 굴 34', 'fall', 34, 1.2),
           ('R3→R2 낙하 굴 28', 'fall', 28, 1.2), ('R2→R1 낙하 굴 28', 'fall', 28, 1.2), ('낙하 굴 입구까지 걷기 6칸×4', 'walk', 24, 0)]
C2_DOWN_FAST = [('정상 → 운석 구멍으로 뛰어듦 → R5 웅덩이 31', 'fall', 31, 1.2), ('R5 → 남서 곁굴', 'walk', 25, 0), ('마른 수직굴 116칸 → 문간 웅덩이(깊이 5)', 'fall', 116, 1.5)]
C2_EXIT = [('R1 → 입구 굴 → 입구', 'walk', 30, 0), ('입구 → 길', 'walk', 3, 0)]
C2_EXIT_DOOR = [('문간 방 → 철문 → 입구 굴 → 길', 'walk', 28, 0)]

def option_c():
    """대안 C: 고원① 동끝 (4694,1926) – 중앙 서끝 (4718,1926) 7폭 암교를 그래프에 넣고 정상→사원을 다시 잰다."""
    spec = importlib.util.spec_from_file_location('m', WS/'Source/04-1A_실측.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    D, nm, T, B1, S = m.load()
    A = np.load(ED/'04-1A_복구.npz'); g = A['g_after'].astype(int); fl = D['ws_fl'].astype(int)
    OX, OZ, N = m.OX, m.OZ, m.N
    # 같은 Z줄(X축 정렬)에서 고원① 정상 가장자리(Y≥210)와 중앙 정상 가장자리(Y≥230)가 가장 가까운 줄을 찾는다
    r = T['regions']; best = None
    for z in range(1880, 1990):
        row = g[z-OZ]; rr = r[z-OZ]
        wx = np.nonzero((rr == 4) & (row >= 210))[0]; cx = np.nonzero((rr == 1) & (row >= 230))[0]
        if len(wx) and len(cx):
            xa, xb = wx.max(), cx[cx > wx.max()].min() if (cx > wx.max()).any() else None
            if xb is not None and (best is None or xb-xa < best[0]): best = (int(xb-xa), z, int(xa), int(xb))
    span, zc, xa, xb = best
    ya, yb = int(g[zc-OZ, xa]), int(g[zc-OZ, xb])
    for x in range(xa, xb+1):
        t = (x-xa)/(xb-xa)
        y = round(ya+(yb-ya)*t-3*math.sin(math.pi*t))
        g[zc-3-OZ:zc+4-OZ, x] = y
    cl = m.art_clusters(); lad, _ = m.ladder_links(D, cl)
    G = m.build_graph(g, fl, lad)
    from scipy.sparse.csgraph import dijkstra
    s = (1951-OZ)*N+(4460-OX); t_ = (1749-OZ)*N+(5039-OX)
    d = dijkstra(G, indices=[s], limit=2000)[0]
    return dict(z=zc, x=[xa+OX, xb+OX], span=span, arch_y=[ya, yb], w_summit_to_temple_walk=round(float(d[t_]), 1), run=round(float(d[t_])*WALK/RUN, 1))

def main():
    R = json.loads((QA/'04-1A_실측.json').read_text(encoding='utf8'))
    out = {}
    for key, segs in (('①오르기_걷는길', C1_UP_SLOW), ('①오르기_기포기둥', C1_UP_FAST), ('②오르기_걷는길', C2_UP_SLOW), ('②오르기_기포굴뚝', C2_UP_FAST),
                      ('①내리기_단별', C1_DOWN), ('①내리기_균열낙하', C1_DOWN_FAST), ('①출구까지', C1_EXIT),
                      ('②내리기_단별', C2_DOWN), ('②내리기_철문지름길(밖까지)', C2_DOWN_FAST), ('②출구까지', C2_EXIT), ('②철문출구', C2_EXIT_DOOR)):
        w, rows = seg_time(segs); r, _ = seg_time(segs, run=True)
        out[key] = dict(walk_s=w, run_s=r, rows=rows)
    out['대안C'] = option_c()
    out['fall_table'] = {h: fall_s(h) for h in (21, 23, 25, 28, 33, 34, 113, 141)}
    tc, tf = R['times_현재'], R['times_상판보수가정']
    out['현재'] = {
        '①길끝→정상': tc['R12끝_고원①남서발치 → 고원①정상'], '②길끝→정상': tc['R10끝_고원②남쪽발치 → 고원②정상'],
        '①정상→사원(지금, 다리5 끊김)': tc['고원①정상 → 사원'], '①정상→사원(상판 보수)': tf['고원①정상 → 사원'], '②정상→사원': tc['고원②정상 → 사원']}
    (QA/'04-1A_시간.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
    for k, v in out.items():
        if isinstance(v, dict) and 'walk_s' in v: print(k, v['walk_s'], v['run_s'])
        else: print(k, v)

if __name__ == '__main__':
    main()
