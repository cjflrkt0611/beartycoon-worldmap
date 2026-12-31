"""고른 자리만 세계 안에서 본 계산 그림. python 자리고른그림.py <출력 이름> <번호…>"""
from 자리그림2 import *; from multiprocessing import Pool
def f(n): return shot(GR[n-1],(720,450))
if __name__=='__main__':
    ns=[int(a) for a in sys.argv[2:]]; I=Image.new('RGB',(1440,450*(-(-len(ns)//2)))); d=ImageDraw.Draw(I)
    with Pool(4) as p:
        for i,a in enumerate(p.imap(f,ns)): I.paste(a,((i%2)*720,(i//2)*450)); g=GR[ns[i]-1]; d.text(((i%2)*720+10,(i//2)*450+420),f"{g['번호']}. {g['마을']} · {g['자리']}",font=ImageFont.truetype('malgunbd.ttf',18),fill=(255,255,255),stroke_width=3,stroke_fill=(0,0,0))
    I.save(PV/sys.argv[1]); print(I.size)
