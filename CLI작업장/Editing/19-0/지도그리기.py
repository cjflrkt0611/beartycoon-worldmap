"""19-0 양피지 지도 시안. python -I -X utf8 지도그리기.py A [B C D E]  → output/19-0_지도시안/시안_<글자>.png"""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from 지도도구 import *
TITLE = '베어타이쿤'

def A():   # 모험가의 양피지: 따뜻한 종이 + 옅은 물감 + 그림 아이콘
    pp = paper((232, 205, 150), 21, .3); ink = (74, 44, 24)
    t = tint(dict(plain=(196, 190, 110), volcano=(190, 110, 78), twilight=(222, 150, 70), elf=(120, 150, 80), snow=(232, 232, 222), wind=(160, 188, 110), desert=(236, 200, 120), swamp=(132, 150, 110), twin=(170, 160, 120), sea=(170, 190, 110)))
    g = (.55+.25*noise(H, W, 70, 8, 4))[..., None]; img = np.where(land[..., None], pp*(1-g)+pp*t/215*g, pp)
    img = mix(img, canvas(R['snow'])*.5*land, (248, 244, 234))
    img = mix(img, np.exp(-DSEA/60)*.55*(~land), (118, 150, 142)); img = mix(img, (~land)*.22, (140, 160, 140))
    for d0, a in ((10, .5), (20, .32), (31, .2)): img = mix(img, np.clip(1.1-abs(DSEA+(noise(H, W, 40, 4, 2)-.5)*7-d0), 0, 1)*a*(~land), ink)
    img = base_lines(img, ink, 3, (128, 164, 160), (214, 92, 40))
    p = Pen(ink, 2.2, 1); hachure(p, 8, 1.7, (120, 80, 46))
    icons(p, dict(leaf=(150, 162, 86), elf=(104, 134, 72), pine=(142, 160, 130), fall=[(214, 130, 58), (200, 98, 48), (222, 168, 76)], rock=(196, 172, 134), vrock=(168, 112, 84), snowm=(246, 240, 224), lava=(226, 96, 40), wall=(236, 216, 172),
                  roof=(180, 84, 52), vroof=(110, 64, 50), searoof=(96, 132, 138), iceroof=(128, 156, 168), magic=(92, 104, 140), sand=(236, 200, 124), bark=(140, 98, 62), grass=(168, 180, 100), reed=(96, 110, 60)))
    for n, x, z in NAMES: text(p, x, z, n, F(GUNG, 34), (70, 36, 18), (238, 216, 168), 4, 3)
    ribbon(p, 712, 92, TITLE, F(GUNG, 54), (214, 164, 96), (74, 36, 18)); compass(p, *P(1330, 1235), 62, (184, 78, 48), (240, 220, 176), '북동남서', F(GUNG, 25)); i_ship(p, *P(1120, 1215), (150, 98, 60), (244, 228, 190), 1.25)
    save(torn(over(img, p), 31), 'A')

