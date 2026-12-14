"""2호 그림 넷: Preview/16-0/던전새2_평면.png · _단면.png · _입구전후.png · _안.png  (읽기만)"""
import sys; sys.dont_write_bytecode = True
import json; from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent; WS = HERE.parents[3]; sys.path.insert(0, str(WS/'Source')); sys.path.insert(0, str(HERE.parents[1]/'나무섬흙'))
import b31_io as io, b94_lib as L, vox
PV = WS/'Preview/16-0'; FT = lambda s: ImageFont.truetype('C:/Windows/Fonts/malgun.ttf', s)
D = json.load(open(HERE/'설계.json', encoding='utf8'))
C = json.load(open(HERE/'던전새2_칸.json', encoding='utf8'))['칸']
X0, Z0, X1, Z1 = 4352, 3584, 4543, 3759
V0, (ox, oz) = L.read_box(X0, Z0, X1, Z1)
V = V0.copy()
for c in C:
    n, pr = (c['후'][:-1].split('[', 1) if '[' in c['후'] else (c['후'], ''))
    V[c['y']+64, c['z']-oz, c['x']-ox] = io.REG.get(n, **dict(kv.split('=') for kv in pr.split(',') if kv))
NM = io.REG.names
vox.BASE.update({'cut_sandstone': (.86, .80, .58), 'smooth_sandstone': (.88, .83, .62), 'chiseled_sandstone': (.80, .72, .50), 'sandstone': (.84, .78, .56), 'sandstone_stairs': (.84, .78, .56), 'sandstone_wall': (.80, .74, .52),
                 'waxed_oxidized_cut_copper': (.32, .62, .52), 'waxed_weathered_cut_copper': (.42, .60, .45), 'waxed_oxidized_copper': (.30, .60, .50), 'waxed_oxidized_chiseled_copper': (.30, .58, .50), 'waxed_copper_grate': (.70, .45, .30),
                 'ochre_froglight': (1., .9, .55), 'glass': (.75, .88, .92), 'water': (.25, .45, .85), 'iron_door': (.75, .75, .78), 'iron_trapdoor': (.7, .7, .72), 'red_terracotta': (.62, .27, .2), 'decorated_pot': (.65, .38, .28),
                 'chest': (.6, .42, .2), 'jukebox': (.45, .3, .2), 'suspicious_sand': (.92, .84, .55), 'stone_pressure_plate': (.6, .6, .6), 'piston': (.55, .5, .4), 'gold_block': (.95, .8, .2), 'blast_furnace': (.4, .4, .42), 'smithing_table': (.35, .25, .2),
                 'smooth_sandstone_slab': (.88, .83, .62), 'acacia_wall_sign': (.75, .45, .25), 'ladder': (.6, .45, .25), 'stone_button': (.55, .55, .55), 'lever': (.5, .5, .5)})
COL = np.array([vox.color_of(n) for n in NM]+[(0, 0, 0)]*4)
def col(n): return COL[n]
# ---------- 1 평면 ----------
S = 7; ROOMN = {k: (r['이름'], r['층'], r['상자']) for k, r in D['ROOMS'].items()}
def plan(ys, title, lv):
    xa, xb, za, zb = 4398, 4479, 3620, 3709
    im = Image.new('RGB', ((xb-xa+1)*S, (zb-za+1)*S+28), (30, 30, 30)); d = ImageDraw.Draw(im)
    for x in range(xa, xb+1):
        for z in range(za, zb+1):
            n = NM[V[ys+64, z-oz, x-ox]]; nb = NM[V[ys-1+64, z-oz, x-ox]]
            if n in ('air', 'cave_air'):
                c = (235, 228, 205) if nb not in ('air', 'cave_air', 'water') else (120, 150, 200) if nb == 'water' else (70, 80, 125)
            elif n == 'water': c = (60, 110, 210)
            else: c = tuple(int(v*255*.55) for v in col(V[ys+64, z-oz, x-ox]))
            if n in ('iron_door',): c = (220, 40, 40)
            if n in ('stone_pressure_plate',): c = (150, 150, 150) if (x-4463, 3639-z) not in {tuple(r) for r in D['RIGHT']} else (200, 80, 60)
            if n in ('chest', 'decorated_pot', 'jukebox', 'suspicious_sand'): c = (240, 170, 40)
            if n in ('stone_button', 'lever'): c = (250, 60, 200)
            if n == 'ladder': c = (150, 100, 40)
            d.rectangle([(x-xa)*S, (z-za)*S+28, (x-xa+1)*S-1, (z-za+1)*S+27], fill=c)
    for k, (nm, l, b) in ROOMN.items():
        if l != lv or k == 'sc1': continue
        cx, cz = (b[0]+b[1])/2, (b[4]+b[5])/2
        if k == 'top': cz = b[5]-1
        d.text(((cx-xa)*S, (cz-za)*S+28), nm, fill=(0, 0, 0), font=FT(13), anchor='mm', stroke_width=2, stroke_fill=(255, 255, 255))
    d.text((6, 4), title, fill=(255, 255, 255), font=FT(16)); return im
