"""자리 지도(두 지역)와 본체가 땅속에 들어가는지 검사."""
import sys, json; from pathlib import Path
E0 = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(E0/'검토_1212'))
from draw import *
from PIL import ImageDraw
SC = Path(r'C:\Users\처리\AppData\Local\Temp\claude\s\471763884332\scratchpad'); ims = []
for nm, f, D, old, cand in (('기계 무덤', '던전2/던전2_칸.json', (-304, 4, 544), (4742, 3132), [('가 ★', 4434, 3668), ('나', 4882, 2964), ('다', 5402, 3756)]), ('지하 왕묘', '소재다시/영묘던전_칸.json', (1520, -7, -224), (2134, 2722), [('가 ★', 3690, 2494), ('나', 1842, 3054), ('다', 2258, 1950)])):
    d = np.load(SC/f"옮김_{'사막' if nm[0] == '기' else '가운데'}.npz"); H, T, WAT, TR, (X0, Z0), n = d['H'], d['T'], d['WAT'], d['TR'], d['org'], d['N']; C = json.load(open(E0/f, encoding='utf8'))['칸']
    col = np.array([vox.color_of(str(a)) for a in n]); I = col[T]*255; I[WAT] = (63, 118, 200); I[TR] = (45, 95, 40); sh = np.clip(1+(np.gradient(H.astype(float))[0])*.12, .6, 1.3); im = Image.fromarray(np.clip(I*sh[..., None], 0, 255).astype(np.uint8)[::2, ::2]); q = ImageDraw.Draw(im)
    for lb, x, z in [('지금', *old)]+cand:
        a, b = (x-X0)//2, (z-Z0)//2; c = (255, 255, 255) if lb == '지금' else (255, 40, 40); q.rectangle([a-14, b-14, a+14, b+14], outline=c, width=4); q.text((a+19, b-13), f'{lb} ({x}, {z})', fill=(255, 255, 255), font=FT(24), stroke_width=3, stroke_fill=(0, 0, 0))
    ims.append(label(im, f'{nm} 자리')); dx, dy, dz = D
    cols_ = {}
    for p in C: cols_[(p['x'], p['z'])] = max(cols_.get((p['x'], p['z']), -99), p['y'])
    lim = 60 if nm[0] == '기' else 65; cov = [int(H[z+dz-Z0, x+dx-X0])-(min(y, lim)+dy) for (x, z), y in cols_.items() if y <= lim]; print(nm, '본체 열', len(cols_), '땅까지 덮개 최소', min(cov), '2칸 이하', sum(c <= 2 for c in cov), '바닥 Y', min(p['y'] for p in C)+dy)
w = max(i.width for i in ims); o = Image.new('RGB', (sum(i.width for i in ims)+8, max(i.height for i in ims)), 'white'); x = 0
for i in ims: o.paste(i, (x, 0)); x += i.width+8
o.save(PRE/'던전옮김_자리.png'); print(o.size)
