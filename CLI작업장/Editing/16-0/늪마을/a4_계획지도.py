"""16-0 늪마을 4: 계획용 위 지도(10칸 격자, 물 깊이·땅 높이·인공 블록·흙길). 작업 폴더에만 저장(읽기만)."""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\늪마을')
import m0_공통 as M
W = M.World()
FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 11)
a0, b0, a1, b1 = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); k = int(sys.argv[5]); out = sys.argv[6]
hg = W.hg[b0-W.Z0:b1-W.Z0, a0-W.X0:a1-W.X0]; wet = W.wet[b0-W.Z0:b1-W.Z0, a0-W.X0:a1-W.X0]; tn = W.topname[b0-W.Z0:b1-W.Z0, a0-W.X0:a1-W.X0]
img = np.zeros(hg.shape+(3,), np.float32)
lv = np.clip((hg-64)/12, 0, 1)
img[...] = np.stack([60+150*lv, 120+100*lv, 50+60*lv], -1)
img[wet] = (40, 80, 200)
img[wet & (hg <= 63)] = (25, 50, 160)
img[tn == 'dirt_path'] = (190, 150, 90)
v = W.v[:, b0-W.Z0:b1-W.Z0, a0-W.X0:a1-W.X0]
artid = [i for i, n in enumerate(W.names) if n in ('dark_oak_planks', 'dark_oak_wood', 'mud_brick_slab', 'stone_brick_stairs', 'oak_log', 'oak_leaves')]
art = np.isin(v, artid).any(0); img[art] = (230, 30, 30)
im = Image.fromarray(img.astype(np.uint8)).resize(((a1-a0)*k, (b1-b0)*k), Image.NEAREST)
pad = 30; can = Image.new('RGB', (im.size[0]+pad, im.size[1]+pad), 'white'); can.paste(im, (pad, pad)); dr = ImageDraw.Draw(can)
for x in range((a0//10+1)*10, a1, 10):
    X = pad+(x-a0)*k; dr.line([X, pad, X, can.size[1]], fill=(255, 255, 255) if x % 50 else (0, 0, 0), width=1); dr.text((X-10, 2 if x % 20 else 14), str(x), fill='black', font=FS)
for z in range((b0//10+1)*10, b1, 10):
    Y = pad+(z-b0)*k; dr.line([pad, Y, can.size[0], Y], fill=(255, 255, 255) if z % 50 else (0, 0, 0), width=1); dr.text((0, Y-6), str(z)[2:], fill='black', font=FS)
can.save(out); print(can.size)
