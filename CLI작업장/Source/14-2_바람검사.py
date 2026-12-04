"""14-2 바람 건물 다시 놓기 검사(읽기만): 세계를 다시 읽어 설치 기록(s17) 건물마다
 - 설계와 다른 칸(새 설계도 블록 칸 중 세계가 다른 것)
 - 옛 건물 남은 칸(옛 설계도 블록이 옛 자리에 그대로 남고 새 건물 칸이 아닌 것)
 - 뜬 덩어리(건물 상자+4칸 안 고체 블록을 면 이음으로 묶어 상자 밖·땅 아래로 안 이어진 덩어리)
 - 둘레 절벽(발자국 둘레 1–4칸 땅이 발 높이보다 6칸 넘게 높거나 낮은 열)
 + 위에서 본 전후 그림(Preview/14-2/바람_위에서_전후.png)
실행: python -I Source/14-2_바람검사.py [base=리전폴더] [aw=세계폴더] [before=비교 리전폴더]"""
import sys, os, gzip, json, struct
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
import b31_io as io, b94_lib as L
ARG = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a)
BASE = Path(ARG['base']) if 'base' in ARG else L.AR
AW = Path(ARG['aw']) if 'aw' in ARG else L.AW
BEFORE = Path(ARG['before']) if 'before' in ARG else None
src = (WS/'Source/14-2_바람다시놓기.py').read_text(encoding='utf8')
g = {'__file__': str(WS/'Source/14-2_바람다시놓기.py'), '__name__': 'chk'}
exec(compile(src[:src.index('# ---------------------------------------------------------------- 설치 기록')], 'h', 'exec'), g)
cells_of, OLD, SCH = g['cells_of'], g['OLD'], g['SCH']
_, root = io.parse(gzip.decompress((AW/'data/bt_place/command_storage.dat').read_bytes()))
LOG = root['data'][1]['contents'][1]['s'][1]['log'][1][1]
MENU = json.load(open(WS/'Editing/08-0_설치팩/목록.json', encoding='utf8')); N2STEM = {e['n']: e['stem'] for e in MENU}
gi = io.gint
# 옛 기준은 다시 놓기 계획 결과에서
P = json.load(open(WS/'QA/14-2/바람다시놓기_plan_작업본.json', encoding='utf8')) if 'base' in ARG else json.load(open(WS/'QA/14-2/바람다시놓기_write.json', encoding='utf8'))
OLDA = {b['기록']: tuple(b['옛기준']) for b in P['건물별']}
PLANT = ('air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'bush', 'snow', 'leaf_litter', 'wildflowers', 'firefly_bush', 'moss_carpet', 'dandelion', 'poppy',
         'cornflower', 'oxeye_daisy', 'azure_bluet', 'allium', 'pink_petals', 'water', 'vine', 'glow_lichen')
ALLNEW = set()
for e in LOG:
    if 's17' in e: ALLNEW |= {(x, y, z) for (x, y, z, v, a) in cells_of(SCH/f'{N2STEM[e["n"][1]]}.schem', (gi(e, 'x'), gi(e, 'y'), gi(e, 'z')), gi(e, 'r') % 4, gi(e, 'm')) if not a}
