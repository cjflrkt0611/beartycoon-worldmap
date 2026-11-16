"""07-0A 읽기만: 세이브 판독 그림 — 옮길 칸만(건물 몸체) 위에서 / 동서남북 옆모습 / 눈높이(세이브 원래 지형 포함).
출력 Preview/07-0A_세이브_<이름>_위.png, _옆.png, _눈높이.png
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from PIL import Image
from b70_place import set_magic, set_wind, load_vol
from b70_render import top_view, side_view, raycast, label
WS = Path(__file__).resolve().parents[1]

def sides(S, tag, title, sc=2):
    v = S['vol']; m = S['mask']
    ys = np.nonzero(m.any((1, 2)))[0]; y0, y1 = ys.min(), ys.max()+1
    v = v[y0:y1]; m = m[y0:y1]
    im, _ = top_view(v, S['keys'], sc, solid_mask=m)
    label(im, f'{title} 위에서(위=북) X{S["X0"]}..{S["X0"]+v.shape[2]-1} Z{S["Z0"]}..{S["Z0"]+v.shape[1]-1}', sz=15)
    im.save(WS/f'Preview/07-0A_세이브_{tag}_위.png')
    ims = []
    for f, txt in (('N', '북쪽에서 본 면'), ('S', '남쪽에서 본 면'), ('E', '동쪽에서 본 면'), ('W', '서쪽에서 본 면')):
        s = side_view(v, S['keys'], f, sc, solid_mask=m); label(s, f'{title} {txt} (Y{y0+S["Y0"]}–{y1-1+S["Y0"]})', sz=15); ims.append(s)
    Wd = max(i.width for i in ims); c = Image.new('RGB', (Wd, sum(i.height+4 for i in ims)), (0, 0, 0)); y = 0
    for i in ims: c.paste(i, (0, y)); y += i.height+4
    c.save(WS/f'Preview/07-0A_세이브_{tag}_옆.png')

def eyes(name, vtag, views, tag, title):
    vol, keys, X0, Y0, Z0 = load_vol(name, vtag)
    ims = []
    occ = vol != 0
    for (x, y, z, yaw, pitch, cap) in views:
        if y is None:
            col = occ[:, z-Z0, x-X0]; y = int(np.nonzero(col)[0].max())+Y0+2
        im, _ = raycast(vol, keys, (x, y, z), yaw, pitch, 800, 450, 75, 500, 0.3, (X0, Y0, Z0))
        label(im, f'{title} 눈높이: {cap} (세이브 좌표 {x} {y} {z}, 방향 {yaw})', sz=15); ims.append(im)
    c = Image.new('RGB', (800, len(ims)*454), (0, 0, 0))
    for i, im in enumerate(ims): c.paste(im, (0, i*454))
    c.save(WS/f'Preview/07-0A_세이브_{tag}_눈높이.png')

if __name__ == '__main__':
    which = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if which in ('all', 'm'):
        for p, nm in (('A', '본관+바위'), ('B', '서쪽 수도교'), ('C', '북쪽 마을')):
            S = set_magic(p); sides(S, f'마술학원{p}', f'마술학원 {p} {nm}', 3 if p == 'A' else 2)
        eyes('마술학원', '본체', [(500, None, 1250, 270, -10, '수도교 위에서 학원 정문 쪽(동)'), (700, None, 985, 0, -20, '북쪽 마을에서 학원(남)'),
                                 (540, None, 1340, 225, -14, '남서쪽 낮은 땅에서 바위 절벽과 학원(북동)')], '마술학원', '마술학원')
    if which in ('all', 'w'):
        S = set_wind(False); S['mask'] = S['mask'] | (np.load(WS/'Editing/07-0A_바람_lab.npz')['lab'] > 0) & (S['vol'] != 0)
        sides(S, '바람', '바람의 수도원', 3)
        eyes('바람', '전체', [(0, 140, 140, 180, -6, '남쪽 쌍정자 앞에서 본관(북)'), (-150, 165, -60, 315, -8, '서쪽 하늘에서 본섬(남동)'),
                              (-110, 150, 45, 250, -4, '서쪽 구름다리에서 본섬(동)')], '바람', '바람의 수도원')
    print('ok')
