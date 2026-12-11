"""19-6 동쪽 해안 전후 그림(읽기만).
python r2_동해안그림.py 2d   → 설계_동해안.npz 로 위에서 본 전/후 개념(빠름)
python r2_동해안그림.py      → 동해안_칸.json 을 정본 볼륨에 얹어 위 전/후 + 바다에서 본 눈높이 전/후"""
import sys, json, importlib.util, collections
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source')
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).parent; PV = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\16-0')
FT = ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', 15); FS = ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', 12)
COL = {'grass_block': (95, 150, 60), 'sand': (219, 207, 163), 'sandstone': (216, 203, 155), 'gravel': (136, 126, 120), 'stone': (125, 125, 125), 'andesite': (136, 136, 136), 'cobblestone': (110, 110, 110),
       'mossy_cobblestone': (100, 120, 90), 'dirt': (134, 96, 67), 'coarse_dirt': (119, 85, 59), 'podzol': (91, 63, 24), 'snow_block': (240, 245, 250), 'clay': (160, 166, 179), 'red_sand': (190, 102, 33)}
X_A, X_B, Z_A, Z_B = 5640, 5990, 1280, 2680
def shade(H, rgb, water, wt):
    h = H.astype(float); gx = np.zeros_like(h); gx[:, 1:] = h[:, 1:]-h[:, :-1]; gz = np.zeros_like(h); gz[1:] = h[1:]-h[:-1]
    out = rgb*np.clip(1+0.08*(gx+gz), 0.6, 1.4)[..., None]
    dep = np.clip(62-H, 0, 12)
    out[water] = np.stack([60-dep*2.5, 110-dep*5, 205-dep*5], -1)[water]
    return np.clip(out, 0, 255).astype(np.uint8)
