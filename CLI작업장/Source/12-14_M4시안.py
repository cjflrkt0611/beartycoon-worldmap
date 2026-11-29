# -*- coding: utf-8 -*-
"""12-14 M4-A 시안: 마을 관문에서 다음 목적지가 보이게 — 시선 계산 · 경유 표지 사슬 · 배치 그림 · 전/후 눈높이 그림.
세계는 읽기만(정본 _20261128_2014). 쓰는 곳: CLI작업장\\Editing\\12-14, review\\claude\\12-0_전체검토\\시안\\M4_*"""
import sys, os, gzip, json, struct
W_ = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\output\월드정본\BearTycoon_W07_건축배치_정본_20261128_2014'
os.environ['C12_REGION'] = W_+r'\dimensions\minecraft\overworld\region'
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\12-2')
from c12 import *
import b31_io as io
from scipy import ndimage as nd
E14 = ROOT/'CLI작업장'/'Editing'/'12-14'; SEE = 320; EYE = 1.62
STEP = int(sys.argv[1]) if len(sys.argv) > 1 else 250      # 표지 사이 최대 거리(320칸 끝은 안개에 묻혀 250으로 잡음)
TOWERS = {'전망 망루 1': ('bt_watchtower_a', 36, (24, 14)), '전망 망루 2': ('bt_watchtower_b', 40, (18, 16)), '등대': ('bt_sp3_p5_lighthouse', 50, (27, 18))}
VILL = {'로비': (3088, 3219, 200), '화산': (1190, 1255, 150), '엘프': (1030, 2870, 150), '툰드라 성채': (4420, 600, 150), '바람': (5030, 1760, 150), '사막': (5160, 3700, 150), '늪·학원': (1783, 4440, 150),
        '버려진 섬': (3000, 4450, 150), '아칼라': (3720, 4450, 150), '멜레멜레': (3820, 5080, 150), '포니': (3100, 5080, 150)}
# (마을, 관문 이름, 관문 자리(없으면 None=마을 가장자리에서 목적지 쪽), 다음 목적지 이름, 목적지 x,z, 목적지 꼭대기에 더할 높이)
ROUTES = [('로비', '서쪽 진입로 망루(기존)', (2569, 3318), '엘프마을·고목', (1125, 2745)), ('로비', '북동 진입로 망루(기존)', (3577, 2855), '바람 동굴 입구', (4365, 1967)), ('로비', '북동 진입로 망루(기존)', (3577, 2855), '사막 북서 입구(강 다리)', (4014, 2760)),
          ('로비', '광장(3088,3219)', (3088, 3219), '서쪽 진입로 망루', (2569, 3318)), ('로비', '광장(3088,3219)', (3088, 3219), '북동 진입로 망루', (3577, 2855)), ('로비', '광장(3088,3219)', (3088, 3219), '황혼 운석호', (2930, 1490)),
          ('화산', '남쪽 가장자리', None, '엘프 고목', (1125, 2745)), ('엘프', '남쪽 가장자리', None, '쌍둥이산 보스 제단', (1768, 3852)), ('엘프', '동쪽 가장자리', None, '로비 서쪽 진입로 망루', (2569, 3318)),
          ('툰드라 성채', '남문', None, '바람 C 다리', (4694, 1894)), ('툰드라 성채', '서쪽', None, '얼음 칼날', (4069, 614)), ('바람', '서쪽 가장자리', None, '바람 C 다리', (4694, 1894)), ('바람', '북동', None, '바람 북동 고원', (5252, 1640)),
          ('사막', '북서쪽', None, '큰 피라미드', (4968, 3492)), ('사막', '북서쪽', None, '사막 북서 입구(강 다리)', (4014, 2760)), ('늪·학원', '학원 부지(1783,4440)', (1783, 4440), '쌍둥이산 보스 제단', (1768, 3852)),
          ('버려진 섬', '동쪽 해안', None, '아칼라 섬', (3720, 4450)), ('아칼라', '남쪽 해안', None, '멜레멜레 섬', (3820, 5080)), ('멜레멜레', '서쪽 해안', None, '포니 섬', (3100, 5080)), ('포니', '북쪽 해안', None, '버려진 섬', (3000, 4450)), ('로비', '남쪽(탑 본채 3055,3618)', (3055, 3618), '버려진 섬', (3000, 4450))]
def load():
    d = read_box('전체_20261128_2014', 0, 0, 6000, 6000, procs=10)
    raw = gzip.decompress(open(W_+r'\data\bt_place\command_storage.dat', 'rb').read()); _, root = io.parse(raw)
    log = root['data'][1]['contents'][1]['s'][1]['log'][1][1]; boxes = []
    gi = lambda c, k: struct.unpack('>i', c[k][1])[0]
    for e in log:
        ex = e['ex'][1]; boxes.append((e['label'][1], gi(ex, 'x1'), gi(ex, 'z1'), gi(ex, 'x2'), gi(ex, 'z2')))
    return d, boxes
