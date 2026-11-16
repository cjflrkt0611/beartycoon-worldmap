"""나무별 npz로 크기·재료·모양을 재고, 옆모습·위모습 카드 그림을 만든다. 디자인 월드는 건드리지 않는다."""
import os, glob, json, re, csv, collections, numpy as np
from PIL import Image, ImageDraw, ImageFont
OUT = os.path.dirname(os.path.abspath(__file__)); os.makedirs(os.path.join(OUT, '카드'), exist_ok=True)
FONT = ImageFont.truetype(r"C:\Windows\Fonts\malgun.ttf", 14); FONTB = ImageFont.truetype(r"C:\Windows\Fonts\malgunbd.ttf", 16)
WOOD = ('oak', 'spruce', 'birch', 'jungle', 'acacia', 'dark_oak', 'mangrove', 'cherry', 'pale_oak', 'crimson', 'warped')
KO = dict(oak='참나무', spruce='가문비', birch='자작', jungle='정글', acacia='아카시아', dark_oak='짙은참나무', mangrove='맹그로브', cherry='벚', pale_oak='창백한참나무')
COL = {'oak_wood': (110, 86, 52), 'oak_log': (110, 86, 52), 'spruce_wood': (62, 42, 20), 'spruce_log': (62, 42, 20), 'birch_wood': (220, 216, 205), 'birch_log': (220, 216, 205),
       'jungle_wood': (90, 72, 30), 'jungle_log': (90, 72, 30), 'acacia_wood': (105, 98, 90), 'acacia_log': (105, 98, 90), 'dark_oak_wood': (62, 46, 26), 'dark_oak_log': (62, 46, 26),
       'oak_leaves': (72, 150, 45), 'spruce_leaves': (45, 95, 60), 'birch_leaves': (120, 160, 70), 'jungle_leaves': (55, 165, 35), 'acacia_leaves': (110, 150, 40),
       'dark_oak_leaves': (45, 110, 30), 'pink_wool': (240, 150, 180), 'magenta_terracotta': (150, 88, 108), 'orange_terracotta': (160, 83, 37), 'pink_terracotta': (160, 77, 78),
       'white_terracotta': (210, 178, 161), 'gray_terracotta': (57, 42, 35), 'cut_red_sandstone': (190, 100, 35), 'red_sandstone_slab': (190, 100, 35), 'acacia_slab': (168, 90, 50),
       'melon': (110, 145, 30), 'pumpkin': (200, 120, 25), 'carved_pumpkin': (200, 120, 25), 'glowstone': (250, 220, 120), 'cocoa': (150, 90, 40), 'cobweb': (230, 230, 230)}
GLASS = dict(black=(30, 30, 30), pink=(240, 160, 190), lime=(130, 200, 40), red=(170, 40, 40), cyan=(30, 140, 150), blue=(50, 60, 170), purple=(120, 50, 170),
             light_gray=(160, 160, 160), green=(80, 110, 30), magenta=(190, 70, 180), yellow=(230, 210, 50))
NONCROWN = ('fence', 'planks', 'stairs', 'slab', 'cocoa', 'cobweb', 'sandstone')


def color(n):
    if n in COL: return COL[n]
    if 'stained_glass' in n:
        return GLASS.get(n.replace('_stained_glass_pane', '').replace('_stained_glass', ''), (180, 180, 220))
    if 'fence' in n or 'planks' in n or 'stairs' in n or 'slab' in n:
        for w in sorted(WOOD, key=len, reverse=True):
            if n.startswith(w): return tuple(min(255, int(c * 1.15)) for c in COL.get(w + '_wood', (120, 90, 60)))
        return (70, 30, 35)
    if 'wool' in n: return dict(green=(85, 110, 28), white=(235, 235, 235), brown=(115, 72, 40)).get(n.split('_')[0], (200, 200, 200))
    return (128, 128, 128)


def kind(n):
    if 'leaves' in n: return 'leaf'
    if n.endswith('_log') or n.endswith('_wood'): return 'log'
    return 'etc'


def fam(dct):
    if not dct: return ''
    k = max(dct, key=dct.get)
    for w in sorted(WOOD, key=len, reverse=True):
        if k.startswith(w): return w
    return k