def B():   # 펜화 고지도: 갈색 잉크 하나
    pp = paper((226, 206, 166), 45, .24, stain=5); ink = (62, 42, 28); img = pp.copy()
    wl = sum(np.clip(1-abs(DSEA+(noise(H, W, 30, 14, 2)-.5)*5-(7+i*7+i*i*.55)), 0, 1)*(.75-.07*i) for i in range(9)); img = mix(img, np.clip(wl, 0, 1)*(~land), ink)
    img = mix(img, np.clip(canvas(np.clip((gx+gz)*.16, 0, 1)), 0, 1)*.34*land, (110, 80, 50))
    wv = (np.sin((np.mgrid[0:H, 0:W][0]+(noise(H, W, 26, 2, 2)-.5)*5)*1.25) > .35)*smooth(INL+LAVA, .38, .5)*land; img = mix(img, wv*.6, ink); img = base_lines(img, ink, 3)
    p = Pen(ink, 2.0, 2); hachure(p, 5.5, 1.15, ink, w=1.15)
    pc = (230, 212, 174); w2 = (238, 224, 192); C = {k: pc for k in ('leaf', 'pine', 'rock', 'vrock', 'wall', 'sand', 'grass')}
    C.update(fall=[pc, (206, 180, 136)], snowm=w2, lava=(150, 96, 60), roof=(160, 122, 84), vroof=(120, 88, 60), searoof=(170, 136, 98), iceroof=(170, 140, 104), magic=(110, 80, 56), bark=(190, 160, 118), reed=ink, elf=(198, 174, 130)); icons(p, C, 14, .92)
    for n, x, z in NAMES: text(p, x, z, n, F(BAT, 31), ink, pc, 4.5, 8)
    compass(p, *P(1330, 1235), 74, ink, pc, '北東南西', F(BAT, 24)); i_ship(p, *P(125, 1240), (170, 136, 98), w2, 1.5); i_ship(p, *P(1130, 1260), (170, 136, 98), w2, 1.0)
    text(p, 712, 70, TITLE, F(BAT, 52), ink, None, 0, 10); text(p, 712, 124, '世界全圖', F(BAT, 27), ink, None, 0, 12); a, b = P(712, 98); p.ln([(a-190*u, b), (a+190*u, b)], 2); p.ln([(a-160*u, b+5*u), (a+160*u, b+5*u)], 1)
    for k, w in ((40, 3.2), (50, 1.2)): p.ln([(k*u, k*u), ((W-k)*u, k*u), ((W-k)*u, (H-k)*u), (k*u, (H-k)*u), (k*u, k*u)], w, jit=.6)
    save(torn(over(img, p), 51, (54, 44, 36), 12, False), 'B')

def C():   # 실측 음영: 진짜 높낮이를 그대로
    pp = paper((222, 192, 142), 63, .22, stain=2); ink = (66, 42, 26)
    gy, gx2 = np.gradient(ndi.gaussian_filter(canvas(D['h'], 1, 0), .8)); sh = np.clip(1-(gx2+gy)*.075, .42, 1.32)
    t = tint(dict(plain=(188, 176, 118), volcano=(168, 104, 78), twilight=(206, 132, 66), elf=(112, 128, 76), snow=(240, 236, 226), wind=(162, 170, 108), desert=(226, 182, 110), swamp=(124, 132, 98), twin=(160, 144, 108), sea=(176, 176, 108)))
    lm = canvas((~sea0).astype(np.float32), 1, 0) > .5; img = np.where(lm[..., None], (pp*.42+t*.58)*sh[..., None], pp*[.90, .90, .84])
    img = mix(img, canvas(D['tree'], 1, 0)*.42*lm, (72, 64, 36)); img = mix(img, np.clip(canvas(D['art'], 1, 0), 0, 1)*.8*lm, (112, 40, 26))
    ds, dl = ndi.distance_transform_edt(~lm), ndi.distance_transform_edt(lm); wi = canvas(ndi.gaussian_filter(inl*(1-volc*(1-hot)), .6), 1, 0); lv = canvas(ndi.gaussian_filter(inl*volc*(1-hot), .6), 1, 0)
    img = mix(img, smooth(wi, .3, .6)*lm, (116, 142, 138)); img = mix(img, smooth(lv, .3, .6)*lm, (206, 84, 36)); img = mix(img, np.exp(-ds/26)*.5*(~lm), (74, 88, 82)); img = mix(img, line(dl, ds, 2), ink)
    yy, xg = np.mgrid[0:H, 0:W]
    for k in range(7): img = mix(img, np.clip(np.clip(1-abs(xg-(OX+k*250*M)), 0, 1)+np.clip(1-abs(yy-(OY+k*250*M)), 0, 1), 0, 1)*.22, ink)
    p = Pen(ink, 2.2, 3)
    for n, x, z in NAMES: ribbon(p, x, z, n, F(BAT, 24), (236, 214, 166), ink, 13, False)
    ribbon(p, 712, 92, TITLE, F(BAT, 46), (236, 214, 166), ink, 24, False); compass(p, *P(1330, 1235), 60, (150, 60, 38), (236, 214, 166), '북동남서', F(BAT, 22)); f = F(BAT, 17)
    for k in range(7): p.d.text((P(k*250, 0)[0], (OY-18)*u), f'X {k*1000}', font=f, fill=ink+(255,), anchor='mm')
    for k in range(1, 6): p.d.text(((OX-6)*u, P(0, k*250)[1]), f'{k*1000}', font=f, fill=ink+(255,), anchor='rm')
    save(torn(over(img, p), 61, (30, 26, 24), 14), 'C')

