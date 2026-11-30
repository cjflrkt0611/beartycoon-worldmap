# -*- coding: utf-8 -*-
"""12-20 그림(읽기만): ① 두 동굴 옆 단면(투시)+실제 길  ② 문제 자리 눈높이 지금/고친 안(메모리 시안) 비교.
출력: CLI작업장\\Preview\\12-20\\*.png"""
import sys, json, math, time
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
import importlib.util
sp = importlib.util.spec_from_file_location('g', str(Path(__file__).resolve().parent/'12-20_그림공용.py')); G = importlib.util.module_from_spec(sp); sp.loader.exec_module(G)
W = G.W; ED = G.ED; OUT = G.OUT; FN = G.FN
KC = {1: (235, 60, 50), 0: (235, 60, 50), 2: (255, 170, 0), 3: (255, 170, 0), 4: (60, 140, 255), 5: (60, 140, 255), 6: (60, 140, 255), 7: (0, 220, 230), 8: (180, 80, 255), 9: (255, 0, 200)}
LOWAR = {'C1': (3900, 1600), 'C2': (5000, 1900)}

def section(name, tag, crop, title, notes, path_tag, extra_path=None):
    D = G.load(name.replace('안', '')) if not name.endswith('안') else G.load(name)
    V, keys = D['V'], D['keys']; x0, z0, x1, z1, y0, y1 = D['box']
    T = W.tables(keys); NC = T['nocol'][V]; WA = T['water'][V]; BU = T['bub'][V]; CL = T['climb'][V]
    op = ~NC; NY = V.shape[0]
    topop = np.where(op.any(0), NY-1-np.argmax(op[::-1], 0), -1)
    sky = np.arange(NY)[:, None, None] > topop[None]
    base = name.replace('안', '')
    low = np.load(ED/f'바깥_{base}_닿음.npy'); ax, az = LOWAR[base]
    lowc = low[z0-az:z1-az, x0-ax:x1-ax]
    void = NC & ~(sky & lowc[None])
    cx0, cx1, cz0, cz1, cy0, cy1 = crop
    sub = (slice(cy0-y0, cy1-y0), slice(cz0-z0, cz1-z0), slice(cx0-x0, cx1-x0))
    P = np.load(ED/f'{name}_경로_M{path_tag}.npy')
    ims = []
    for axis, lab in ((1, '남쪽에서 본 단면(가로 X, 세로 Y)'), (2, '동쪽에서 본 단면(가로 Z, 세로 Y; 왼쪽 북)')):
        vd = void[sub].sum(axis=axis).astype(np.float32); wa = WA[sub].sum(axis=axis).astype(np.float32); bu = BU[sub].sum(axis=axis); cl = CL[sub].sum(axis=axis)
        m = vd/ max(1.0, np.percentile(vd[vd > 0], 95) if (vd > 0).any() else 1)
        img = np.zeros(vd.shape+(3,), np.float32)
        img[:] = (150, 140, 130)
        dark = np.clip(m, 0, 1)[..., None]
        img = img*(1-0.85*dark)+np.array([25, 25, 30])*0.85*dark
        wm = np.clip(wa/8, 0, 1)[..., None]; img = img*(1-0.7*wm)+np.array([40, 90, 220])*0.7*wm
        img[bu > 0] = (0, 220, 230)
        img[cl > 0] = img[cl > 0]*0.4+np.array([120, 200, 60])*0.6
        img = img[::-1]   # 위가 높은 Y
        S = 4
        im = Image.fromarray(np.uint8(np.clip(img, 0, 255))).resize((img.shape[1]*S, img.shape[0]*S), Image.NEAREST)
        d = ImageDraw.Draw(im)
        def pt(r):
            h = r[1] if axis == 1 else r[3]
            hz0 = cx0 if axis == 1 else cz0
            return ((h-hz0+.5)*S, (cy1-r[2]-.5)*S)
        for PP, wid, alpha in ((P, 3, 1.0),) + (((extra_path, 2, 0.5),) if extra_path is not None else ()):
            for a, b in zip(PP[:-1], PP[1:]):
                if not (cy0 <= a[2] < cy1): continue
                k = int(b[4]); c = KC.get(k, (235, 60, 50))
                d.line([pt(a), pt(b)], fill=c, width=wid)
        for y in range(cy0 - cy0 % 20 + 20, cy1, 20):
            d.line([(0, (cy1-y)*S), (8, (cy1-y)*S)], fill=(255, 255, 255)); d.text((10, (cy1-y)*S-8), f'Y{y}', fill=(255, 255, 255), font=FN(13))
        h0, h1 = (cx0, cx1) if axis == 1 else (cz0, cz1)
        for h in range(h0 - h0 % 20 + 20, h1, 20):
            d.line([((h-h0)*S, im.height-8), ((h-h0)*S, im.height)], fill=(255, 255, 255)); d.text(((h-h0)*S+2, im.height-24), str(h), fill=(255, 255, 255), font=FN(12))
        for (hx, hz, hy, txt) in notes:
            h = hx if axis == 1 else hz
            p = ((h-h0)*S, (cy1-hy)*S)
            d.ellipse([p[0]-5, p[1]-5, p[0]+5, p[1]+5], outline=(255, 255, 0), width=2)
            d.text((p[0]+8, p[1]-9), txt, fill=(255, 255, 0), font=FN(15, True), stroke_width=2, stroke_fill=(0, 0, 0))
        ims.append(G.label(im, lab, 15))
    leg = Image.new('RGB', (ims[0].width+ims[1].width+8, 30), 'white'); dl = ImageDraw.Draw(leg)
    xx = 6
    for c, t in (((235, 60, 50), '걷는 길'), ((255, 170, 0), '사다리·덩굴 오름'), ((60, 140, 255), '헤엄'), ((0, 220, 230), '기포 기둥'), ((255, 0, 200), '1칸 턱(점프)'), ((40, 90, 220), '물(파랑 그림자)'), ((120, 200, 60), '사다리·덩굴 칸')):
        dl.rectangle([xx, 9, xx+18, 21], fill=c); dl.text((xx+22, 5), t, fill=(0, 0, 0), font=FN(14)); xx += 40+len(t)*15
    out = G.vstack([G.label(G.hstack(ims), title, 19), leg], 2)
    out.save(OUT/f'{tag}.png', optimize=True); print('저장', OUT/f'{tag}.png', flush=True)