def special_name(k):
    if k.endswith('_wool'): return k[:-5] + '(양털)'
    if k.endswith('_terracotta'): return k[:-11] + '(테라코타)'
    if 'stained_glass' in k: return k.replace('_stained_glass_pane', '').replace('_stained_glass', '') + '(유리)'
    return k


rows = []
meta = {m['번호']: m for m in json.load(open(os.path.join(OUT, '나무자리.json'), encoding='utf-8'))}
for f in sorted(glob.glob(os.path.join(OUT, '나무', 't*.npz'))):
    num = os.path.basename(f)[:-4]; d = np.load(f)
    pal = [re.sub(r'\[.*', '', str(k)).split(':')[-1] for k in d['pal']]
    v = d['v'][75:].astype(np.int32)   # Y11부터 위
    air = np.array([p in ('air', 'cave_air') or p.endswith('_sign') for p in pal])   # 표지판은 빼고 봄
    solid = ~air[v]
    H = int(np.nonzero(solid.any((1, 2)))[0].max()) + 1
    v = v[:H]; solid = solid[:H]
    cnt = collections.Counter()
    for i, c in enumerate(np.bincount(v.ravel(), minlength=len(pal))):
        if c and not air[i]: cnt[pal[i]] += int(c)
    logs = {k: c for k, c in cnt.items() if kind(k) == 'log'}
    leaves = {k: c for k, c in cnt.items() if kind(k) == 'leaf'}
    etc = {k: c for k, c in cnt.items() if kind(k) == 'etc'}
    nlog, nleaf = sum(logs.values()), sum(leaves.values())
    wf, lf = fam(logs), fam(leaves)
    deco = {k: c for k, c in etc.items() if not any(s in k for s in NONCROWN)}   # 잎 노릇 하는 블록(분홍 양털 등)
    crownN = nleaf + sum(deco.values())
    Lm = np.isin(v, [i for i, p in enumerate(pal) if kind(p) == 'leaf' or p in deco])
    Wm = np.isin(v, [i for i, p in enumerate(pal) if kind(p) == 'log'])
    base_n = int(Wm[0].sum())
    if Lm.any():
        ly = np.nonzero(Lm.any((1, 2)))[0]; c0, c1 = int(ly.min()), int(ly.max())
        zz, xx = np.nonzero(Lm.any(0)); dX, dZ = int(np.ptp(xx) + 1), int(np.ptp(zz) + 1)
        wid = []
        for y in range(c0, c1 + 1):
            if Lm[y].any():
                a = np.nonzero(Lm[y].any(0))[0]; b = np.nonzero(Lm[y].any(1))[0]; wid.append((np.ptp(a) + np.ptp(b) + 2) / 2)
            else: wid.append(0)
        wid = np.array(wid); ch = c1 - c0 + 1
        peak = float((np.argmax(wid) + .5) / ch); topw = float(wid[int(ch * .8):].mean() / wid.max()) if ch >= 3 else 1.0
    else:
        c0 = 0; dX = dZ = 0; ch = 0; peak = 0; topw = 0
    D = max(dX, dZ)
    size = '덤불' if H <= 4 else ('소' if H <= 8 else ('중' if H <= 15 else ('대' if H <= 25 else ('거대' if H <= 40 else '초대형'))))
    leafy = crownN / max(1, crownN + nlog)
    if crownN == 0: shape = '잎 없음(고사목)'
    elif leafy < 0.2: shape = '앙상함(가지 위주)'
    elif H <= 4: shape = '덤불'
    elif peak < 0.5 and topw < 0.5 and ch >= 5 and D / max(1, ch) <= 1.0: shape = '원뿔형'
    elif D / max(1, ch) < 0.75: shape = '기둥형'
    elif D / max(1, ch) > 1.9 or (peak > 0.55 and D / max(1, ch) > 1.4): shape = '우산형(넓게 퍼짐)'
    else: shape = '둥근형'
    if shape == '원뿔형' and lf != 'spruce': shape = '좁고 높은형'   # 가문비 잎이 아니면 원뿔보다 막대·기둥 모양
    trunk = '가는 줄기(1칸)' if base_n <= 2 else ('2×2 줄기' if base_n <= 6 else ('굵은 줄기' if base_n <= 20 else '아주 굵음·뿌리 퍼짐'))
    special = '·'.join(sorted(special_name(k) for k in deco))
    # 계열: 사용자가 고를 때 쓰는 큰 묶음
    pinkN = sum(c for k, c in deco.items() if k.startswith('pink') or k.startswith('magenta'))
    otherN = sum(c for k, c in deco.items() if not (k.startswith('pink') or k.startswith('magenta')) and 'glass' not in k and k != 'glowstone')
    if crownN == 0 or leafy < 0.2: group = '고사목·가지 나무'
    elif pinkN > 0.3 * crownN: group = '분홍 꽃나무'
    elif otherN > 0.3 * crownN: group = '색 블록 나무(단풍·열매 등)'
    elif lf == 'spruce': group = '침엽수(가문비 잎)'
    elif lf == 'birch': group = '자작 잎 나무'
    elif lf == 'jungle': group = '정글 잎 나무'
    elif lf in ('dark_oak', 'acacia'): group = '짙은참나무·아카시아 잎 나무'
    else: group = '참나무 잎 나무'
    tag = '색유리·발광석 장식' if any('glass' in k or k == 'glowstone' for k in deco) else ''
    m = meta[num]
    rows.append(dict(번호=num, 계열=group, 크기=size, 모양=shape, 줄기종류=KO.get(wf, wf), 잎종류=KO.get(lf, lf), 줄기굵기=trunk, 높이=H, 수관폭=D,
                     수관시작높이=(c0 + 1) if crownN else '', 잎비율=round(leafy, 2), 줄기칸=nlog, 잎칸=nleaf, 특수블록=special, 장식=tag,
                     그밖블록='·'.join(f'{k} {c}' for k, c in sorted(etc.items(), key=lambda t: -t[1])),
                     디자인월드_tp=f"/tp {m['표지판'][0] - 6} 12 {m['표지판'][2] + 4}", 메모=m['메모'], _peak=round(peak, 2), _topw=round(topw, 2)))
    # 카드: 옆모습(남쪽에서 봄) + 위모습
    Cp = np.array([color(p) for p in pal], np.uint8)
    s_ = solid[:, ::-1, :]; idx = np.argmax(s_, 1); has = s_.any(1)
    vv = np.take_along_axis(v[:, ::-1, :], idx[:, None, :], 1)[:, 0]
    side = (Cp[vv] * (1 - np.clip(idx / max(1, solid.shape[1]) * 0.6, 0, .6))[..., None]).astype(np.uint8); side[~has] = 255; side = side[::-1]
    t_ = solid[::-1]; idx = np.argmax(t_, 0); has = t_.any(0)
    vv = np.take_along_axis(v[::-1], idx[None], 0)[0]
    top = (Cp[vv] * (1 - np.clip(idx / max(1, H) * 0.6, 0, .6))[..., None]).astype(np.uint8); top[~has] = 255
    s = max(2, min(8, 220 // max(H, side.shape[1], top.shape[0])))
    A = Image.fromarray(side).resize((side.shape[1] * s, side.shape[0] * s), Image.NEAREST)
    Bm = Image.fromarray(top).resize((top.shape[1] * s, top.shape[0] * s), Image.NEAREST)
    hh = max(A.height, Bm.height)
    card = Image.new('RGB', (max(A.width + Bm.width + 30, 300), hh + 52), (255, 255, 255))
    card.paste(A, (10, 44 + hh - A.height)); card.paste(Bm, (A.width + 20, 44))
    dr = ImageDraw.Draw(card); r = rows[-1]
    dr.text((8, 2), f"{num}  {r['계열']} · {r['크기']} · {r['모양']}", fill=(0, 0, 0), font=FONTB)
    dr.text((8, 22), f"높이 {H} · 폭 {D} · {r['줄기종류']}/{r['잎종류'] or special or '-'} · {r['줄기굵기']}", fill=(60, 60, 60), font=FONT)
    card.save(os.path.join(OUT, '카드', f'{num}.png'))
keys = list(rows[0])
with open(os.path.join(OUT, '나무분류.csv'), 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.DictWriter(fh, keys); w.writeheader(); w.writerows(rows)
json.dump(rows, open(os.path.join(OUT, '나무분류.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
for k in ('계열', '크기', '모양', '줄기종류', '잎종류', '줄기굵기', '특수블록'):
    print(k, collections.Counter(r[k] for r in rows).most_common())
