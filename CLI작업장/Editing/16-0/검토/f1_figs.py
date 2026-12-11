"""묶음별 위 그림(전·후·바뀐 열) + 눈높이 그림(전·후). 읽기만. 인자: 자리 이름들(없으면 모두)."""
import sys, json, math, time
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\검토')
import numpy as np
from PIL import Image, ImageDraw
from common import *
import img as G
keys = json.load(open(HERE/'d1_keys.json', encoding='utf8'))
for k in keys: norm(k)
CHG = {}
for t in TAGS:
    p = np.load(HERE/f'd1_{t}.npz'); CHG[t] = (p['x'], p['z'])
# 이름: (태그들, 전 단계 태그, 상자 x0,z0,x1,z1, 위그림 배율, [눈높이: (이름, 카메라 xyz, 볼 곳 xyz)])
A = {
 '고목조명': (['16-0_고목조명'], '16-0_고목조명', (860, 2680, 1120, 3110), 2, [('남서고리마루', (909, 128.6, 3085), (1000, 150, 2880)), ('밑동가까이', (965, 68, 2968), (1000, 110, 2895))]),
 '쌍둥이벚꽃': (['16-0_쌍둥이산'], '16-0_쌍둥이산', (1630, 3650, 1990, 3960), 2, [('어머니벚나무', (1846, 137.6, 3866), (1888, 148, 3841)), ('동봉작은나무', (1948, 146, 3782), (1964, 142, 3761)), ('서봉작은나무', (1640, 133, 3962), (1657, 131, 3944))]),
 '포니흙': (['16-0_포니흙'], '16-0_포니흙', (2849, 4857, 3388, 5321), 1, [('동서협곡바닥', (2958, 71.6, 4984), (3020, 85, 4970)), ('북동바위평원', (3200, 99.6, 4980), (3260, 96, 4955))]),
 '진입로서': (['16-0_길정리'], '16-0_길정리', (2380, 3240, 2600, 3380), 3, [('경사로위', (2562, 153.6, 3306), (2470, 125, 3305)), ('들머리', (2438, 121.6, 3300), (2520, 140, 3305))]),
 '진입로북동': (['16-0_길정리'], '16-0_길정리', (3520, 2730, 3690, 2890), 3, [('망루단북끝', (3590, 144.6, 2846), (3610, 126, 2780))]),
 '둑_늪북': (['16-0_길정리'], '16-0_길정리', (1850, 4080, 1960, 4280), 3, [('서쪽옆', (1870, 73.6, 4160), (1906, 71, 4158))]),
 '둑_황혼': (['16-0_길정리'], '16-0_길정리', (2840, 1585, 2945, 1670), 4, [('분지길옆', (2878, 82.6, 1652), (2888, 62, 1620))]),
 '둑_동북': (['16-0_길정리'], '16-0_길정리', (3835, 1390, 3910, 1460), 4, [('남쪽옆', (3860, 104.6, 1452), (3876, 103, 1428))]),
 '흙길재질_쌍둥이동': (['16-0_길정리'], '16-0_길정리', (1940, 3690, 2030, 3880), 3, [('돌비탈', (1984, 103.6, 3857), (1990, 98, 3790))]),
 '화산_큰길끊김': (['16-0_화산길'], '16-0_화산물', (1060, 1240, 1170, 1340), 5, [('굽잇길_남서위(날기)', (1078, 186, 1322), (1110, 179, 1291)), ('굽잇길_아래계단에서', (1099, 160, 1290), (1117, 185, 1292))]),
 '화산_성문앞': (['16-0_화산길'], '16-0_화산물', (1130, 1180, 1330, 1310), 3, [('성문앞', (1268, 190.6, 1249), (1215, 194, 1251))]),
 '화산_호수67': (['16-0_화산물', '16-0_화산지형'], '16-0_화산물', (1630, 490, 1900, 700), 2, [('6번자리', (1738, 66, 600), (1738, 63, 545))]),
 '화산_균열5': (['16-0_화산물'], '16-0_화산물', (480, 440, 600, 530), 5, [('균열', (548, 66, 500), (520, 62, 482))]),
 '화산_균열15': (['16-0_화산물'], '16-0_화산물', (240, 1080, 330, 1210), 4, [('균열15', (300, 75, 1215), (280, 62, 1145))]),
 '화산_균열4': (['16-0_화산물'], '16-0_화산물', (1490, 360, 1590, 440), 5, [('균열4', (1515, 72, 430), (1540, 62, 398))]),
 '화산_용암고임14': (['16-0_화산물', '16-0_화산길'], '16-0_화산물', (1250, 1000, 1360, 1100), 5, [('고임곁', (1300, 170, 1062), (1292, 165, 1038))]),
}
sel = sys.argv[1:] or list(A)
def topimg(V, origin, sc):
    N = io.REG.names; n = len(N)
    na = ~np.isin(np.array(N), AIRS)[V]
    S = 383-np.argmax(na[::-1], 0); zz, xx = np.indices(S.shape)
    T = V[S, zz, xx]
    return G.topview(S-64, T, io.REG.keys, sc)
