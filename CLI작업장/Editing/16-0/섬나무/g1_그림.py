"""그림(읽기만): Preview/16-0/섬나무_<섬>_위_전후.png, 섬나무_<섬>_눈높이.png
눈높이 자리는 길 가운데줄 중 앞쪽 부채꼴(60칸 안)에 새 나무 열이 가장 많은 칸을 고르고, 발밑·머리 칸을 판독해 설 수 있는지 확인 → 보기자리.json"""
import sys; sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\섬나무'); sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\나무섬흙')
import n0, numpy as np, json, math, types, pathlib
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
C = n0.C; io = n0.io; s3 = n0.s3
import v1_보기 as v1
src = pathlib.Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\나무섬흙\vox.py').read_text(encoding='utf8').replace('1, 40)', '1, 110)')
vox = types.ModuleType('vox2'); exec(compile(src, 'vox2', 'exec'), vox.__dict__)
vox.BASE.update({'acacia_leaves': (0.45, 0.55, 0.16), 'acacia_log': (0.42, 0.40, 0.36), 'acacia_wood': (0.42, 0.40, 0.36), 'jungle_leaves': (0.22, 0.52, 0.10), 'jungle_log': (0.35, 0.27, 0.12), 'jungle_wood': (0.35, 0.27, 0.12),
                 'azalea_leaves': (0.38, 0.52, 0.18), 'flowering_azalea_leaves': (0.62, 0.45, 0.62), 'cocoa': (0.55, 0.35, 0.15), 'dirt_path': (0.58, 0.48, 0.28),
                 'lantern': (1.0, 0.85, 0.45), 'waxed_copper_lantern': (1.0, 0.80, 0.45), 'cobblestone_wall': (0.45, 0.45, 0.45), 'mossy_cobblestone_wall': (0.40, 0.48, 0.36),
                 'oak_fence': (0.63, 0.51, 0.31), 'mangrove_fence': (0.46, 0.21, 0.19), 'dark_oak_fence': (0.26, 0.17, 0.09), 'sunflower': (0.95, 0.8, 0.2), 'peony': (0.9, 0.6, 0.8), 'rose_bush': (0.75, 0.15, 0.15), 'lilac': (0.75, 0.55, 0.8)})
vox.TRANSP = vox.TRANSP+('short_dry_grass', 'tall_dry_grass', 'dead_bush')
FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 20); FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 15)
SPN = {'아칼라': '정글', '멜레멜레': '진달래', '포니': '아카시아'}
spots = {}
for NM in (sys.argv[1:] or n0.ISLS):
    V, X0, Z0, _, _ = n0.load(NM); Vn = n0.loadVn(NM); f = np.load(n0.HERE/f'숲_{NM}.npz'); T = json.load(open(n0.HERE/f'나무_{NM}.json', encoding='utf8')); K = s3.luts()
    r = np.load(C.HERE/f'길_{NM}.npz'); G = f['G']
    # 위에서 전후
    k = 2; A = v1.topimg(V, G, k); B = v1.topimg(Vn, G, k); v1.ticks(A, X0, Z0, k); dr = v1.ticks(B, X0, Z0, k)
    zz, xx = np.nonzero(f['LAND']); box = (max(0, xx.min()-10)*k, max(0, zz.min()-10)*k, (xx.max()+10)*k, (zz.max()+10)*k); A = A.crop(box); B = B.crop(box)
    im = Image.new('RGB', (A.width*2+10, A.height+40), 'white'); im.paste(A, (0, 40)); im.paste(B, (A.width+10, 40)); d = ImageDraw.Draw(im); s = T['수치']
    d.text((6, 8), f'{NM} 지금 (나무 덮개 {s["덮개전"]}%)', fill='black', font=FB)
    d.text((A.width+16, 8), f'{NM} 설계 뒤 — {s["그루"]}그루(주 수종 {SPN[NM]}), 덮개 {s["덮개후"]}%, 무리 땅 {s["무리땅비율"]}%', fill='black', font=FB)
    im.save(C.PV/f'섬나무_{NM}_위_전후.png'); print(NM, '위', im.size, flush=True)
    # 눈높이 자리 고르기
    tcol = ((K['LOG'][Vn] | K['LF'][Vn]) & (Vn != V)).any(0); tz, tx = np.nonzero(tcol)
    ci, cj = np.nonzero(r['CENTER']); best = None; rng = np.random.default_rng(1)
    for idx in rng.choice(len(ci), min(400, len(ci)), replace=False):
        i, j = ci[idx], cj[idx]; dz = tz-i; dx = tx-j; dist = np.hypot(dz, dx); m = (dist > 8) & (dist < 60)
        if m.sum() < 50: continue
        ang = np.degrees(np.arctan2(dz[m], dx[m])); h, e = np.histogram(ang, bins=12, range=(-180, 180)); b = int(np.argmax(h + np.roll(h, 1)))
        sc = int(h[b] + h[b-1])
        if best is None or sc > best[0]: best = (sc, i, j, (e[b-1]+e[b])/2 + 15)
    _, i, j, yaw = best
    col = Vn[:, i, j]; solid = ~(K['A'] | K['SOFT'])[col]; y = int(np.nonzero(solid)[0].max())
    stand = dict(x=int(j+X0), y=int(y+1+C.YLO), z=int(i+Z0), 발밑=io.REG.names[col[y]], 머리=[io.REG.names[col[y+1]], io.REG.names[col[y+2]]], yaw_수학=round(float(yaw), 1))
    ok = (~solid[y+1]) and (~solid[y+2]); stand['설수있음'] = bool(ok)
    mc_yaw = (float(yaw) - 90) % 360; mc_yaw = mc_yaw-360 if mc_yaw > 180 else mc_yaw; stand['마크_yaw'] = round(mc_yaw)
    spots[NM] = stand; print(NM, stand, flush=True)
    x, y_, z = stand['x'], stand['y'], stand['z']; R = 110; x0, z0, x1, z1 = max(X0, x-R), max(Z0, z-R), min(X0+V.shape[2], x+R), min(Z0+V.shape[1], z+R)
    tx_, tz_ = x+math.cos(math.radians(yaw))*30, z+math.sin(math.radians(yaw))*30; out = []
    for W_ in (V, Vn):
        sub = W_[:, z0-Z0:z1-Z0, x0-X0:x1-X0]; P = vox.surface(sub, (x0, z0)); P = (P[0], P[1]+64+C.YLO, P[2], P[3], P[4])
        out.append(vox.render(P, (x+0.5, y_+1.62, z+0.5), math.degrees(math.atan2(tz_-z, tx_-x)), -4, fov=80, W=800, H=500, far=220))
    im = Image.new('RGB', (800*2+10, 540), 'white'); d = ImageDraw.Draw(im)
    for q, (o, lb) in enumerate(zip(out, ('지금', '설계 뒤'))): im.paste(o, (q*810, 40)); d.text((q*810+6, 8), f'{NM} {lb} — /tp @s {x} {y_} {z} {stand["마크_yaw"]} 0', fill='black', font=FS)
    im.save(C.PV/f'섬나무_{NM}_눈높이.png'); print(NM, '눈높이', im.size, flush=True)
old = json.load(open(n0.HERE/'보기자리.json', encoding='utf8')) if (n0.HERE/'보기자리.json').exists() else {}
old.update(spots); json.dump(old, open(n0.HERE/'보기자리.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
