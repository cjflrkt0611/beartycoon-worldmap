"""섬 넷: 지금 자리(정본 판독)와 12/11 옮기기 전 자리(되돌릴 자리)를 한 그림에. 읽기만."""
import os, sys, json, numpy as np
from pathlib import Path
from multiprocessing import Pool
HERE = Path(__file__).resolve().parent; SRC = HERE.parent/'섬과높이'
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Source'); sys.path.insert(0, str(SRC))
import b31_io as io
import importlib; P = importlib.import_module('p0_공통')
from PIL import Image, ImageDraw, ImageFont
OW = Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치\dimensions\minecraft\overworld\region'))
X0, X1, Z0, Z1 = -512, 6000, 2304, 5888; S = 4
def hm(fn):
    rx, rz = map(int, fn.split('.')[1:3]); raw = (OW/fn).read_bytes(); out = []
    for i in range(1024):
        p = io.payload(raw, i)
        if not p: continue
        r = io.parse(p)[1]; t = r['Heightmaps'][1].get('OCEAN_FLOOR')
        if not t:
            v = io.chunk_volume(r); nm = np.array([n.split(':')[-1] in ('air', 'cave_air', 'water', 'seagrass', 'tall_seagrass', 'kelp', 'kelp_plant', 'bubble_column') for n in io.REG.names])
            so = ~nm[v]; top = np.where(so.any(0), 383-np.argmax(so[::-1], 0), 0)-64
            out.append((rx*32+i % 32, rz*32+i//32, top.astype(np.int32))); continue
        w = np.frombuffer(t[1], '>u8').astype(np.uint64); idx = np.arange(256)
        v = ((w[idx//7] >> ((idx % 7)*9).astype(np.uint64)) & np.uint64(511)).astype(np.int32).reshape(16, 16) - 65
        out.append((rx*32+i % 32, rz*32+i//32, v))
    return out
if __name__ == '__main__':
    W, H = (X1-X0)//S, (Z1-Z0)//S; img = np.full((H, W), -64, np.int32)
    fns = [f'r.{rx}.{rz}.mca' for rx in range(X0//512, X1//512+1) for rz in range(Z0//512, Z1//512+1) if (OW/f'r.{rx}.{rz}.mca').exists()]
    with Pool(10) as pool:
        for res in pool.imap_unordered(hm, fns):
            for cx, cz, v in res:
                x, z = cx*16-X0, cz*16-Z0
                if 0 <= x < X1-X0 and 0 <= z < Z1-Z0: img[z//S:(z+16)//S, x//S:(x+16)//S] = v[::S, ::S]
    rgb = np.zeros((H, W, 3), np.uint8)
    sea = img < 14; d = np.clip((14-img)/40, 0, 1)
    rgb[sea] = (np.stack([30+0*d, 90-50*d, 170-60*d], -1)[sea]).astype(np.uint8)
    l = np.clip((img-14)/120, 0, 1)
    rgb[~sea] = (np.stack([90+120*l, 150+60*l, 70+130*l], -1)[~sea]).astype(np.uint8)
    im = Image.fromarray(rgb).resize((W*2//2, H*2//2)); dr = ImageDraw.Draw(im)
    try: F = ImageFont.truetype('malgun.ttf', 22)
    except Exception: F = None
    IS = P.isl_masks(); A = json.load(open(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\16-0\섬과높이_적용목록.json', encoding='utf8'))
    names = {'버려진': '울라울라', '포니': '포니', '멜레멜레': '멜레멜레', '아칼라': '아칼라'}
    def outline(mask, x0, z0, col, wdt):
        er = mask ^ __import__('scipy.ndimage', fromlist=['x']).binary_erosion(mask, iterations=3)
        zz, xx = np.nonzero(er)
        for x, z in zip((xx+x0-X0)//S, (zz+z0-Z0)//S):
            if 0 <= x < W and 0 <= z < H: dr.point((int(x), int(z)), fill=col)
    for a in A:
        o = IS[a['섬']]; outline(o['mask'], o['x0'], o['z0'], (255, 230, 0), 2)
        cx, cz = P.center(o); dr.text(((cx-X0)//S-40, (cz-Z0)//S), '되돌릴 자리\n' + names[a['섬']], fill=(255, 230, 0), font=F)
        m, x0, z0 = P.placed_mask(o, a['k'], a['tx'], a['tz']); outline(m, x0, z0, (255, 60, 60), 2)
        zz, xx = np.nonzero(m); dr.text(((xx.mean()+x0-X0)//S-40, (zz.mean()+z0-Z0)//S), '지금 ' + names[a['섬']], fill=(255, 80, 80), font=F)
    dr.line([((0-X0)//S, 0), ((0-X0)//S, H)], fill=(255, 255, 255), width=1)
    dr.text((10, 10), '12/14 되돌린 뒤   흰 선 = 맵 서쪽 끝 x=0', fill=(255, 255, 255), font=F)
    out = Path(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Preview\16-0\섬되돌림_뒤.png'); im.save(out); print(out, im.size)