P = [plan(58, '1층 (서는 Y58, 위 = 북)', 1), plan(48, '2층 (서는 Y48)', 2), plan(36, '3층 (서는 Y36)', 3)]
W = sum(p.width for p in P)+20; H = P[0].height+240
im = Image.new('RGB', (W, H), (30, 30, 30)); x = 0
for p in P: im.paste(p, (x, 0)); x += p.width+10
d = ImageDraw.Draw(im)
T = ['2호 기계 무덤(새 개념): 밝은 칸 = 걷는 바닥, 남색 = 밑이 빈 곳(물구덩이·떨어지는 구멍), 빨강 = 철문, 분홍 = 단추·레버, 주황 = 상자·항아리·소리통, 파랑 = 물(떨어지는 곳), 붉은 판 = 피스톤 복도 바른 길, 갈색 = 사다리',
     '고리 ① 들머리 → 저울방 → (바닥 열려 떨어짐) 도르래 방 → 북 문 → 톱니 홀 동쪽 문 → 다리 → 서쪽 턱 사다리 → 윗난간 → 들머리',
     '고리 ② 톱니 홀 → (다리 남북) 모래시계 방 → (모래 흘러 떨어짐) 모래 늪 바닥 → 큰 기관 → 관리인 방 → 도르래 승강기 → 도르래 방 → 톱니 홀',
     '고리 ③ 들머리 → 풍로실 → 바람 구멍 → (뛰어내림) 부품 창고 → 북 문 → (다리 남북) 톱니 홀 → 윗난간 → 들머리',
     '지름길(한쪽에서만 처음 엶) ⓐ 도르래 승강기(관리인 방 레버) ⓑ 도르래 방 북 문(도르래 방 단추) ⓒ 관 뒤 굴 → 들머리 문(굴 쪽 단추)',
     '잠긴 문: 피스톤 복도 끝 문(판 길) → 서쪽 문(관리인 열쇠, 3층 관리인 방) → 관 계단 → 기계왕의 관(증표)',
     '회전 다리: 처음 동서(서 턱 ↔ 가운데 ↔ 동 턱). 단추 여덟(가운데 기둥 넷·턱 넷) 아무거나 → 남북(북 턱·남 턱)']
for i, t in enumerate(T): d.text((10, P[0].height+10+i*30), t, fill=(240, 240, 240), font=FT(17))
im.save(PV/'던전새2_평면.png'); print('평면', im.size)
if len(sys.argv) > 1 and sys.argv[1] == '평면': sys.exit()
# ---------- 2 단면 ----------
def sec(axis, c, a0, a1, title):
    ya, yb = 30, 84; s = 6; w = (a1-a0+1)*s
    im = Image.new('RGB', (w, (yb-ya+1)*s+24), (30, 30, 30)); d = ImageDraw.Draw(im)
    for a in range(a0, a1+1):
        for y in range(ya, yb+1):
            x, z = (c, a) if axis == 'x' else (a, c)
            n = V[y+64, z-oz, x-ox]; nn = NM[n]
            cc = (200, 225, 245) if nn == 'air' and y >= 69 else (240, 232, 210) if nn in ('air', 'cave_air') else tuple(int(v*255) for v in col(n))
            d.rectangle([(a-a0)*s, (yb-y)*s+24, (a-a0+1)*s-1, (yb-y+1)*s+23], fill=cc)
    d.text((4, 2), title, fill=(255, 255, 255), font=FT(14)); return im