def strip(img_b, img_a, X0, Z0, title, marks=()):
    """세로로 긴 해안을 두 토막으로 잘라 전/후 나란히."""
    sc = 1; zs = [(Z_A, (Z_A+Z_B)//2), ((Z_A+Z_B)//2, Z_B)]
    panes = []
    for za, zb in zs:
        for im, lab in ((img_b, '전'), (img_a, '후')):
            sub = Image.fromarray(im[za-Z0:zb-Z0, X_A-X0:X_B-X0]); dr = ImageDraw.Draw(sub)
            for z in range((za//50+1)*50, zb, 50): dr.line((0, z-za, 8, z-za), fill=(0, 0, 0)); dr.text((10, z-za-8), str(z), fill=(0, 0, 0), font=FS)
            for x in range((X_A//50+1)*50, X_B, 50): dr.line((x-X_A, 0, x-X_A, 8), fill=(0, 0, 0)); dr.text((x-X_A+2, 8), str(x), fill=(0, 0, 0), font=FS)
            for (mx, mz, t) in marks:
                if za <= mz < zb: dr.text((mx-X_A, mz-za), t, fill=(180, 0, 0), font=FT)
            dr.text((sub.width-40, sub.height-24), lab, fill=(0, 0, 0), font=FT)
            panes.append(sub)
    W = sum(p.width for p in panes)+30; Hh = max(p.height for p in panes)+30
    out = Image.new('RGB', (W, Hh), (255, 255, 255)); x = 0
    for i, p in enumerate(panes): out.paste(p, (x, 30)); x += p.width+(14 if i == 1 else 5)
    ImageDraw.Draw(out).text((6, 4), title, fill=(0, 0, 0), font=FT)
    return out
if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == '2d':
    d = np.load(HERE/'설계_동해안.npz'); H0, H1 = d['H0'], d['H1']; XA, ZA = [int(v) for v in d['origin']]
    w0, w1 = d['water0'], d['water1']
    H1v = np.where(d['BAY'], d['FLOOR'], H1)
    g = lambda H: np.zeros(H.shape+(3,))+(95, 150, 60)
    rb = g(H0); ra = g(H0); TM = d['TOPM']
    for k, c in COL.items(): ra[TM == k] = c
    im = strip(shade(H0, rb, w0, None), shade(H1v, ra, w1, None), XA, ZA, '동쪽 해안 설계 개념(위, 2D) — 왼쪽 두 장 북쪽 토막 전/후, 오른쪽 두 장 남쪽 토막 전/후')
    im.save(PV/'동쪽정리_동해안_개념.png'); print('개념 그림')
if __name__ == '__main__' and (len(sys.argv) == 1 or sys.argv[1] != '2d'):
    import b94_lib as L, b31_io as io
    from scipy import ndimage as nd
    spec = importlib.util.spec_from_file_location('v0', HERE.parent/'설계시안/v0_눈높이.py'); v0 = importlib.util.module_from_spec(spec); spec.loader.exec_module(v0)
    def PS(k):
        if '[' in k:
            nm, pr = k[:-1].split('[', 1); return io.REG.get(nm, **dict(kv.split('=') for kv in pr.split(',') if kv))
        return io.REG.get(k)
    cells = json.load(open(HERE/'동해안_칸.json', encoding='utf8'))['칸']
    byt = collections.defaultdict(list)
    for c in cells: byt[(c['x']//128, c['z']//128)].append(c)
    XA, XB, ZA, ZB = 5632, 6000, 1280, 2688
    NZ, NX = ZB-ZA, XB-XA
    M = {k: (np.zeros((NZ, NX), int), np.zeros((NZ, NX, 3)), np.zeros((NZ, NX), int)) for k in ('전', '후')}
    PLN = lambda n: n in ('short_grass', 'tall_grass', 'fern', 'large_fern', 'leaf_litter', 'bush', 'firefly_bush', 'short_dry_grass', 'tall_dry_grass', 'dead_bush', 'snow', 'sweet_berry_bush', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'dandelion', 'poppy', 'cornflower', 'oxeye_daisy', 'azure_bluet') or n.endswith('tulip')
    chk = collections.Counter(); leaks = []
    for z0 in range(ZA, ZB, 128):
        for x0 in range(XA, XB, 128):
            V, (X0, Z0) = L.read_box(x0, z0, min(x0+127, XB-1), min(z0+127, ZB-1)); V2 = V.copy()
            for c in byt.get((x0//128, z0//128), []): V2[c['y']+64, c['z']-Z0, c['x']-X0] = PS(c['후'])
            names = io.REG.names
            soft = np.array([n in ('air', 'cave_air', 'void_air', 'water', 'bubble_column') or PLN(n) for n in names]); wat = np.array([n in ('water', 'bubble_column') for n in names]); air = np.array([n in ('air', 'cave_air') for n in names])
            for k, VV in (('전', V), ('후', V2)):
                t = 383-np.argmax(~soft[VV][::-1], 0); T = np.take_along_axis(VV, t[None], 0)[0]
                w = wat[VV]; wt = np.where(w.any(0), 383-np.argmax(w[::-1], 0), -999+64)
                nm = np.array(names)[T]; rgb = np.zeros(T.shape+(3,))+(150, 150, 120)
                for kk, cc in COL.items(): rgb[nm == kk] = cc
                a0, b0 = x0-X0, z0-Z0; sx, sz = min(128, XB-x0), min(128, ZB-z0)
                M[k][0][z0-ZA:z0-ZA+sz, x0-XA:x0-XA+sx] = (t-64)[b0:b0+sz, a0:a0+sx]
                M[k][1][z0-ZA:z0-ZA+sz, x0-XA:x0-XA+sx] = rgb[b0:b0+sz, a0:a0+sx]
                M[k][2][z0-ZA:z0-ZA+sz, x0-XA:x0-XA+sx] = (wt-64)[b0:b0+sz, a0:a0+sx]
            # 검사(타일 안, 가장자리 1칸 빼고): 물 옆·밑 공기, 모래·자갈 밑 빈칸, 바다 높이 넘는 물
            W2 = wat[V2]; A2 = air[V2]; chg = (V2 != V).any(0); near = nd.binary_dilation(chg, iterations=3)
            for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                A_s = np.roll(np.roll(A2, dz, 1), dx, 2)
                lk = W2 & A_s & near[None]; lk[:, [0, -1], :] = False; lk[:, :, [0, -1]] = False
                chk['물옆공기'] += int(lk.sum()); leaks += [(int(a+X0), int(y-64), int(b+Z0)) for y, b, a in np.argwhere(lk)[:3]]
            lk = W2[1:] & A2[:-1] & near[None]; chk['물밑공기'] += int(lk.sum())
            chk['바다높이위물'] += int((W2[62+64+1:] & near[None]).sum()) - int((wat[V][62+64+1:] & near[None]).sum())
            grav = np.array([n in ('sand', 'gravel', 'red_sand') for n in names])
            chk['모래자갈밑빈칸'] += int((grav[V2[1:]] & (A2[:-1] | W2[:-1]) & (V2[1:] != V[1:])).sum())
            print('타일', x0, z0, flush=True)
    json.dump(dict(chk, 물옆공기_자리=leaks[:30]), open(HERE/'동해안_그림검사.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    print(dict(chk), leaks[:10])
    np.savez_compressed(HERE/'동해안_전후지도.npz', H0=M['전'][0], C0=M['전'][1], W0=M['전'][2], H1=M['후'][0], C1=M['후'][1], W1=M['후'][2], origin=np.array([XA, ZA]))
    marks = [(5700, 1330, '만A'), (5890, 1745, '곶A'), (5700, 1960, '만B'), (5850, 2350, '곶B'), (5730, 2505, '만C')]
    im = strip(shade(M['전'][0], M['전'][1], M['전'][2] >= M['전'][0], None), shade(M['후'][0], M['후'][1], M['후'][2] >= M['후'][0], None), XA, ZA, '동쪽 해안 위에서 본 전/후(정본+바꿀 칸) — 왼쪽 두 장 북쪽 토막 전/후, 오른쪽 두 장 남쪽 토막 전/후', marks)
    im.save(PV/'동쪽정리_동해안_위.png')
    # 바다에서 본 눈높이: 배 위 눈(Y64.6)에서 서쪽(해안)을 봄
    views = [((5905, 1395), 180, '만A 앞바다에서 서쪽'), ((5985, 1700), 150, '곶A 북동쪽 바다에서 남서'), ((5900, 2045), 180, '만B 앞바다에서 서쪽'), ((5935, 2470), 215, '곶B·만C 남동쪽 바다에서 북서')]
    rows = []
    for (cx, cz), yaw, lab in views:
        row = []
        for k in ('전', '후'):
            Hh, Cc, Ww = M[k]
            im = v0.render(Hh, Cc, Ww, (XA, ZA), (cx+0.5, 64.6, cz+0.5), yaw, pitch=-3, size=(760, 400), R=300, fog=520)
            ImageDraw.Draw(im).text((8, 8), f'{k} · {lab} · 눈 ({cx},64,{cz})', fill=(0, 0, 0), font=FT); row.append(im)
        r = Image.new('RGB', (1530, 400), (255, 255, 255)); r.paste(row[0], (0, 0)); r.paste(row[1], (770, 0)); rows.append(r)
    for i in range(0, len(rows), 2):
        out = Image.new('RGB', (1530, 810), (255, 255, 255)); out.paste(rows[i], (0, 0)); out.paste(rows[i+1], (0, 410))
        out.save(PV/f'동쪽정리_동해안_바다눈높이{i//2+1}.png')
    print('그림 끝')