def los(T, x0, z0, y0, x1, z1, y1, skip=4):
    """(x0,y0,z0) 눈 → (x1,y1,z1) 점. 맨 위 블록 높이 T(윗면 = T+1)에 막히는가. 반환 (보임, 가장 많이 가린 곳 x,z, 가린 높이)"""
    n = int(max(abs(x1-x0), abs(z1-z0)))+1
    if n < 2*skip+2: return True, None, 0
    t = np.linspace(0, 1, n+1)[skip:-skip]; xs = (x0+(x1-x0)*t).astype(int); zs = (z0+(z1-z0)*t).astype(int)
    line = y0+(y1-y0)*t; over = T[zs, xs]+1-line; i = int(np.argmax(over))
    return bool(over[i] <= 0), (int(xs[i]), int(zs[i])), float(over[i])
def main():
    d, boxes = load(); T = d['top'].astype(np.float32); G = d['ground'].astype(np.float32); wet = d['fluid'] > d['ground']
    names = [str(s) for s in d['names']]
    land = ~wet & (d['ground'] > -64)
    open_ = land & ((d['top']-d['ground']) <= 1) & ~d['lava']                    # 하늘 열린 땅(나무·건물 아래 아님)
    rng = nd.maximum_filter(G, 13)-nd.minimum_filter(G, 13)
    flat = open_ & (rng <= 4) & (nd.minimum_filter(open_.astype(np.uint8), 9) > 0)   # 망루를 놓을 만한 자리(13칸 안 높이차 4 이하, 9칸 안이 다 열린 땅)
    block = np.zeros(G.shape, bool); zz, xx = np.ogrid[0:6000, 0:6000]
    for nme, (vx, vz, vr) in VILL.items(): block |= (xx-vx)**2+(zz-vz)**2 <= vr*vr      # 마을 부지 안에는 놓지 않음(사용자가 직접 배치)
    for lb, x1, z1, x2, z2 in boxes: block[max(0, min(z1, z2)-16):max(z1, z2)+17, max(0, min(x1, x2)-16):max(x1, x2)+17] = True
    cand = flat & ~block & (G+40 <= 240)
    def snap(x, z, R=40, need=open_):
        best = None
        for r in range(0, R+1, 2):
            sub = need[max(0, z-r):z+r+1, max(0, x-r):x+r+1]
            if sub.any():
                q = np.argwhere(sub); q = q[np.argmin(np.abs(q[:, 0]-min(r, z))+np.abs(q[:, 1]-min(r, x)))]; return int(max(0, x-r)+q[1]), int(max(0, z-r)+q[0])
        return x, z
    def top_of(x, z, R=10):
        s = T[max(0, z-R):z+R+1, max(0, x-R):x+R+1]; return float(s.max())
    ST = 8; cz_, cx_ = np.nonzero(cand[::ST, ::ST]); CX = cx_*ST; CZ = cz_*ST; CG = G[CZ, CX]
    out = []
    for vn, gname, gate, dn, (dx_, dz_) in ROUTES:
        vx, vz, vr = VILL[vn]
        if gate is None:
            L = np.hypot(dx_-vx, dz_-vz); gx, gz = int(vx+(dx_-vx)/L*min(vr, L*0.4)), int(vz+(dz_-vz)/L*min(vr, L*0.4)); gx, gz = snap(gx, gz)
        else: gx, gz = snap(*gate)
        ge = G[gz, gx]+1+EYE; dist = float(np.hypot(dx_-gx, dz_-gz)); dtop = top_of(dx_, dz_)
        vis, where, ov = los(T, gx, gz, ge, dx_, dz_, dtop)
        visg, _, _ = los(G, gx, gz, ge, dx_, dz_, dtop)
        why = ''
        if not vis and where:
            wx, wz = where; why = ('숲·나무' if (visg or T[wz, wx]-G[wz, wx] > 3) else '능선')+f' ({wx},{wz}) {ov:+.0f}칸'
        r = dict(마을=vn, 관문=gname, 관문자리=[gx, int(G[gz, gx])+1, gz], 목적지=dn, 목적지자리=[dx_, dz_], 목적지꼭대기Y=int(dtop), 거리=int(dist), 시선트임=vis, 지금보임=bool(vis and dist <= SEE), 가리는것=why if not vis else ('거리 320칸 밖' if dist > SEE else ''))
        # ---- 경유 표지 사슬(탐욕): 지금 선 자리 눈에서 다음 표지 꼭대기가 보이고 310칸 안, 목적지 쪽으로 가장 많이 나아가는 자리
        chain = []; px, pz = gx, gz; guard = 0
        while np.hypot(dx_-px, dz_-pz) > STEP+20 or not los(T, px, pz, G[pz, px]+1+EYE, dx_, dz_, dtop)[0]:
            guard += 1
            if guard > 14: break
            rem = np.hypot(dx_-px, dz_-pz)
            if rem <= STEP+20:      # 거리는 되지만 가려짐 → 목적지 옆 표지가 필요(④)
                need = None
                for hh in (2, 4, 8, 12, 20, 36, 50, 80):
                    if los(T, px, pz, G[pz, px]+1+EYE, dx_, dz_, dtop+hh)[0]: need = hh; break
                chain.append(dict(종류='목적지 표지', x=dx_, z=dz_, y=int(dtop), 필요높이=need, 보임=need is not None, 앞자리에서거리=int(rem), 비고=(f'목적지 꼭대기보다 {need}칸 높은 표식이면 보임' if need else '80칸 표식으로도 안 보임'))); break
            ux, uz = (dx_-px)/rem, (dz_-pz)/rem
            ddx, ddz = CX-px, CZ-pz; along = ddx*ux+ddz*uz; perp = np.abs(-ddx*uz+ddz*ux); dd = np.hypot(ddx, ddz)
            m = (dd <= STEP) & (along >= STEP*0.45) & (perp <= 150) & (np.hypot(dx_-CX, dz_-CZ) > 60)
            idx = np.nonzero(m)[0]; pick = None
            if len(idx):
                order = idx[np.argsort(-(along[idx]+0.6*(CG[idx]-G[pz, px])))]          # 멀리·높은 자리 먼저
                e0 = G[pz, px]+1+EYE
                for H_, kind in ((36, '전망 망루 1'), (40, '전망 망루 2'), (50, '등대')):
                    for j in order[:400]:
                        if los(T, px, pz, e0, int(CX[j]), int(CZ[j]), CG[j]+H_)[0] and los(T, px, pz, e0, int(CX[j]), int(CZ[j]), CG[j]+H_-12)[0]: pick = (int(CX[j]), int(CZ[j]), kind, H_, True); break
                    if pick: break
                if pick is None:
                    j = order[0]; pick = (int(CX[j]), int(CZ[j]), '등대', 50, False)
            if pick is None:
                chain.append(dict(종류='놓을 땅 없음(물·절벽·숲)', x=int(px+ux*STEP), z=int(pz+uz*STEP), y=0, 보임=False, 비고=f'{STEP}칸 안에 평평한 열린 땅이 없음')); px, pz = snap(int(px+ux*STEP), int(pz+uz*STEP), 80, land); continue
            cx, cz, kind, H_, ok = pick
            chain.append(dict(종류=kind, x=cx, z=cz, y=int(G[cz, cx])+1, 꼭대기Y=int(G[cz, cx]+H_), 보임=ok, 앞자리에서거리=int(np.hypot(cx-px, cz-pz)), 비고='' if ok else '앞 자리에서 안 보임(지형·숲)'))
            px, pz = cx, cz
        fin = los(T, px, pz, G[pz, px]+1+EYE, dx_, dz_, dtop)[0] and np.hypot(dx_-px, dz_-pz) <= SEE
        if chain and chain[-1]['종류'] == '목적지 표지' and chain[-1]['보임']: fin = True
        r['사슬'] = chain; r['표지수'] = len(chain); r['새망루수'] = sum(1 for c in chain if c['종류'] in TOWERS); r['마지막표지에서_목적지보임'] = bool(fin); out.append(r)
        print(vn, '|', gname, '→', dn, '거리', r['거리'], '지금', r['지금보임'], r['가리는것'], '| 표지', len(chain), [(c['종류'], c['x'], c['z'], c['보임']) for c in chain], '끝', fin, flush=True)
    print('합계: 새 망루', sum(r['새망루수'] for r in out), '목적지 표지', sum(1 for r in out for c in r['사슬'] if c['종류'] == '목적지 표지'), '앞에서 안 보이는 망루', sum(1 for r in out for c in r['사슬'] if c['종류'] in TOWERS and not c['보임']), '놓을 땅 없음', sum(1 for r in out for c in r['사슬'] if c['종류'].startswith('놓을')), '끝까지 이어진 경로', sum(r['마지막표지에서_목적지보임'] for r in out), '/', len(out))
    json.dump(dict(경로=out, 설치상자=[list(b) for b in boxes]), open(E14/(f'M4_계산_{STEP}.json' if len(sys.argv) > 1 else 'M4_계산.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
if __name__ == '__main__':
    main()