A = sec('x', 4438, 3620, 3709, '남북 단면 x=4438 (왼쪽 = 북, 오른쪽 = 남 탑문): 관 계단·톱니 홀·윗난간·물구덩이·유리 밑 큰 기관·들머리·입구 계단')
B = sec('z', 3660, 4398, 4479, '동서 단면 z=3660 (왼쪽 = 서): 서쪽 턱 사다리·회전 다리(동서)·가운데 기둥·큰 기관·동쪽 굴(2층·3층)')
Cc = sec('z', 3680, 4398, 4479, '동서 단면 z=3680: 풍로실/모래시계 방/모래 늪(서) · 들머리 · 저울방/도르래 방/관리인 방(동), 웅덩이')
im = Image.new('RGB', (max(A.width, B.width), A.height+B.height+Cc.height+20), (30, 30, 30)); im.paste(A, (0, 0)); im.paste(B, (0, A.height+10)); im.paste(Cc, (0, A.height+B.height+20))
im.save(PV/'던전새2_단면.png'); print('단면', im.size)
# ---------- 3·4 눈높이 ----------
air = np.zeros(len(COL), bool)
for i, n in enumerate(NM): air[i] = n in ('air', 'cave_air', 'void_air', 'short_dry_grass', 'tall_dry_grass', 'dead_bush') or n.endswith(('_sign', '_button', 'pressure_plate')) or n in ('lever', 'ladder')
def light(Vv):
    E = np.isin(Vv, [i for i, n in enumerate(NM) if n in ('ochre_froglight', 'lantern')]).astype(np.int16)*15
    T = np.isin(Vv, [i for i, n in enumerate(NM) if air[i] or n in ('water', 'glass', 'iron_door', 'iron_trapdoor', 'chest', 'decorated_pot', 'sandstone_wall', 'sandstone_stairs', 'smooth_sandstone_slab', 'waxed_copper_grate')])
    Lg = E.copy()
    for _ in range(15):
        M = Lg.copy()
        for ax in range(3):
            for sh in (1, -1): M = np.maximum(M, np.roll(Lg, sh, axis=ax)-1)
        Lg = np.where(T, M, Lg); Lg = np.maximum(Lg, E)
    return Lg
def eye(Vv, cam, yaw, pitch, Wd=640, Hh=400, fov=75, far=120, lit=None):
    ylo = -64; a, p = np.radians(yaw), np.radians(pitch); f = np.array([-np.sin(a)*np.cos(p), -np.sin(p), np.cos(a)*np.cos(p)]); r = np.array([-np.cos(a), 0, -np.sin(a)]); u = np.cross(r, f)
    k = np.tan(np.radians(fov/2)); U_, V_ = np.meshgrid(np.linspace(-k*Wd/Hh, k*Wd/Hh, Wd), np.linspace(k, -k, Hh)); Dd = f+U_[..., None]*r+V_[..., None]*u; Dd /= np.linalg.norm(Dd, axis=-1, keepdims=True); Dd = Dd.reshape(-1, 3); Dd[np.abs(Dd) < 1e-9] = 1e-9
    P = np.array([cam[0]-ox, cam[1]-ylo, cam[2]-oz], float); I = np.tile(np.floor(P).astype(int), (len(Dd), 1)); Sg = np.sign(Dd).astype(int); dt = np.abs(1/Dd); T = np.where(Dd > 0, (np.floor(P)+1-P)*dt, (P-np.floor(P))*dt)
    sky = np.array([.70, .82, .95]); out = np.tile(sky if lit is None else np.array([.02, .02, .02]), (len(Dd), 1)); act = np.arange(len(Dd)); sh = np.array([.82, 1., .68]); noise = np.random.default_rng(1).uniform(.92, 1.06, (32, 32, 32))
    wat = [i for i, n in enumerate(NM) if n == 'water']
    for _ in range(int(far*1.9)):
        if not len(act): break
        ax = np.argmin(T[act], 1); t = T[act, ax]; I[act, ax] += Sg[act, ax]; T[act, ax] += dt[act, ax]; ii = I[act]
        ok = (t < far) & (ii[:, 0] >= 0) & (ii[:, 0] < Vv.shape[2]) & (ii[:, 2] >= 0) & (ii[:, 2] < Vv.shape[1]) & (ii[:, 1] >= 0) & (ii[:, 1] < Vv.shape[0]); act, ax, t, ii = act[ok], ax[ok], t[ok], ii[ok]
        b = Vv[ii[:, 1], ii[:, 2], ii[:, 0]]; hit = ~air[b]
        if hit.any():
            q = act[hit]; c = COL[b[hit]]*sh[ax[hit]][:, None]*noise[ii[hit, 0] % 32, ii[hit, 1] % 32, ii[hit, 2] % 32][:, None]
            if lit is not None:
                jj = ii[hit].copy(); jj[np.arange(len(q)), ax[hit]] -= Sg[q, ax[hit]]; lv = lit[jj[:, 1], jj[:, 2], jj[:, 0]]
                em = np.isin(b[hit], [i for i, n in enumerate(NM) if n == 'ochre_froglight']); c = np.where(em[:, None], COL[b[hit]], c*(.25+.75*(lv/15.)**1.1)[:, None])
            g = np.clip(t[hit]/far, 0, 1)[:, None]**1.5*.5; out[q] = c*(1-g)+(sky if lit is None else 0)*g; act = act[~hit]
    return Image.fromarray((np.clip(out.reshape(Hh, Wd, 3), 0, 1)*255).astype(np.uint8))
