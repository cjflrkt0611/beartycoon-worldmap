import sys, os, importlib.util
H = r'C:\Users\처리\Desktop\베어타이쿤 월드맵\review\claude\07-2_마을건축'; sys.path.insert(0, H)
import pipe09, designs09, schemlib, central
from PIL import Image, ImageDraw, ImageFont
SP = sys.argv[1]
spec = importlib.util.spec_from_file_location('central_v3', SP + '/central_v4.py'); c3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(c3)
e = [x for x in designs09.all_designs() if x[1] == 'cen_giant_bones'][0]
out = []
for nm, fn in (('4차', c3.cen_giant_bones), ('5차', central.cen_giant_bones)):
    b, rr = pipe09.build((e[0], e[1], e[2], fn))
    xs = [k[0] for k in b.b]; ys = [k[1] for k in b.b]; zs = [k[2] for k in b.b]
    fl = len(b.floating()) if hasattr(b, 'floating') else -1
    print(nm, 'x', max(xs) - min(xs) + 1, 'z', max(zs) - min(zs) + 1, '높이', max(ys) + 1, '뜬', fl, rr)
    p = f'{SP}/bones_{nm}.png'; schemlib.render(b.b, p, f'거인 뼈 {nm}', 6); out.append(p)
ims = [Image.open(p) for p in out]; W = max(i.width for i in ims)
cv = Image.new('RGB', (W, sum(i.height for i in ims)), 'white'); y = 0
for i in ims: cv.paste(i, (0, y)); y += i.height
cv.save(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\review\claude\15-0_가운데들\cen_giant_bones_전후.png')
