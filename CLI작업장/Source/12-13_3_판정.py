"""12-13 3단계: 목록을 다듬고(평탄 속 구멍 구분, 원본 W07 과 대조), 전체 분포 그림과 유형별 상위 8곳 그림을 그린다(읽기만).
쓰기: python -I -X utf8 12-13_3_판정.py [stat] [map] [fig]"""
import sys, importlib.util, pathlib, json, csv, collections
spec = importlib.util.spec_from_file_location('c13', str(pathlib.Path(__file__).with_name('12-13_공통.py'))); C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
spec2 = importlib.util.spec_from_file_location('f13', str(pathlib.Path(__file__).with_name('12-13_2_찾기.py'))); F = importlib.util.module_from_spec(spec2); spec2.loader.exec_module(F)
import numpy as np
from scipy import ndimage as ndi
from PIL import Image, ImageDraw, ImageFont
FONT = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 12)
_ot = ImageDraw.ImageDraw.text
def _text(self, xy, text, fill=None, font=None, **k): return _ot(self, xy, text, fill=fill, font=font or FONT, **k)
ImageDraw.ImageDraw.text = _text
ED, PV = C.ED, C.PV; N = 6000
def P(*a): print(*a, flush=True)
def rd(name):
    with open(ED/f'목록_{name}.csv', encoding='utf-8-sig') as f: r = list(csv.reader(f))
    return r[0], r[1:]
