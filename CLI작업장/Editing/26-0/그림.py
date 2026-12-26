"""그림.py 대상 이름 번호 → 한 장씩(여러 개를 나란히 돌림)"""
import sys; from 공통 import *; import 눈그림 as E
E.VW['쌍둥이'] += [('북쪽 물동굴 입구', (1800, -8, 3625), (1794, 0, 3690)), ('남쪽 물동굴 입구', (1786, -6, 4006), (1786, 2, 3940)), ('안부 위', (1798, 128, 3730), (1790, 110, 3800)), ('물동굴 속(옛 제단 자리)', (1788, -10, 3822), (1772, -6, 3880)), ('물동굴 속 북쪽', (1808, -8, 3700), (1797, -10, 3765)), ('서남 분지 테두리', (1650, 150, 3930), (1765, 80, 3840))]
if __name__ == '__main__':
    box, nm, i = sys.argv[1], sys.argv[2], sys.argv[3]; V = snap(box) if nm == '지금' else load(nm)[0]
    if i == '위': c = (400, 300, 1160, 1150) if box == '쌍둥이' else None; im = shade(V); im = im.resize((im.width*2, im.height*2), 0); (im.crop(c) if c else im).save(PV/f'{box}_{nm}_위.png')
    else: 
        for j in i.split(','): j = int(j); E.views(box, V, [E.VW[box][j]])[0].save(PV/f'{box}_{nm}_{j}.png')
