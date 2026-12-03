"""08-0 건물 도감 그림: 설치 메뉴(목록.json)와 같은 건물마다 비스듬히 내려다본 그림 한 장(설계도 블록 색 = 게임 텍스처 평균색).
출력: Editing/08-0_설치팩/도감/<번호>.png, 도감.json(번호·묶음·이름·크기)
실행: python -I Source/08-0_도감그림.py"""
import os, sys, json, gzip, re, zipfile, io as pyio, importlib.util
from pathlib import Path
import numpy as np
from PIL import Image
WS = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(WS/'Source'))
spec = importlib.util.spec_from_file_location('sp', WS/'Source'/'08-0_설치팩.py')
OUTD = WS/'Editing'/'08-0_설치팩'; DG = OUTD/'도감'; DG.mkdir(exist_ok=True)
SCH = Path(os.path.expandvars(r'%APPDATA%\.minecraft\shader-instance-26.2\config\worldedit\schematics'))
JAR = Path(os.path.expandvars(r'%APPDATA%\.minecraft\versions\26.2\26.2.jar'))
# 설치팩의 읽기 함수만 빌려 씀(파일 앞부분 실행 없이)
src = (WS/'Source'/'08-0_설치팩.py').read_text(encoding='utf-8')
head = src[:src.index('# ---------------------------------------------------------------- 포함 칸')]
head = head.replace("if OUT.parent.exists(): shutil.rmtree(OUT.parent)", "")
ns = {'__file__': str(WS/'Source'/'08-0_설치팩.py')}; exec(compile(head, '08-0_설치팩_head', 'exec'), ns)
# 텍스처 평균색
z = zipfile.ZipFile(JAR); TEX = {}
for nmz in z.namelist():
    if nmz.startswith('assets/minecraft/textures/block/') and nmz.endswith('.png'):
        im = np.asarray(Image.open(pyio.BytesIO(z.read(nmz))).convert('RGBA'), np.float32)[:16]
        a = im[..., 3:]/255
        if a.sum() < 1: continue
        TEX[nmz.split('/')[-1][:-4]] = ((im[..., :3]*a).sum((0, 1))/a.sum(), float(a.mean()))
TINT = {'grass_block': (95, 159, 53), 'short_grass': (95, 159, 53), 'tall_grass': (95, 159, 53), 'fern': (95, 159, 53), 'large_fern': (95, 159, 53),
        'vine': (72, 140, 40), 'water': (50, 90, 200), 'lava': (220, 100, 20), 'lily_pad': (40, 130, 40), 'sugar_cane': (110, 170, 70)}
SUF = ('_stairs', '_slab', '_wall', '_fence_gate', '_fence', '_pressure_plate', '_button', '_trapdoor', '_door', '_wall_sign', '_wall_hanging_sign', '_hanging_sign', '_sign', '_carpet')
CC = {}
def color(name):
    if name in CC: return CC[name]
    n = name.split(':')[-1]; c = None
    if n in TINT: c = np.array(TINT[n], np.float32)
    elif n.endswith('_leaves'):
        c = np.array((60, 120, 40) if n not in ('cherry_leaves', 'azalea_leaves', 'flowering_azalea_leaves', 'pale_oak_leaves') else TEX.get(n, ((180, 120, 140), 1))[0], np.float32)
    else:
        b = n.replace('waxed_', '')
        cands = [b, b+'_top', b+'_side', b+'_front']
        for s in SUF:
            if b.endswith(s):
                base = b[:-len(s)]
                cands += [base, base+'s', base+'_planks', base.replace('brick', 'bricks'), base.replace('tile', 'tiles'), base+'_block', base.replace('_wood', '_log')]
                if s in ('_carpet',): cands += [base+'_wool']
        cands += [b.replace('_wood', '_log'), b+'_block', b+'_planks']
        for k in cands:
            if k in TEX: c = TEX[k][0]; break
        if c is None:
            hit = [k for k in TEX if k.startswith(b)]
            c = TEX[hit[0]][0] if hit else np.array((150, 150, 150), np.float32)
    CC[name] = np.asarray(c, np.float32); return CC[name]
def render(V, keys, maxw=880):
    H, L, W = V.shape
    nm = [k.split('[')[0] for k in keys]
    solid_k = np.array([not (k.endswith(':air') or k.endswith('cave_air') or k.endswith('void_air') or k.endswith('structure_void') or k.endswith('light') or k.endswith('barrier')) for k in nm])
    S = solid_k[V]
    ex = np.zeros_like(S)
    up = np.ones_like(S); up[:-1] = ~S[1:]
    px = np.ones_like(S); px[:, :, :-1] = ~S[:, :, 1:]
    pz = np.ones_like(S); pz[:, :-1, :] = ~S[:, 1:, :]
    vis = S & (up | px | pz)
    y, zz, x = np.nonzero(vis)
    s = max(1, min(4, int(maxw/(W+L))))
    sx = (x - zz + L)*s; sy = ((x + zz)//2 - y + H)*s
    depth = (x + zz + y).astype(np.int64)
    shade = np.where(up[y, zz, x], 1.0, np.where(px[y, zz, x], 0.78, 0.6)).astype(np.float32)
    cols = np.stack([color(keys_) for keys_ in nm])[V[y, zz, x]]*shade[:, None]
    cols *= (0.82+0.18*(y/max(1, H-1)))[:, None]
    Wimg, Himg = int((W+L)*s+s), int(((W+L)//2+H)*s+s*2)
    img = np.full((Himg, Wimg, 3), 245, np.float32)
    zb = np.full((Himg, Wimg), -1, np.int64)
    order = np.argsort(depth, kind='stable')
    for dy in range(s):
        for dx in range(s):
            py, pxx = sy[order]+dy, sx[order]+dx
            ok = (py >= 0) & (py < Himg) & (pxx >= 0) & (pxx < Wimg)
            img[py[ok], pxx[ok]] = cols[order][ok]      # 깊이 순서로 덮어쓰기 = 앞쪽이 마지막
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    bb = Image.fromarray((np.abs(img-245).sum(2) > 3).astype(np.uint8)*255).getbbox()
    if bb: im = im.crop((max(0, bb[0]-6), max(0, bb[1]-6), min(Wimg, bb[2]+6), min(Himg, bb[3]+6)))
    if im.width > maxw: im = im.resize((maxw, int(im.height*maxw/im.width)), Image.LANCZOS)
    return im
MAN = json.load(open(OUTD/'목록.json', encoding='utf-8'))
out = []
for m in MAN:
    if m.get('hide'):
        continue                                                # 14-1: 폐기(숨김) 건물은 도감에서 뺌
    B = ns['load_raya']() if m['stem'] == 'raya' else ns['load_schem'](SCH/f"{m['stem']}.schem")
    im = render(B['V'], B['keys'])
    im.save(DG/f"{m['n']}.png", optimize=True)
    out.append(dict(n=m['n'], g=m['g'], label=m['label'], W=m['W'], L=m['L'], H=m['H'], stem=m['stem']))
    print(m['n'], m['label'], im.size, flush=True)
json.dump(out, open(OUTD/'도감.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('끝', len(out))