def Dd():   # 간결한 구역 지도: 굵은 외곽 + 납작한 색 + 문장
    pp = paper((238, 214, 160), 84, .2, stain=1); ink = (58, 34, 22)
    pal = dict(plain=(206, 200, 128), volcano=(196, 92, 64), twilight=(228, 146, 60), elf=(98, 142, 78), snow=(236, 240, 238), wind=(146, 196, 132), desert=(244, 206, 112), swamp=(124, 136, 118), twin=(176, 150, 176), sea=(120, 186, 170), lobby=(222, 176, 120))
    ks = list(pal); st = np.stack([warp(ndi.gaussian_filter(R0[k], 6), 0 if k == 'snow' else 95, 110, 60)*(.5 if k == 'plain' else 1.0) for k in ks]); idx = st.argmax(0)
    am = np.stack([canvas(ndi.gaussian_filter((idx == i).astype(np.float32), 4), 1, 3) for i in range(len(ks))]).argmax(0)
    col = np.array([pal[k] for k in ks], np.float32)[am]; tex = (.86+.28*noise(H, W, 50, 8, 4))[..., None]; img = np.where(land[..., None], (pp*.22+col*.78)*tex, pp*[.80, .88, .86])
    b = np.zeros((H, W), bool); b[1:] |= am[1:] != am[:-1]; b[:, 1:] |= am[:, 1:] != am[:, :-1]; db = ndi.distance_transform_edt(~b)
    img = mix(img, np.clip(2.2-db, 0, 1)*(noise(H, W, 13, 77, 1) > .42)*land*.75, ink); img = mix(img, np.exp(-DLAND/16)*.35*land, (90, 56, 30))
    img = mix(img, np.clip(9-DSEA, 0, 1)*(~land), (240, 224, 184)); img = mix(img, np.clip(1.4-abs(DSEA-16), 0, 1)*.6*(~land), (240, 224, 184)); img = base_lines(img, ink, 5, (104, 156, 166), (236, 110, 40), 1.6)
    p = Pen(ink, 3.2, 4, .6); cr = (250, 236, 200); q = u
    def seal(x, z, r, c, f):
        a, b = P(x, z); r *= u
        for k, cc in ((5*u, ink), (0, c)): p.d.ellipse([a-r-k, b-r-k, a+r+k, b+r+k], fill=cc+(255,))
        p.d.ellipse([a-r+5*u, b-r+5*u, a+r-5*u, b+r-5*u], outline=cr+(255,), width=2*u); f(a, b)
    seal(255, 320, 62, (150, 58, 42), lambda a, b: i_volcano(p, a-4*q, b+38*q, (110, 62, 50), (250, 150, 50), .56))
    seal(708, 365, 62, (178, 92, 34), lambda a, b: [i_tree(p, a-18*q, b+26*q, 'round', (244, 178, 70), 1.5), i_tree(p, a+20*q, b+30*q, 'round', (226, 110, 48), 1.7)])
    seal(1085, 160, 62, (112, 146, 170), lambda a, b: i_castle(p, a, b+34*q, (238, 240, 238), (150, 186, 206), 1.0))
    seal(1262, 455, 62, (84, 140, 92), lambda a, b: [i_mesa(p, a-16*q, b+30*q, 20, 48, (176, 214, 132), (222, 204, 160)), i_mesa(p, a+20*q, b+34*q, 17, 32, (176, 214, 132), (222, 204, 160))])
    seal(225, 690, 62, (58, 96, 56), lambda a, b: i_bigtree(p, a, b+42*q, (134, 176, 92), (156, 110, 70), .72))
    seal(785, 790, 62, (172, 70, 48), lambda a, b: [i_house(p, a-22*q, b+20*q, cr, (214, 120, 70), 1.35), i_house(p, a+22*q, b+20*q, cr, (214, 120, 70), 1.35), i_house(p, a, b+32*q, cr, (226, 150, 80), 1.7)])
    seal(1238, 855, 62, (190, 124, 50), lambda a, b: i_pyr(p, a, b+22*q, (250, 218, 134), .95))
    seal(440, 925, 48, (112, 84, 120), lambda a, b: [i_mtn(p, a+13*q, b+24*q, 24, 44, (206, 190, 206), cr), i_mtn(p, a-13*q, b+27*q, 26, 52, (206, 190, 206), cr)])
    seal(440, 1130, 56, (70, 84, 96), lambda a, b: i_castle(p, a, b+32*q, (210, 206, 190), (94, 112, 160), .92))
    seal(866, 1184, 42, (50, 112, 120), lambda a, b: i_ship(p, a-q, b+20*q, (190, 124, 70), cr, .85))
    for n, x, z in (('화산마을', 255, 408), ('황혼의 숲', 708, 452), ('툰드라', 1085, 248), ('바람마을', 1262, 542), ('엘프마을', 225, 778), ('로비마을', 785, 878), ('사막마을', 1238, 942), ('쌍둥이산', 440, 998), ('늪지대', 440, 1212), ('바다마을', 866, 1358)):
        text(p, x, z, n, F(BAT, 36), cr, ink, 6, 1)
    ribbon(p, 712, 88, TITLE, F(BAT, 56), (190, 74, 48), cr); compass(p, *P(1325, 1230), 58, (190, 74, 48), cr, '북동남서', F(BAT, 28))
    for k, w, c in ((44, 9, (150, 96, 48)), (44, 3, (236, 196, 110)), (60, 2, ink)): p.ln([(k*u, k*u), ((W-k)*u, k*u), ((W-k)*u, (H-k)*u), (k*u, (H-k)*u), (k*u, k*u)], w, c, jit=0)
    save(torn(over(img, p), 91, (30, 22, 18), 8, False), 'D')

