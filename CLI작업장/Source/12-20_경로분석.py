# -*- coding: utf-8 -*-
"""12-20 경로 분석(읽기만): 걷기 경로를 구간으로 나누고 칸마다 폭·머리 높이·블록빛·하늘빛, 사다리·덩굴 구간 길이와 휴식참을 잰다.
사용: python -I -X utf8 12-20_경로분석.py C1 1   (이름, 모드)"""
import sys, json, collections
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import importlib.util
sp = importlib.util.spec_from_file_location('w', str(Path(__file__).resolve().parent/'12-20_걷기.py')); W = importlib.util.module_from_spec(sp); sp.loader.exec_module(W)
ED = W.ED
KIND = ['start', 'walk', 'climb', 'climb_down', 'swim', 'swim_down', 'drop_w', 'bubble', 'fall', 'jump']
KO = {'jump': '점프(1칸 턱)','start': '출발', 'walk': '걷기', 'climb': '사다리·덩굴', 'climb_down': '사다리 내림', 'swim': '헤엄', 'swim_down': '잠수', 'drop_w': '물로 뛰어내림', 'bubble': '기포 기둥', 'fall': '폭포 거슬러'}

def main(name, mode):
    Z = np.load(ED/f'판독_{name}.npz'); V = Z['V']; keys = [str(k) for k in Z['keys']]; box = [int(v) for v in Z['box']]
    x0, z0, x1, z1, y0, y1 = box
    T = W.tables(keys); NC = T['nocol'][V]
    L = np.load(ED/f'{name}_빛.npz'); BL = L['BL']; SK = L['SK']
    P = np.load(ED/f'{name}_경로_M{mode}.npy')
    NY, NZ, NX = V.shape
    # 서는 높이 지도(층 무시): 폭 계산용
    cells = []
    for r in P:
        t, x, y, z, k = r; k = KIND[int(k)]
        lx, ly, lz = int(x)-x0, y-y0, int(z)-z0
        fc = int(np.ceil(ly)) if t == 0 else int(ly)
        head = 0
        while fc+head < NY and NC[fc+head, lz, lx] and head < 40: head += 1
        bl = int(BL[min(NY-1, fc), lz, lx]); sk = int(SK[min(NY-1, fc), lz, lx])
        blk = W.base(keys[V[max(0, fc-1), lz, lx]]) if t == 0 else W.base(keys[V[fc, lz, lx]])
        cells.append(dict(t=int(t), x=int(x), y=float(y), z=int(z), k=k, head=head, bl=bl, sk=sk, blk=blk))
    # 폭: 걷는 칸에서 진행 방향에 수직으로, 같은 높이(±1칸) 설 수 있는 칸이 이어지는 수
    g = None
    def standable(lx, lz, ly):
        if not (0 <= lx < NX and 0 <= lz < NZ): return False
        for d in (0, 1, -1):
            fy = int(np.ceil(ly))+d
            if 1 <= fy < NY-1 and NC[fy, lz, lx] and NC[fy+1, lz, lx] and not NC[fy-1, lz, lx]: return True
        return False
    for i, c in enumerate(cells):
        if c['t'] != 0: c['w'] = None; continue
        j0, j1 = max(0, i-3), min(len(cells)-1, i+3)
        dx, dz = cells[j1]['x']-cells[j0]['x'], cells[j1]['z']-cells[j0]['z']
        if abs(dx) >= abs(dz): px, pz = 0, 1
        else: px, pz = 1, 0
        lx, lz, ly = c['x']-x0, c['z']-z0, c['y']-y0
        w = 1; hm = c['head']
        fy0 = int(np.ceil(ly))
        for sgn in (1, -1):
            for s in range(1, 25):
                a, b = lx+sgn*px*s, lz+sgn*pz*s
                if standable(a, b, ly):
                    w += 1
                    hh = 0
                    while fy0+hh < NY and NC[fy0+hh, b, a] and hh < 40: hh += 1
                    hm = max(hm, hh)
                else: break
        c['w'] = w; c['headmax'] = hm
    # 구간
    segs = []
    for c in cells:
        k = c['k'] if c['k'] not in ('start',) else 'walk'
        if k == 'climb_down': k = 'climb'
        if segs and segs[-1]['k'] == k: segs[-1]['c'].append(c)
        else: segs.append(dict(k=k, c=[c]))
    out = []
    for s in segs:
        c = s['c']; ys = [q['y'] for q in c]
        d = collections.OrderedDict(종류=KO[s['k']], 칸=len(c), 시작=[c[0]['x'], c[0]['y'], c[0]['z']], 끝=[c[-1]['x'], c[-1]['y'], c[-1]['z']],
                                    오름=round(max(ys)-min(ys), 1), Y=[min(ys), max(ys)])
        ws = [q['w'] for q in c if q['w']]
        if ws: d['폭_최소'] = int(min(ws)); d['폭_중간'] = float(np.median(ws))
        d['머리_최소'] = int(min(q['head'] for q in c))
        hm = [q.get('headmax') for q in c if q.get('headmax') is not None]
        if hm: d['단면머리_최소'] = int(min(hm)); d['블록빛_최소'] = int(min(q['bl'] for q in c)); d['블록빛_중간'] = float(np.median([q['bl'] for q in c]))
        d['하늘빛_최대'] = int(max(q['sk'] for q in c))
        if s['k'] == 'climb':
            d['재료'] = dict(collections.Counter(q['blk'] for q in c))
            # 휴식참: 사다리 칸 옆(4방향)에 설 수 있는 자리(발 높이 = 그 칸)
            rest = []
            for q in c:
                lx, lz, fy = q['x']-x0, q['z']-z0, int(q['y'])-y0
                for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    a, b = lx+dx, lz+dz
                    if 0 <= a < NX and 0 <= b < NZ and NC[fy, b, a] and NC[fy+1, b, a] and not NC[fy-1, b, a]:
                        rest.append(int(q['y'])); break
            d['옆에_설자리_Y'] = sorted(set(rest))
        out.append(d)
    # 휴식참 없는 가장 긴 오름(사다리 구간 안)
    res = dict(이름=name, 모드=mode, 구간=out)
    walk = [c for c in cells if c['t'] == 0]
    res['걷는칸'] = len(walk)
    res['걷는칸_빛0'] = sum(1 for c in walk if c['bl'] == 0 and c['sk'] == 0)
    res['걷는칸_블록빛8미만'] = sum(1 for c in walk if c['bl'] < 8)
    res['걷는칸_폭5미만'] = sum(1 for c in walk if c['w'] and c['w'] < 5)
    res['걷는칸_머리4미만'] = sum(1 for c in walk if c['head'] < 4)
    res['걷는칸_단면머리4미만'] = sum(1 for c in walk if c.get('headmax', 99) < 4)
    res['단면머리4미만_자리'] = [[c['x'], c['y'], c['z'], c['w'], c['headmax']] for c in walk if c.get('headmax', 99) < 4]
    res['폭5미만_자리'] = [[c['x'], c['y'], c['z'], c['w']] for c in walk if c['w'] and c['w'] < 5]
    json.dump(res, open(ED/f'{name}_경로분석_M{mode}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    json.dump(cells, open(ED/f'{name}_경로칸_M{mode}.json', 'w', encoding='utf8'), ensure_ascii=False)
    for d in out: print(json.dumps(d, ensure_ascii=False))
    print({k: v for k, v in res.items() if k != '구간'})

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