def look(cam, tgt):
    dx, dy, dz = tgt[0]-cam[0], tgt[1]-cam[1], tgt[2]-cam[2]
    yaw = math.degrees(math.atan2(-dx, dz)); pitch = -math.degrees(math.atan2(dy, math.hypot(dx, dz)))
    return yaw, pitch
for nm_ in sel:
    t0 = time.time()
    tags, pre, (x0, z0, x1, z1), sc, eyes = A[nm_]
    pad = 140 if eyes else 0
    bx0, bz0, bx1, bz1 = x0, z0, x1, z1
    for _, c, t in eyes:
        bx0 = min(bx0, c[0]-20, t[0]-60); bz0 = min(bz0, c[2]-20, t[2]-60); bx1 = max(bx1, c[0]+20, t[0]+60); bz1 = max(bz1, c[2]+20, t[2]+60)
    Vn, o = state_box('now', bx0, bz0, bx1, bz1); Vp, _ = state_box(pre, bx0, bz0, bx1, bz1)
    sl = (slice(None), slice(z0-o[1], z1-o[1]+1), slice(x0-o[0], x1-o[0]+1))
    a = topimg(Vp[sl], o, sc); b = topimg(Vn[sl], o, sc)
    # 바뀐 열 표시
    M = np.zeros((z1-z0+1, x1-x0+1), bool)
    for t in tags:
        xs, zs = CHG[t]; m = (xs >= x0) & (xs <= x1) & (zs >= z0) & (zs <= z1); M[zs[m]-z0, xs[m]-x0] = True
    c = np.array(b.resize((x1-x0+1, z1-z0+1), Image.NEAREST)).astype(float)*0.55
    c[M] = [255, 0, 200]
    c = Image.fromarray(c.astype(np.uint8)).resize(b.size, Image.NEAREST)
    G.hstack([G.label(a, f'{nm_} 전 x{x0}–{x1} z{z0}–{z1} (위가 북)', 14), G.label(b, '후', 14), G.label(c, '바뀐 열(자홍)', 14)]).save(PRE/f'검토_{nm_}_위.png')
    rows = []
    Nn = np.array(io.REG.names)
    for en, cam, tgt in eyes:
        cy = cam[1]
        for VV in (Vn, Vp):
            col = VV[:, int(cam[2])-o[1], int(cam[0])-o[0]]; solid = ~np.isin(Nn[col], AIRS+PLANTS)
            yi = int(np.floor(cy))+64; moved = False
            while solid[yi] or solid[yi+1]: yi += 1; moved = True
            if moved: cy = max(cy, yi-64+1.6)
        cam = (cam[0], cy, cam[2])
        yaw, pitch = look(cam, tgt)
        ra = G.render(Vp, o, cam, yaw, pitch, W=720, H=405, fov=75, maxd=220)
        rb = G.render(Vn, o, cam, yaw, pitch, W=720, H=405, fov=75, maxd=220)
        cmd = f'/tp @s {cam[0]} {cam[1]-1.6:.0f} {cam[2]} {yaw:.0f} {pitch:.0f}'
        rows.append(G.hstack([G.label(ra, f'{en} 전  {cmd}', 13), G.label(rb, f'{en} 후', 13)]))
    if rows: G.vstack(rows).save(PRE/f'검토_{nm_}_눈높이.png')
    print(nm_, '끝', round(time.time()-t0), '초', flush=True)