def E():   # 청록 산수 두루마리
    pp = paper((224, 202, 158), 105, .2, .07, 2); ink = (48, 42, 38)
    t = tint(dict(plain=(206, 196, 138), volcano=(186, 128, 104), twilight=(220, 158, 98), elf=(116, 150, 112), snow=(236, 236, 230), wind=(132, 172, 150), desert=(230, 202, 140), swamp=(140, 158, 140), twin=(120, 158, 150), sea=(148, 178, 140)))
    g = (.5+.3*noise(H, W, 90, 8, 4))[..., None]; img = np.where(land[..., None], pp*(1-g)+pp*t/212*g, pp)
    img = mix(img, canvas(R['snow'])*.5*land, (244, 242, 234)); yy, xg = np.mgrid[0:H, 0:W].astype(np.float32); img = mix(img, (~land)*.5, (112, 142, 142))
    cw, ch = 46, 15; row = np.floor(yy/ch); best = np.zeros((H, W), np.int8)      # 비늘 물결: 아랫줄 비늘이 위를 덮음
    for dr in (2, 1, 0):
        r0 = row+1+dr; of = (r0 % 2)*cw/2; cx = (np.floor((xg-of)/cw)+.5)*cw+of; d = np.hypot(xg-cx, (yy-r0*ch)*.95); ins = (d < cw/2) & (best == 0)
        best = np.where(ins, np.where((abs(d-cw/2+1.2) < 1.1) | (abs(d-cw*.33) < .7), 2, 1), best)
    img = mix(img, (best == 2)*.34*(~land)*smooth(DSEA, 8, 22), (60, 84, 88)); img = mix(img, np.exp(-DLAND/22)*.4*land, (92, 126, 112)); img = base_lines(img, ink, 2.6, (112, 146, 148), (196, 76, 48))
    p = Pen(ink, 1.9, 5, 1.6); hachure(p, 8, 1.8, (84, 100, 88))
    def shan(x, z, w, h, c, snow=False):   # 겹봉우리: 위는 짙고 아래는 안개처럼 옅게
        a, b = P(x, z); lay = Image.new('RGBA', (int(w*5*u), int(h*1.3*u))); X0, Y0 = w*2.5*u, h*1.2*u; LH, LW = lay.size[1], lay.size[0]; arr = np.zeros((LH, LW, 4), np.float32); gyy, gxx = np.mgrid[0:LH, 0:LW]
        prof = lambda s, hh: hh*np.exp(-(np.abs(s)*1.75)**1.7)
        strokes = []
        for dx, k in ((-.75, .66), (.8, .58), (0, 1)):
            px, hh, ww = X0+dx*w*u, h*k*u, w*.78*u*(k*.5+.5); s = (gxx-px)/ww; top = Y0-prof(s, hh)*(1+.035*np.sin(s*17+x)); m = (np.abs(s) < 1) & (gyy >= top) & (gyy <= Y0); f = np.clip((Y0-gyy)/hh, 0, 1)[..., None]
            cc = np.array((222, 206, 166))*(1-f)+np.where(f > .56, np.array((240, 240, 234)), np.array(c))*f if snow else np.array((222, 206, 166))*(1-f)+np.array(c)*f
            al = np.clip(f[..., 0]*2.2+.1, 0, 1)*255; arr[m] = np.concatenate([cc, al[..., None]], -1)[m]
            ed = m & (gyy-top < 2.6*u) & (np.abs(s) < .72); arr[ed] = (*ink, 255)
            for q0 in (-.34, -.16, .06, .22, .4): y0 = Y0-float(prof(np.array(q0), hh)); strokes.append((k, [(px+ww*q0, y0+3*u), (px+ww*(q0*1.12+.02), y0+hh*.2), (px+ww*(q0*1.3+.01), y0+hh*.36)]))
        lay = Image.fromarray(arr.astype(np.uint8), 'RGBA'); dd = ImageDraw.Draw(lay)
        for k, s in strokes:
            if k == 1: dd.line(s, fill=dk(c, .62)+(255,), width=int(1.4*u))
        p.im.alpha_composite(lay, (max(0, int(a-X0)), max(0, int(b-Y0))))
    J = []; add = lambda z, f, *a: J.append((z, lambda: f(*a))); gr, bl = (72, 124, 104), (70, 108, 136)
    for x, z, w, h in ((935, 100, 30, 52), (1050, 88, 36, 60), (1170, 108, 40, 72), (1265, 170, 38, 66), (1335, 235, 32, 50), (1205, 222, 34, 54), (1380, 290, 22, 36)): add(z, shan, x, z, w, h, bl, True)
    for x, z, w, h in ((1170, 385, 26, 60), (1355, 388, 28, 60), (1262, 462, 48, 92), (1125, 500, 30, 62), (1350, 530, 28, 58), (412, 965, 40, 98), (474, 962, 36, 86), (600, 260, 30, 42), (820, 262, 30, 42), (1085, 590, 24, 32), (640, 640, 26, 32), (540, 560, 22, 28)): add(z, shan, x, z, w, h, gr)
    for x, z, w, h in ((170, 135, 28, 38), (345, 130, 28, 38), (110, 250, 24, 36)): add(z, shan, x, z, w, h, (150, 96, 80))
    wl, rf, th = (238, 224, 190), (62, 70, 78), (176, 68, 46)
    for x, z in scatter(okland & (dens > .13) & ~ell(1250, 455, 180, 130), 19, 11):
        k, c = kind(x, z); add(z, i_tree, p, *P(x, z), k, p.r.choice([(206, 110, 60), (190, 78, 52), (216, 152, 84)]) if c == 'fall' else (106, 138, 100), .9)
    add(332, i_volcano, p, *P(290, 332), (164, 108, 90), (206, 74, 44), 1.1); add(333, i_altar, p, *P(725, 334), wl); add(183, i_castle, p, *P(1110, 182), wl, (92, 122, 146), .95); add(1206, i_castle, p, *P(447, 1212), wl, rf, 1.05)
    add(903, i_pyr, p, *P(1242, 895), (232, 202, 142), 1.1); add(745, i_bigtree, p, *P(255, 750), (96, 136, 98), (140, 110, 84), .98)
    for x, z in HOUSES+VHOUSE[:2]+DHOUSE+SHOUSE: add(z, i_house, p, *P(x, z), wl, rf, 1.0)
    for x, z in scatter(okland & ell(440, 1120, 130, 130), 26, 6): add(z, i_reed, p, *P(x, z), (84, 108, 84))
    run(J); fo = F(GUNG, 29)
    for n, x, z in (('화산마을', 395, 335), ('황혼의숲', 790, 400), ('툰드라', 1058, 262), ('바람마을', 1420, 440), ('엘프마을', 350, 700), ('로비마을', 872, 800), ('사막마을', 1332, 890), ('쌍둥이산', 545, 930), ('늪지대', 340, 1110), ('바다마을', 866, 1190)):
        a, b = P(x, z); hh = len(n)*33*u/2+9*u; p.poly([(a-22*u, b-hh), (a+22*u, b-hh), (a+22*u, b+hh), (a-22*u, b+hh)], (240, 226, 190), 2.2, th)
        for i, c in enumerate(n): p.d.text((a, b-hh+9*u+(i+.5)*33*u), c, font=fo, fill=ink+(255,), anchor='mm')
    a, b = P(712, 92); ft = F(GUNG, 62); p.d.text((a-26*u, b), TITLE, font=ft, fill=ink+(255,), anchor='mm'); sx = a+ft.getlength(TITLE)/2+14*u; p.d.rounded_rectangle([sx-22*u, b-30*u, sx+22*u, b+30*u], 5*u, fill=th+(255,))
    for dy, c in ((-14, '지'), (14, '도')): p.d.text((sx, b+dy*u), c, font=F(GUNG, 25), fill=(244, 228, 194, 255), anchor='mm')
    i_ship(p, *P(1150, 1225), (140, 100, 74), (240, 228, 196), 1.2); compass(p, *P(1340, 1240), 46, th, (240, 226, 190), '북동남서', F(GUNG, 24)); img = np.clip(over(img, p), 0, 255)
    bw = 46; sil = np.array((84, 98, 92), np.float32)*(1+.10*np.sign(np.sin(xg*.42)*np.sin(yy*.42)))[..., None]*(.92+.16*noise(H, W, 60, 7, 3))[..., None]; img = np.where(((yy < bw) | (yy > H-bw))[..., None], sil, img)   # 비단 테
    for y0 in (0, H-22): k = (yy[y0:y0+22]-y0)/22; img[y0:y0+22] = np.array((122, 70, 44), np.float32)*(.45+.95*np.sin(np.pi*k))[..., None]
    for y0 in (bw, H-bw): img[y0-2:y0+2] = (196, 158, 92)
    save(img, 'E')
if __name__ == '__main__':
    for k in sys.argv[1:]: dict(A=A, B=B, C=C, D=Dd, E=E)[k]()