def lab(im, s): d = ImageDraw.Draw(im); d.rectangle([0, 0, im.width, 22], fill=(0, 0, 0)); d.text((4, 2), s, fill=(255, 255, 255), font=FT(14)); return im
def grid(ims, nc):
    w, h = ims[0].size; R = -(-len(ims)//nc); o = Image.new('RGB', (nc*w+(nc-1)*6, R*h+(R-1)*6), (40, 40, 40))
    for i, m in enumerate(ims): o.paste(m, (i % nc*(w+6), i//nc*(h+6)))
    return o
E1 = [lab(eye(V0, (4438.5, 73.6, 3730.5), 180, 6), '전(지금 정본): 옛 2호 입구, 남쪽 25칸에서'), lab(eye(V, (4438.5, 73.6, 3730.5), 180, 6), '후: 사암 탑문(x=4438 거울), 남쪽 25칸에서'),
      lab(eye(V0, (4420.5, 74.6, 3722.5), 220, 8), '전: 남서쪽 비스듬히'), lab(eye(V, (4420.5, 74.6, 3722.5), 220, 8), '후: 남서쪽 비스듬히'),
      lab(eye(V, (4438.5, 72.6, 3703.5), 180, 25), '후: 탑문 홀 안에서 계단 아래로'), lab(eye(V, (4438.5, 72.6, 3712.5), 180, -12), '후: 탑문 앞에서 올려다봄')]
grid(E1, 2).save(PV/'던전새2_입구전후.png'); print('입구')
sub = V[30+64:75+64]
class Off: pass
LT = np.zeros_like(V, dtype=np.int16); LT[30+64:75+64] = light(sub)
VIEWS = [((4428.5, 59.6, 3669.5), 225, 22, '톱니 홀: 윗난간 남서에서(아래 회전 다리 동서·물구덩이)'), ((4437.5, 49.6, 3662.5), 135, 8, '톱니 홀: 가운데 기둥 옆에서 북서'),
         ((4465.5, 49.6, 3641.5), 180, 12, '피스톤 복도: 시작 마당에서 북쪽(판 넷째 줄까지)'), ((4438.5, 37.6, 3668.5), 180, -20, '큰 기관: 남쪽에서(천장 유리 위가 물구덩이)'),
         ((4410.5, 49.6, 3685.5), 180, 15, '모래시계 방: 남쪽에서(모래 더미·원반 상자·모래시계·소리통)'), ((4434.5, 38.1, 3637.5), 180, 10, '기계왕의 관(증표 방)'),
         ((4466.5, 49.6, 3685.5), 180, 30, '도르래 방: 바닥 그림(판 길 단서)과 웅덩이'), ((4468.5, 59.6, 3685.5), 180, 10, '동쪽 저울방: 항아리 넷')]
grid([lab(eye(V, c, yw, pt, lit=LT), t) for c, yw, pt, t in VIEWS], 2).save(PV/'던전새2_안.png'); print('안')