res = []; tot = dict(설계와다름=0, 옛남음=0, 빈칸막힘=0, 밑빔=0, 뜬덩어리=0, 뜬칸=0, 둘레절벽열=0)
for i, e in enumerate(LOG):
    if 's17' not in e: continue
    stem = N2STEM[e['n'][1]]; A = (gi(e, 'x'), gi(e, 'y'), gi(e, 'z')); r = gi(e, 'r') % 4; m = gi(e, 'm')
    new = cells_of(SCH/f'{stem}.schem', A, r, m)
    oa = OLDA[i]; old = cells_of(OLD/f'{stem}.schem', oa, r, m)
    xs = [c[0] for c in new + old]; zs = [c[2] for c in new + old]
    V, (vx, vz) = L.read_box(min(xs) - 8, min(zs) - 8, max(xs) + 8, max(zs) + 8, base=BASE)
    nm = io.REG.names
    gv = lambda x, y, z: V[y + 64, z - vz, x - vx]
    newpos = {(x, y, z) for (x, y, z, v, a) in new if not a}
    AIRID = {i for i, n in enumerate(nm) if n in ('air', 'cave_air')}
    airbad = [(x, y, z, nm[gv(x, y, z)]) for (x, y, z, v, a) in new if a and y >= A[1] and gv(x, y, z) not in AIRID]
    colmax = {}
    for (x, y, z, v, a) in new:
        if not a and y >= A[1]: colmax[(x, z)] = max(colmax.get((x, z), -999), y)
    diff = [(x, y, z, nm[v], nm[gv(x, y, z)]) for (x, y, z, v, a) in new if not a and gv(x, y, z) != v]
    left = [(x, y, z, nm[v]) for (x, y, z, v, a) in old if not a and (x, y, z) not in ALLNEW and nm[gv(x, y, z)] == nm[v] and nm[v] not in ('dirt', 'grass_block', 'coarse_dirt', 'stone', 'gravel', 'rooted_dirt')]
    # 밑 빈 곳: 땅에 닿게 설계된 열(가장 낮은 블록 ≤ 발)의 바로 밑이 빈칸
    lo = {}
    for (x, y, z, v, a) in new:
        if not a: lo[(x, z)] = min(lo.get((x, z), 999), y)
    under = [(x, l - 1, z) for (x, z), l in lo.items() if l <= A[1] and stem != 'bt_maya_glider' and nm[gv(x, l - 1, z)] in ('air', 'cave_air', 'water', 'short_grass', 'snow')]
    # 뜬 덩어리: 건물 상자 +4 안
    bx0, bx1 = min(c[0] for c in new) - 4, max(c[0] for c in new) + 4; bz0, bz1 = min(c[2] for c in new) - 4, max(c[2] for c in new) + 4
    y0 = A[1] - 6; y1 = max(c[1] for c in new) + 3
    sub = V[y0 + 64:y1 + 65, bz0 - vz:bz1 - vz + 1, bx0 - vx:bx1 - vx + 1]
    solid = np.array([n not in PLANT and not n.endswith(('_leaves',)) for n in nm])[sub]
    lab, n = nd.label(solid, nd.generate_binary_structure(3, 1))
    edge = set(np.unique(lab[0])) | set(np.unique(lab[:, 0])) | set(np.unique(lab[:, -1])) | set(np.unique(lab[:, :, 0])) | set(np.unique(lab[:, :, -1]))
    fl = [c for c in range(1, n + 1) if c not in edge]
    flc = int(sum((lab == c).sum() for c in fl))
    flex = [tuple(int(v) for v in (np.argwhere(lab == c)[0] + [y0, bz0, bx0])) for c in fl[:3]]
    # 둘레 절벽
    FP = np.zeros(V.shape[1:], bool)
    for (x, z) in colmax: FP[z - vz, x - vx] = True
    dist = nd.distance_transform_edt(~FP)
    solid2 = np.array([n not in PLANT and not n.endswith(('_leaves', '_log')) for n in nm])[V]
    top = (383 - np.argmax(solid2[::-1], 0)) - 64
    ring = (dist > 0) & (dist <= 4.5)
    cliff = int((ring & (np.abs(top - (A[1] - 1)) > 6)).sum())
    rr = dict(기록=i, 이름=e['label'][1], 설계도=stem, 기준=A, 옛기준=oa, 설계와다름=len(diff), 다름예=diff[:3], 옛남음=len(left), 옛남음예=left[:3], 빈칸막힘=len(airbad), 빈칸막힘예=airbad[:4], 밑빔=len(under), 밑빔예=under[:3], 뜬덩어리=len(fl), 뜬칸=flc, 뜬예=flex,
              둘레절벽열=cliff, tp=f'/tp @s {A[0]} {A[1] + 1} {A[2] + 3}')
    res.append(rr)
    for k in tot: tot[k] += rr[k]
    print(json.dumps(rr, ensure_ascii=False, default=str)[:300], flush=True)
out = WS/f'QA/14-2/바람검사{"_작업본" if "base" in ARG else ""}.json'
json.dump(dict(합계=tot, 건물별=res), open(out, 'w', encoding='utf8'), ensure_ascii=False, indent=1, default=str)
print('합계', tot)
# ---------------------------------------------------------------- 위에서 본 전후 그림
if BEFORE:
    X0, Z0, X1, Z1 = 4400, 1330, 5600, 2290
    def topimg(base):
        img = np.zeros((Z1 - Z0 + 1, X1 - X0 + 1, 3), np.uint8)
        import importlib.util as _iu
        _sp = _iu.spec_from_file_location('g9', WS/'Source/09-2_그림.py'); sl = _iu.module_from_spec(_sp); _sp.loader.exec_module(sl)
        for tz in range(Z0, Z1 + 1, 256):
            for tx in range(X0, X1 + 1, 256):
                V, (vx, vz) = L.read_box(tx, tz, min(tx + 255, X1), min(tz + 255, Z1), base=base)
                nm = io.REG.names
                nonair = np.array([n not in ('air', 'cave_air') for n in nm])[V]
                t = 383 - np.argmax(nonair[::-1], 0)
                tb = np.take_along_axis(V, t[None], 0)[0]
                cols = np.array([sl.color(n) for n in nm], np.float32)
                c = cols[tb] * np.clip(0.55 + (t - 64 - 200) / 90, 0.4, 1.25)[..., None]
                a0, b0 = tz - Z0, tx - X0; h, w = min(256, Z1 + 1 - tz), min(256, X1 + 1 - tx)
                img[a0:a0 + h, b0:b0 + w] = np.clip(c[tz - vz:tz - vz + h, tx - vx:tx - vx + w], 0, 255)
        return Image.fromarray(img)
    sys.path.insert(0, str(WS.parent/'review/claude/07-1_경유구조물'))
    a, b = topimg(BEFORE), topimg(BASE)
    cv = Image.new('RGB', (a.width * 2 + 10, a.height + 40), (255, 255, 255)); cv.paste(a, (0, 40)); cv.paste(b, (a.width + 10, 40))
    d = ImageDraw.Draw(cv); ft = ImageFont.truetype('malgun.ttf', 20)
    d.text((8, 8), '왼쪽: 지금 정본 / 오른쪽: 바람 건물 1.7배·똬리 뱀 석상 (위 = 북, X4400–5600 Z1330–2290, 1칸 = 1화소)', fill=(0, 0, 0), font=ft)
    for rr in res:
        x, _, z = rr['기준']
        d.text((a.width + 10 + x - X0 + 3, 40 + z - Z0 - 8), str(rr['기록']), fill=(255, 0, 0), font=ImageFont.truetype('malgun.ttf', 12))
    (WS/'Preview/14-2').mkdir(parents=True, exist_ok=True)
    cv.save(WS/'Preview/14-2/바람_위에서_전후.png')
    print('그림 저장')
