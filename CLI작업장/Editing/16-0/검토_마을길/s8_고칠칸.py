"""고칠 칸 목록 만들기(세계 읽기만, 쓰지 않음): python -I -X utf8 s8_고칠칸.py
→ 고칠칸.json: 칸마다 x,y,z,전(지금 정본 블록),후,이유. 사막 이음·가는 길은 '다시설계' 항목(끝점·참고 노선)으로."""
import sys, json
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; WS = HERE.parents[2]
sys.path.insert(0, str(WS/'Source'))
import b31_io as io
import b94_lib as L
PASS_W = ('air', 'short_grass', 'tall_grass', 'fern', 'leaf_litter', 'moss_carpet', 'poppy', 'dandelion', 'bush', 'large_fern')
cache = {}
def blk(x, y, z):
    k = (x//16, z//16)
    if k not in cache: cache[k] = L.read_box(x//16*16, z//16*16, x//16*16+15, z//16*16+15)
    V, (X0, Z0) = cache[k]
    return io.REG.keys[V[y+64, z-Z0, x-X0]].replace('minecraft:', '')
def surf(x, z, ylo, yhi):
    """위에서 내려와 처음 만나는 걸을 수 있는 블록(풀·덮개 건너뜀) y, 이름"""
    for y in range(yhi, ylo-1, -1):
        n = blk(x, y, z)
        if n.split('[')[0] not in PASS_W and not n.endswith('_leaves'): return y, n
    return None, None
def h_of(y, n): return y+(0.5 if ('_slab' in n and 'type=bottom' in n) else 1.0)
fix = []
def add(x, y, z, after, why, vil):
    fix.append(dict(마을=vil, x=x, y=y, z=z, 전=blk(x, y, z), 후=after, 이유=why))
def clear_above(x, y, z, vil, why):
    for dy in (0, 1):
        n = blk(x, y+dy, z)
        if n.split('[')[0] in PASS_W and n != 'air': add(x, y+dy, z, 'air', why+' — 위 풀 걷음', vil)
SL = {'로비': 'cobblestone_slab[type=bottom,waterlogged=false]', '엘프': 'mossy_cobblestone_slab[type=bottom,waterlogged=false]'}
FULL = {'로비': 'cobblestone', '엘프': 'mossy_cobblestone'}
def ease(vil, hi, lo, why, hh=None, hl=None):
    """hi(x,z) 길 윗면이 lo(x,z)보다 1.5·2칸 높음 → lo 칸을 올려 1칸 안으로"""
    (xh, zh), (xl, zl) = hi, lo
    yh, nh = surf(xh, zh, int(hh)-3, int(hh)); yl, nl = surf(xl, zl, int(hl)-3, int(hl))
    d = h_of(yh, nh)-h_of(yl, nl)
    if d <= 1.01: return
    if '_slab' in nl:          # 반블록 → 온블록, 2칸이면 그 위 반블록
        add(xl, yl, zl, FULL[vil], why+f' (높이차 {d:.1f} → {d-0.5:.1f})', vil)
        if d-0.5 > 1.01: clear_above(xl, yl+1, zl, vil, why); add(xl, yl+1, zl, SL[vil], why+' (위에 반블록)', vil)
    else:
        if d <= 1.51: clear_above(xl, yl+1, zl, vil, why); add(xl, yl+1, zl, SL[vil], why+f' (높이차 {d:.1f} → 1.0, 낮은 칸 위 반블록)', vil)
        else: clear_above(xl, yl+1, zl, vil, why); add(xl, yl+1, zl, FULL[vil], why+f' (높이차 {d:.1f} → 1.0, 낮은 칸 위 한 칸)', vil)
# A. 로비·엘프: 길 위 1.5·2칸 턱(옛 흙길부터 있던 것 13 + 엘프 1)
for vil in ('로비', '엘프'):
    O = json.load(open(HERE/f's2_{vil}.json', encoding='utf8'))
    for x1, z1, x2, z2, h1, h2 in O['2칸이상보기']:
        hi, lo, hh, hl = ((x1, z1), (x2, z2), h1, h2) if h1 > h2 else ((x2, z2), (x1, z1), h2, h1)
        ease(vil, hi, lo, '옛 흙길에서 이어진 1.5·2칸 턱(걸어 못 오름)', hh, hl)
# B. 로비 새 가지 이음매(대각으로만 닿고 1.5칸) — 사이 풀 칸을 길로 + 반블록
for (xm, zm), why, hg in (((3096, 3114), 'ㅗ자 큰 식당 가지 길 이음매 1.5칸', 175), ((3275, 3154), '탑 본채 가지 길 이음매 1.5칸', 176)):
    y, n = surf(xm, zm, hg-4, hg)
    add(xm, y, zm, 'cobblestone', why+' — 사이 풀 칸을 길로', '로비'); clear_above(xm, y+1, zm, '로비', why)
    add(xm, y+1, zm, SL['로비'], why+' — 반블록으로 계단', '로비')
# C. 로비 뜬 길 칸 4 — 밑 흙 채움
for x, y, z in ((2992, 171, 3182), (3110, 172, 3265), (3111, 173, 3266), (3108, 171, 3271)):
    if blk(x, y-1, z) in ('air', 'cave_air'): add(x, y-1, z, 'dirt', '길 칸 밑이 빈칸(옛 흙길부터) — 흙 채움', '로비')
# D. 바람 다리 머리·하늘 제단: 문→모임 걸음이 길 밖으로 걷는 칸(s6 GAP)을 자갈로
D6 = np.load(HERE/'s6_바람.npz'); D2 = np.load(HERE/'s2_바람.npz'); X0, Z0 = int(D2['X0']), int(D2['Z0'])
from scipy import ndimage as nd
# 집마다 가장 나은 문의 걸음에서 길 밖 구간(s6 '가장나은')만
S6 = json.load(open(HERE/'s6_바람.json', encoding='utf8'))
sel = np.zeros(D6['GAP'].shape, bool)
for k_, v_ in S6['집'].items():
    b_ = v_['가장나은']
    if not b_ or not b_['가장긴길밖']: continue
    (xa, _, za), (xb, _, zb) = b_['길밖자리'], b_['길밖끝']
    sel[min(za, zb)-Z0:max(za, zb)+1-Z0, min(xa, xb)-X0:max(xa, xb)+1-X0] = True
zz, xx = np.nonzero(D6['GAP'] & sel)
for zi, xi in zip(zz, xx):
    x, z = int(xi+X0), int(zi+Z0)
    hg = int(np.ceil(D2['SURF'][zi, xi]))
    y, n = surf(x, z, hg-3, hg)
    if y is None: continue
    if n.split('[')[0] in ('grass_block', 'coarse_dirt', 'dirt', 'podzol'):
        below = blk(x, y-1, z)
        why = '하늘 제단 앞 길 끊김' if (4440 <= x <= 4470 and 1850 <= z <= 1870) else '길이 다리 끝판에 1–2칸 못 미침'
        add(x, y, z, 'gravel' if below not in ('air', 'cave_air') else 'cobblestone', why+' — 길 재질로', '바람')
        clear_above(x, y+1, z, '바람', why)
# F. 설치 건물 안 인공 블록을 바꾼 칸 → 되돌림(바람 모임 마당 조약돌 테, 로비 풍차 이끼 조약돌)
REC = []
for line in open(WS/'Editing/15-1/설치기록_목록.txt', encoding='utf8'):
    t = line.split()
    if len(t) >= 8: REC.append((int(t[0]), ' '.join(t[1:-7]), [int(v) for v in t[-6:]]))
for vil, art in (('바람', ('cobblestone',)), ('로비', ('mossy_cobblestone',))):
    d = np.load(HERE/f'차이_{vil}.npz'); A = d['A']; N = [str(k).replace('minecraft:', '') for k in d['names']]
    for x, y, z, b, a in A:
        if N[b].split('[')[0] not in art: continue
        r = [f'{i} {n}' for i, n, bb in REC if bb[0] <= x <= bb[2] and bb[1] <= z <= bb[3] and bb[4] <= y <= bb[5]]
        if r: add(int(x), int(y), int(z), N[b], f'설치 건물({r[0]}) 블록을 길 재질로 바꿈 — 되돌림', vil)
# E. 사막: 다시 설계(끝점·참고 노선)
D6s = np.load(HERE/'s6_사막.npz'); D2s = np.load(HERE/'s2_사막.npz'); X0s, Z0s = int(D2s['X0']), int(D2s['Z0'])
zz, xx = np.nonzero(D6s['GAP'])
redesign = [
    dict(마을='사막', 무엇='서쪽 길망(향신료 가게·여관·천 가게·오아시스 부두 쪽 607칸)이 사당 북쪽 빈터와 길로 이어지지 않음', 끝점=[[5157, 70, 3101], [5194, 69, 3112]],
         고칠방법='서쪽 길 끝(5157,3101)에서 바람탑 집 북쪽을 돌아 빈터 서쪽 가장자리(5194,3112)까지 폭 2–3 길(약 40칸), 굽이 두셋'),
    dict(마을='사막', 무엇='남쪽 가지(천 가게·안뜰 집, 5143–5200, 3138–3173)가 빈터와 이어지지 않음(문→빈터 걸음 중 37칸이 모래 위)', 끝점=[[5188, 69, 3173], [5205, 69, 3133]],
         고칠방법='안뜰 집 입구(5178–5190,3173)에서 사당 서쪽을 지나 빈터 남쪽(5205,3133)까지 폭 2 길'),
    dict(마을='사막', 무엇='마을 문 북쪽 17칸 비어 있음 — 문 밖 길(5262,3139–3178)이 마을 길망과 안 이어짐', 끝점=[[5262, 69, 3127], [5262, 70, 3110]],
         고칠방법='마을 문 북쪽(5262,3127)에서 동서 길(5262,3110)까지 폭 2 길'),
    dict(마을='사막', 무엇='1칸 폭 대각 사슬·1칸 곧은 줄(가는 칸 13%) — 5143,3138–3155 곧은 1칸, 5143,3155→5160,3168 대각 1칸, 5270,3079 둘레', 끝점=None,
         고칠방법='가는 칸 옆에 1칸 더해 폭 2(대각은 계단 모양이 아닌 2칸 띠로)'),
    dict(마을='바람', 무엇='1칸 폭 대각 사슬(가는 칸 17%) — 예 4580–4590,1862–1880 등', 끝점=None, 고칠방법='폭 2로 넓힘(설계 폭 2 기준)'),
]
ref = [[int(x+X0s), int(z+Z0s)] for z, x in zip(zz, xx)]
out = dict(설명='세계에 쓰지 않은 목록. 전 = 지금 정본 블록(검토 시점). 쓰기 전 칸마다 지금 블록 = 전인지 다시 확인.', 칸수=len(fix), 칸=fix, 다시설계=redesign, 사막참고노선_길밖칸=ref)
json.dump(out, open(HERE/'고칠칸.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
import collections
print(len(fix), collections.Counter((f['마을'], f['이유'].split(' —')[0].split(' (')[0]) for f in fix))