def wr(name, hdr, rows):
    with open(ED/f'목록_{name}.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f); w.writerow(hdr); w.writerows(rows)
args = sys.argv[1:] or ['stat', 'map', 'fig']
M = F.mosaic('canon'); H, Hs, fluidcol, valid, excl, I = F.prep(M); nm = M['names']
O = np.load(ED/'전체지도_orig.npz'); Ho = O['hg'].astype(np.int16)-64; Hso = np.where(O['hf'] > O['hg'], O['hf'].astype(np.int16)-64, Ho); onm = O['names']
chgH = (Hso != Hs) & valid; otop = onm[O['top']] if False else None
def rim(x, z):
    """구멍 옆 설 자리: 둘레 5×5 에서 가장 높은(유체 아닌) 칸"""
    best = None
    for dz in range(-2, 3):
        for dx in range(-2, 3):
            zz, xx = z+dz, x+dx
            if 0 <= zz < N and 0 <= xx < N and not fluidcol[zz, xx] and (dz or dx):
                h = int(H[zz, xx])
                if best is None or h > best[0]: best = (h, xx, zz)
    return (best[1], best[0]+1, best[2]) if best else (x, int(H[z, x])+1, z)
if 'stat' in args:
    R = np.load(ED/'잔차_AB.npz'); Ro = np.load(ED/'잔차_AB_원본.npz')
    big = np.int16(400); Hc = np.where(valid, Hs, big); clo = ndi.grey_closing(Hc, size=(3, 3)); rough = (ndi.maximum_filter(clo, 5)-ndi.minimum_filter(clo, 5)).astype(np.int16)
    opn = ndi.grey_opening(np.where(valid, H, np.int16(-100)), size=(3, 3)); roughB = (ndi.maximum_filter(opn, 5)-ndi.minimum_filter(opn, 5)).astype(np.int16)
    summ = {}
    for key, name, RR, RRo, rg in (('A', 'A_구멍', R['RA'], Ro['RA'], rough), ('B', 'B_돌출', R['RB'], Ro['RB'], roughB)):
        hdr, rows = rd(name); out = []; cnt = collections.Counter(); zc = collections.Counter(); oc = collections.Counter()
        for r in rows:
            x, z = int(r[0]), int(r[2]); d = int(r[4]); flag = r[6]
            ctx = '평탄 속' if rg[z, x] <= 1 else ('완만' if rg[z, x] <= 3 else '거친 비탈')
            same = (Hso[z, x] == Hs[z, x]) and RRo[z, x] >= 1
            org = '원본에도 있음' if same else ('높이 바뀐 자리' if chgH[max(0, z-1):z+2, max(0, x-1):x+2].any() else '재질만 바뀜/기타')
            rx, ry, rz = rim(x, z) if key == 'A' else (x, int(r[1]), z)
            out.append(r[:9]+[ctx, org, rx, ry, rz])
            if not flag: cnt[(r[5], ctx)] += 1; oc[(r[5], org)] += 1
            if not flag and (d >= 2 or ctx == '평탄 속'): zc[r[8]] += 1
        wr(name, hdr[:9]+['둘레', '원본대조', '설자리x', '설자리y', '설자리z'], out)
        summ[key] = dict(total=len(rows), unflag=sum(1 for r in rows if not r[6]), cls_ctx={f'{a}|{b}': v for (a, b), v in cnt.items()}, zone=dict(zc.most_common()), orig={f'{a}|{b}': v for (a, b), v in oc.items()})
        P(key, '전체', len(rows), '표시 없는 것', summ[key]['unflag']); P('  분류×둘레', sorted(cnt.items())); P('  분류×원본대조', sorted(oc.items())); P('  지역별(깊이·높이 2↑ 또는 평탄 속)', zc.most_common())
    # 원본 대비 전체: 원본의 구멍·돌출 수
    for key, name in (('A', 'A_구멍_원본'), ('B', 'B_돌출_원본')):
        hdr, rows = rd(name); c = collections.Counter(r[5] for r in rows if not r[6]); summ[key+'_orig'] = dict(c); P(key, '원본 W07 의 표시 없는 것', sorted(c.items()), '합', sum(c.values()))
    P('원본과 지면(유체면) 높이가 다른 열', int(chgH.sum()))
    json.dump(summ, open(ED/'요약_AB.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    np.save(ED/'높이바뀐열.npy', chgH)
def base_img(scale=4):
    h = Hs[:N, :N].astype(np.float32); t = M['top'][:N, :N]; CT = np.array([C.color_of(str(n)) for n in nm], np.float32); im = CT[t]
    im[fluidcol[:N, :N]] = (52, 86, 190); lav = np.isin(M['sf'][:N, :N], I('lava')); im[lav] = (240, 110, 20)
    sh = np.clip(1+0.06*(h-np.roll(h, 1, 0))+0.04*(h-np.roll(h, 1, 1)), .6, 1.3)[..., None]; im = np.clip(im*sh, 0, 255)
    im = im.reshape(N//scale, scale, N//scale, scale, 3).mean((1, 3)); return im
if 'map' in args:
    sc = 4; im = base_img(sc); im = (im*0.55+255*0.45*0.35+40).clip(0, 255).astype(np.uint8)  # 바탕은 흐리게
    img = Image.fromarray(im).convert('RGB'); d = ImageDraw.Draw(img)
    def dots(rows, col, r=1, filt=None, lim=None):
        k = 0
        for row in rows:
            if filt and not filt(row): continue
            x, z = int(row[0])//sc, int(row[2])//sc
            if r <= 0: img.putpixel((min(x, N//sc-1), min(z, N//sc-1)), col)
            else: d.ellipse((x-r, z-r, x+r, z+r), outline=col, fill=col if r <= 2 else None)
            k += 1
            if lim and k >= lim: break
        return k
    cnt = {}
    _, A = rd('A_구멍'); _, B = rd('B_돌출'); _, Cc = rd('C_그릇'); _, D2 = rd('D2_재질판'); _, D3 = rd('D3_풀사이노출')
    cnt['A 깊이1 평탄 속(주황 점)'] = dots(A, (255, 150, 0), 0, lambda r: not r[6] and r[5] == '깊이1' and r[9] == '평탄 속')
    cnt['B 높이1 평탄 속(하늘색 점)'] = dots(B, (0, 200, 255), 0, lambda r: not r[6] and r[5] == '높이1' and r[9] == '평탄 속')
    cnt['D3 풀 사이 흙·돌 노출(노란 점)'] = dots(D3, (255, 255, 0), 0)
    cnt['A 깊이2 이상(빨강)'] = dots(A, (255, 0, 0), 1, lambda r: not r[6] and r[5] != '깊이1')
    cnt['B 높이2 이상(파랑)'] = dots(B, (0, 60, 255), 1, lambda r: not r[6] and r[5] != '높이1')
    cnt['C 그릇 점수 60↑(자주 원)'] = dots(Cc, (255, 0, 255), 4, lambda r: float(r[5]) >= 60)
    cnt['D2 재질 원·사각 판(흰 원)'] = dots(D2, (255, 255, 255), 5)
    for name, col in (('E1_뜬모래자갈', (0, 255, 0)), ('E3_끊긴유체벽', (0, 255, 200)), ('E6_뜬덩어리', (160, 255, 0)), ('E7_껍질밑빈칸', (200, 160, 255)), ('E4_받침없는덮개', (255, 200, 200))):
        _, E = rd(name); cnt[name+' (세모)'] = len(E)
        for row in E:
            x, z = int(row[0])//sc, int(row[2])//sc; d.polygon([(x, z-3), (x-3, z+3), (x+3, z+3)], outline=col)
    y = 6
    for k, v in cnt.items(): d.rectangle((6, y, 330, y+14), fill=(0, 0, 0)); d.text((9, y+1), f'{k}: {v}', fill=(255, 255, 255)); y += 15
    for n_, (x, z) in F.SEEDS.items(): d.text((x//sc-20, z//sc), n_, fill=(255, 255, 255))
    img.save(PV/'전체_오류분포.png'); P('전체 그림', cnt)
def panel(x, z, title, eye_off=(11, 9, 13)):
    """위에서 본 높이 그림(48×48) + 비스듬히 본 그림"""
    r = 24; x0, x1, z0, z1 = max(0, x-r), min(N, x+r), max(0, z-r), min(N, z+r); h = Hs[z0:z1, x0:x1].astype(np.float32); t = M['top'][z0:z1, x0:x1]
    CT = np.array([C.color_of(str(n)) for n in nm], np.float32); im = CT[t]; im[fluidcol[z0:z1, x0:x1]] = (52, 86, 190)
    lo, hi = h.min(), h.max(); g = ((h-lo)/max(1, hi-lo))[..., None]; im = im*(0.55+0.6*g); im = np.clip(im, 0, 255).astype(np.uint8)
    top = Image.fromarray(im).resize(((x1-x0)*6, (z1-z0)*6), Image.NEAREST).resize((300, 300), Image.NEAREST); dd = ImageDraw.Draw(top)
    cx = (x-x0+.5)*300/(x1-x0); cz = (z-z0+.5)*300/(z1-z0); dd.ellipse((cx-9, cz-9, cx+9, cz+9), outline=(255, 0, 0))
    dd.rectangle((0, 0, 300, 12), fill=(0, 0, 0)); dd.text((2, 0), '위에서 Y%d–%d (밝을수록 높음)' % (lo, hi), fill=(255, 255, 255))
    bx0, bx1, bz0, bz1 = x-70, x+70, z-70, z+70; y0 = max(-60, int(Hs[max(0, z-40):z+40, max(0, x-40):x+40].min())-12); y1 = min(319, y0+110)
    V = C.load_box(C.REGDIR, bx0, bx1, bz0, bz1, y0, y1); gy = int(Hs[z, x]); col = V[:, z-bz0, x-bx0]
    ex, ey, ez = x+eye_off[0]+.5, max(gy+eye_off[1], int(Hs[min(N-1, z+eye_off[2]), min(N-1, x+eye_off[0])])+3)+.5, z+eye_off[2]+.5
    ei = C.eye_img(V, (bx0, y0, bz0), (ex, ey, ez), (x+.5, gy+0.5, z+.5), size=(480, 300), fov=60, maxd=90)
    o = Image.new('RGB', (786, 316), (255, 255, 255)); o.paste(top, (0, 16)); o.paste(ei, (306, 16)); d2 = ImageDraw.Draw(o); d2.text((2, 2), title, fill=(0, 0, 0)); return o
def sheet(name, items):
    ims = [panel(x, z, t) for x, z, t in items]
    if not ims: return
    cols = 2; rows = (len(ims)+1)//2; o = Image.new('RGB', (786*cols+6, 320*rows), (255, 255, 255))
    for i, im in enumerate(ims): o.paste(im, ((i % cols)*792, (i//cols)*320))
    o.save(PV/f'{name}.png'); P('그림', name, len(ims))
def spread(rows, key, n=8, mind=150):
    out = []
    for r in sorted(rows, key=key):
        x, z = int(r[0]), int(r[2])
        if all(np.hypot(x-a, z-b) > mind for a, b, _ in out): out.append((x, z, r))
        if len(out) >= n: break
    return out
if 'fig' in args:
    sel = {}
    _, A = rd('A_구멍'); a1 = [r for r in A if not r[6]]
    s = spread([r for r in a1 if int(r[4]) >= 4], lambda r: -int(r[4]), 3)+spread([r for r in a1 if r[5] == '깊이2-3' and r[9] == '평탄 속'], lambda r: -int(r[4]), 3)+spread([r for r in a1 if r[5] == '깊이1' and r[9] == '평탄 속' and r[10] != '원본에도 있음'], lambda r: -int(r[3]), 2)
    sel['A_구멍'] = [(x, z, 'A%d (%d,%s,%d) 깊이 %s %s %s / %s' % (i+1, x, r[1], z, r[4], r[3]+'칸', r[9], r[10])) for i, (x, z, r) in enumerate(s)]
    _, B = rd('B_돌출'); b1 = [r for r in B if not r[6]]
    s = spread([r for r in b1 if int(r[4]) >= 4], lambda r: -int(r[4]), 3)+spread([r for r in B if r[6] == '뜬 블록'], lambda r: -int(r[4]), 2)+spread([r for r in b1 if r[5] == '높이2-3' and r[9] == '평탄 속'], lambda r: -int(r[4]), 2)+spread([r for r in b1 if r[5] == '높이1' and r[9] == '평탄 속' and r[10] != '원본에도 있음'], lambda r: -int(r[3]), 1)
    sel['B_돌출'] = [(x, z, 'B%d (%d,%s,%d) 높이 %s %s %s %s / %s' % (i+1, x, r[1], z, r[4], r[3]+'칸', r[6], r[9], r[10])) for i, (x, z, r) in enumerate(s)]
    _, Cc = rd('C_그릇'); s = spread(Cc, lambda r: -float(r[5]), 8, 200)
    sel['C_그릇'] = [(int(r[14]), int(r[15]), 'C%d (%s,%s,%s) 점수 %s 넓이 %s 깊이 %s 둥글기 %s 주재질 %s %s' % (i+1, r[0], r[1], r[2], r[5], r[3], r[4], r[6], r[13], r[8])) for i, (x, z, r) in enumerate(s)]
    _, D2 = rd('D2_재질판'); _, D3 = rd('D3_풀사이노출')
    s = spread(D2, lambda r: -float(r[5]), 5, 60)+spread([r for r in D3 if r[6] == 'False'], lambda r: -int(r[3]), 3, 400)
    sel['D_재질판·노출'] = [(x, z, 'D%d (%d,%s,%d) %s %s칸 %s' % (i+1, x, r[1], z, r[8] if len(r) > 9 else r[4], r[3], r[4] if len(r) > 9 else '풀 사이 노출')) for i, (x, z, r) in enumerate(s)]
    E = []
    for name, n_ in (('E1_뜬모래자갈', 2), ('E3_끊긴유체벽', 2), ('E6_뜬덩어리', 2), ('E7_껍질밑빈칸', 1), ('E2_뜬유체', 1), ('E4_받침없는덮개', 1)):
        _, rows = rd(name); E += [(x, z, '%s (%d,%s,%d) %s칸' % (name, x, r[1], z, r[3])) for x, z, r in spread(rows, lambda r: -int(r[3]), n_, 200)]
    sel['E_그밖'] = E[:9]
    json.dump({k: [(x, z, t) for x, z, t in v] for k, v in sel.items()}, open(ED/'그림자리.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    for k, v in sel.items(): sheet(k, v)

if 'cstat' in args:
    chg = np.load(ED/'높이바뀐열.npy'); out = {}
    hdr, rows = rd('C_그릇'); c = collections.Counter(); z60 = collections.Counter()
    for r in rows:
        x, z = int(r[14]), int(r[15]); a = int(r[3]); rad = max(2, int((a/3.14)**.5)); f = chg[max(0, z-rad):z+rad+1, max(0, x-rad):x+rad+1].mean()
        k = '원본에도 있음' if f < 0.1 else ('원본과 높이 다름' if f > 0.6 else '일부 다름'); r[:] = r[:17]+[k]
        b = '70↑' if float(r[5]) >= 70 else ('60–70' if float(r[5]) >= 60 else '60 미만'); c[(b, k)] += 1
    wr('C_그릇', hdr[:17]+['원본대조'], rows); P('C 점수×원본대조', sorted(c.items()))
    P('C 60↑ 크기 분포', np.percentile([int(r[3]) for r in rows if float(r[5]) >= 60], [10, 50, 90]).tolist(), '깊이', collections.Counter(int(r[4]) for r in rows if float(r[5]) >= 60).most_common(8))
    # 그릇이 격자·무리로 모였나: 60↑ 그릇의 가장 가까운 이웃 거리
    from scipy.spatial import cKDTree
    pts = np.array([(int(r[14]), int(r[15])) for r in rows if float(r[5]) >= 60]); dd, _ = cKDTree(pts).query(pts, k=2); P('C 60↑ 가장 가까운 이웃 거리 분위 10·50·90', np.percentile(dd[:, 1], [10, 50, 90]).round(0).tolist(), '30칸 안에 이웃 있는 그릇', int((dd[:, 1] <= 30).sum()), '/', len(pts))
    otop = onm[O['top']] if False else None
    for name in ('D3_풀사이노출', 'E1_뜬모래자갈', 'E6_뜬덩어리', 'E7_껍질밑빈칸', 'E3_끊긴유체벽', 'E4_받침없는덮개', 'D2_재질판'):
        hdr, rows = rd(name); cc = collections.Counter()
        for r in rows:
            x, z = int(r[0]), int(r[2]); same = (Hso[z, x] == Hs[z, x]) and (str(onm[O['top'][z, x]]) == str(nm[M['top'][z, x]]))
            if name.startswith('E1'): same = same and O['fall'][z, x] > 0
            if name.startswith('E6') or name.startswith('E7'): same = same and O['gap'][z, x] > 0
            if name.startswith('E3'): same = O['fls'][z, x] > 0
            cc['원본에도 있음' if same else '원본과 다름'] += 1
        P(name, dict(cc))
    # 높이 바뀐 열의 지역별 수(어느 지역이 원본에서 많이 고쳐졌나)
    zz, xx = np.nonzero(chg[::8, ::8]); zc = collections.Counter(F.zone_of(x*8, z*8) for z, x in zip(zz, xx)); P('높이 바뀐 열(8칸 표본×64) 지역별', {k: v*64 for k, v in zc.most_common()})
    mt = json.load(open(ED/'리전시각_canon.json')); import datetime
    P('리전 수정 시각(정본 백업 사본의 것)', sorted({datetime.datetime.fromtimestamp(v).strftime('%m-%d %H:%M') for v in mt.values()})[:12])
