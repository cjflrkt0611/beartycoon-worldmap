# 안4 확정 자리 위에서 본 전/후(엘프 서쪽~늪 서쪽 해안 확대) → Preview/16-0/섬과높이_안4_확대.png
import sys, json, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import importlib; F = importlib.import_module('f1_배치그림')
P = F.P; IS = F.IS; FN = F.FN; BX, BZ = F.BX, F.BZ
A4 = json.load(open(HERE/'안4_확정.json', encoding='utf8')); moves = [A4['멜레멜레'], A4['아칼라']]
x0, z0, x1, z1 = -60, 3300, 1500, 5100
a, b = F.px(x0, z0); c, d = F.px(x1, z1)
before = Image.fromarray(F.BASE[b:d, a:c]); after = Image.fromarray(F.render(moves, border=(0, 0, 6000, 6000))[b:d, a:c])
def deco(im, title, sub, show):
    cv = Image.new('RGB', (im.width, im.height+70), 'white'); cv.paste(im, (0, 70)); dr = ImageDraw.Draw(cv)
    dr.text((8, 4), title, fill=(0, 0, 0), font=FN(22, True)); dr.text((8, 38), sub, fill=(80, 80, 80), font=FN(15))
    def P2(x, z): return ((x-BX)/2-a, (z-BZ)/2-b+70)
    for x in range(0, 1501, 100):
        u, _ = P2(x, 0); dr.line([(u, 70), (u, cv.height)], fill=(255, 255, 255) if x % 500 == 0 else (140, 140, 140))
        if x % 500 == 0: dr.text((u+3, 72), f'x{x}', fill=(255, 255, 255), font=FN(13, True), stroke_width=2, stroke_fill=(0, 0, 0))
    for z in range(3300, 5101, 100):
        _, v = P2(0, z); dr.line([(0, v), (cv.width, v)], fill=(255, 255, 255) if z % 500 == 0 else (140, 140, 140))
        if z % 500 == 0: dr.text((3, v+2), f'z{z}', fill=(255, 255, 255), font=FN(13, True), stroke_width=2, stroke_fill=(0, 0, 0))
    u, _ = P2(0, 0); dr.line([(u, 70), (u, cv.height)], fill=(255, 60, 60), width=3)
    dr.text((u+4, 96), '경계 x0', fill=(255, 90, 90), font=FN(14, True), stroke_width=2, stroke_fill=(0, 0, 0))
    for nm, x, z in (('쌍둥이산', 1790, 3785),):
        p = P2(x, z); dr.ellipse([p[0]-5, p[1]-5, p[0]+5, p[1]+5], fill=(255, 40, 40)); dr.text((p[0]-80, p[1]-12), nm, fill=(255, 255, 255), font=FN(16, True), stroke_width=3, stroke_fill=(0, 0, 0))
    if show:
        for m in moves:
            cx, cz = P.center(IS[m['섬']]); p = P2(cx+m['dx'], cz+m['dz'])
            dr.text((p[0]-60, p[1]-12), f"{m['섬']} ({m['회전']}°)", fill=(255, 255, 255), font=FN(17, True), stroke_width=3, stroke_fill=(0, 0, 0))
    return cv
L_ = deco(before, '지금', '엘프 남서~늪 서쪽 바다(섬 없음)', False)
M, A = A4['멜레멜레'], A4['아칼라']
R_ = deco(after, '안4 확정: 멜레멜레·아칼라 옮긴 뒤', f"본토 받침까지 {M['본토까지']}·{A['본토까지']}칸, 두 섬 몸통 사이 {A4['두섬사이_z']}칸 · 1점=2칸, 격자 100칸", True)
sheet = Image.new('RGB', (L_.width*2+10, L_.height), 'white'); sheet.paste(L_, (0, 0)); sheet.paste(R_, (L_.width+10, 0))
out = F.OUT/'섬과높이_안4_확대.png'; sheet.save(out); print(out)
