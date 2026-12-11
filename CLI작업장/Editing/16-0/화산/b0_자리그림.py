# 물 걷을 자리·애매한 자리 확대 모음 그림 (읽기만)
import sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\Editing\16-0\화산')
import hc
from hc import io, L, CAT
rows = {r['id']: r for r in json.load(open(hc.HERE/'물무리_분류.json', encoding='utf8'))}
ids = [int(a) for a in sys.argv[2:]] if len(sys.argv) > 2 else [13, 14, 16, 5, 4, 9, 6, 7, 15, 3, 26, 22, 10, 23, 24, 28, 12]
out = sys.argv[1] if len(sys.argv) > 1 else '물자리_모음'
FS = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 13); FB = ImageFont.truetype(r'C:\Windows\Fonts\malgunbd.ttf', 15)
P = 340
panels = []
for i in ids:
    r = rows[i]
    m = 14
    x0, z0, x1, z1 = r['x0']-m, r['z0']-m, r['x1']+m, r['z1']+m
    w, h = x1-x0+1, z1-z0+1
    if max(w, h) < 60:
        c = ((x0+x1)//2, (z0+z1)//2); x0, x1, z0, z1 = c[0]-30, c[0]+30, c[1]-30, c[1]+30
    V, (RX, RZ) = L.read_box(x0, z0, x1, z1); CAT.refresh()
    sub = V[:, z0-RZ:z1-RZ+1, x0-RX:x1-RX+1]
    t = hc.top_index(~CAT.air[sub]); zz, xx = np.mgrid[0:sub.shape[1], 0:sub.shape[2]]
    top = sub[np.maximum(t, 0), zz, xx]
    g = hc.top_index(CAT.ground[sub] | CAT.art[sub] | CAT.fluid[sub]) - 64
    rgb = np.array([hc.color_of(n) for n in io.REG.names], np.float32)[top]
    gz, gx = np.gradient(g.astype(float)); lam = np.clip(1+(-gx*0.5-gz*0.5)*0.15, 0.45, 1.5)
    rgb = np.clip(rgb*lam[..., None], 0, 255).astype(np.uint8)
    # 2칸 등고선
    gi = g//2; cont = (gi != np.roll(gi, 1, 0)) | (gi != np.roll(gi, 1, 1)); rgb[cont] = (rgb[cont]*0.6).astype(np.uint8)
    k = P/max(rgb.shape)
    im = Image.fromarray(rgb).resize((int(rgb.shape[1]*k), int(rgb.shape[0]*k)), Image.NEAREST)
    cv = Image.new('RGB', (P, P+40), 'white'); cv.paste(im, (0, 40)); d = ImageDraw.Draw(cv)
    d.text((3, 1), f"{i}번 ({r['cx']},{r['cz']}) {r['분류']}", fill='black', font=FB)
    d.text((3, 20), f"물 {r['물칸']}칸 수면 Y{r['수면최고']} 바닥 Y{r['바닥최저']} 둘레 Y{int(np.median(g))}", fill='black', font=FS)
    panels.append(cv)
cols = 4; rws = (len(panels)+cols-1)//cols
sheet = Image.new('RGB', (cols*(P+8), rws*(P+48)), 'white')
for n, p in enumerate(panels): sheet.paste(p, ((n % cols)*(P+8), (n//cols)*(P+48)))
sheet.save(hc.PV/f'화산_{out}.png'); print(sheet.size)