def eye(name, cam, tgt, W_=760, H_=430, fov=80):
    D = G.load(name)
    if name.endswith('안'):
        # 빛 다시 계산(시안 블록 기준)
        T = W.tables(D['keys']); V = D['V']
        D['BL'] = W.flood(T['emit'][V], ~T['opaque'][V]).astype(np.uint8)
    yaw, pitch = G.look(cam, tgt)
    return G.render(D, cam, yaw, pitch, W_=W_, H_=H_, fov=fov), yaw, pitch

def pair(spec, fname, title):
    rows = []; info = []
    for (nm0, nm1, cam, tgt, cap) in spec:
        a, yaw, pitch = eye(nm0, cam, tgt); b, _, _ = eye(nm1, cam, tgt)
        tp = f'/tp @s {cam[0]:g} {cam[1]-1.62:g} {cam[2]:g} {yaw:.0f} {pitch:.0f}'
        rows.append(G.hstack([G.label(a, f'지금 — {cap}', 15), G.label(b, f'고친 안(시안) — {cap}', 15)]))
        rows.append(G.label(Image.new('RGB', (10, 1), 'white'), f'   눈 위치 {tp}', 13))
        info.append(dict(그림=fname, 자리=cap, tp=tp)); print(cap, flush=True)
    G.label(G.vstack(rows, 6), title, 19).save(OUT/fname, optimize=True)
    return info

if __name__ == '__main__':
    t0 = time.time(); allinfo = []
    which = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if which in ('all', 'sec'):
        section('C1', '12-20_동굴1_단면_지금', (4290, 4480, 1880, 2030, 66, 226), '동굴① 열린 수직 홀 — 지금 정본(20261130_1502)의 실제 길(걷기 규칙: 한 걸음 반 칸·점프 1칸은 바깥만, 머리 2칸)',
                [(4310, 1972, 74, '입구 문턱 1칸 턱'), (4425, 1921, 96, '덩굴 10'), (4460, 1973, 114, '덩굴 24'), (4358, 1948, 178, '사다리 33 (Y155–187)'), (4366, 1958, 150, '기포 기둥 Y152–187'), (4383, 1918, 197, '덩굴 18'), (4423, 1898, 220, '출구')], '1J')
        section('C1안', '12-20_동굴1_단면_고친안', (4290, 4480, 1880, 2030, 66, 226), '동굴① 고친 안(시안, 세계에 안 씀) — 사다리 33칸을 메우고 홀 남·동벽 바위 선반 오르막(빨강 긴 호)으로 P4→P5. 겹친 가는 선 = 지금 길',
                [(4310, 1972, 74, '문턱 낮춤'), (4440, 1994, 162, '남벽 선반'), (4465, 1962, 172, '동벽 선반'), (4430, 1922, 188, 'P5 동끝'), (4358, 1948, 171, '사다리 메움'), (4366, 1958, 150, '기포 기둥(그대로)')], '1',
                extra_path=np.load(ED/'C1_경로_M1J.npy'))
        section('C2', '12-20_동굴2_단면_지금', (5310, 5600, 2080, 2290, 70, 230), '동굴② 이어진 방 — 지금 정본의 실제 길(바깥 저지 → 입구 → R1–R5 → 06-7 출구 계단 → 고원 윗면, 이어짐)',
                [(5334, 2257, 80, '입구 앞 1칸 턱 2단'), (5444, 2168, 126, '덩굴 27'), (5475, 2162, 151, '사다리 22'), (5470, 2147, 160, '기포 굴뚝'), (5522, 2168, 189, '사다리 9'), (5521, 2176, 195, 'R5 앞 좁은 굴 3×3'), (5482, 2153, 224, '출구')], '1J')
    if which in ('all', 'eye'):
        info = []
        info += pair([('C1', 'C1안', (4302.5, 74.62, 1976.5), (4330, 75, 1972), '① 입구 문턱(바깥에서 입구 쪽)'),
                      ('C1', 'C1안', (4405.5, 156.62, 2000.5), (4466, 174, 1962), '① P4 남동 끝에서 홀 남·동벽 쪽(선반 오르막 자리)'),
                      ('C1', 'C1안', (4405.5, 189.62, 1925.5), (4452, 172, 1995), '① P5 동끝에서 남·동벽 내려다봄(선반이 올라오는 곳)'),
                      ('C1', 'C1안', (4357.5, 156.62, 1951.5), (4358.5, 172, 1947.5), '① P4 서쪽 사다리 33칸 앞에서 올려다봄')],
                     '12-20_동굴1_눈높이.png', '동굴① 문제 자리 눈높이 — 지금 / 고친 안(블록 근사 렌더, 그림자·텍스처 없음, 빛은 블록빛·하늘빛 근사)')
        P = np.load(ED/'C1안_경로_M1.npy')
        k = [i for i, r in enumerate(P) if 162 <= r[2] <= 176 and r[1] >= 4420]
        i = k[0]; a, b = P[i], P[min(len(P)-1, i+22)]
        cam = (a[1]+.5, a[2]+1.62, a[3]+.5); tgt = (b[1]+.5, b[2]+1.4, b[3]+.5)
        info += pair([('C1', 'C1안', cam, tgt, '① 새 선반 위를 걸으며 앞(지금은 허공)'),
                      ('C2', 'C2안', (5521.5, 195.62, 2169.5), (5521.5, 195.6, 2186), '② R4→R5 사다리 위 좁은 굴(남쪽 보기)'),
                      ('C2', 'C2안', (5326.5, 79.62, 2257.5), (5350, 81, 2254), '② 입구 앞 1칸 턱 2단(서쪽에서 입구 쪽)')],
                     '12-20_선반걷기_동굴2_눈높이.png', '동굴① 새 선반 걷는 눈 · 동굴② 문제 자리 — 지금 / 고친 안')
        json.dump(info, open(ED/'그림_시점.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    print('끝', round(time.time()-t0))
