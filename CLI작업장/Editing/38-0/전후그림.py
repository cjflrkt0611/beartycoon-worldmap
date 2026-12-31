"""고른 층의 전/후 나란히. python 전후그림.py <저장> <번호:층>…  (눈 <저장> <번호:층:방>… 이면 눈높이 후만)"""
from 안보기 import *
if __name__=='__main__':
    e=sys.argv[1]=='눈'; a=sys.argv[2:] if e else sys.argv[1:]; Q=[tuple(map(int,q.split(':'))) for q in a[1:]]
    with Pool(3) as p: R=p.map(눈,[(*q,False) for q in Q],chunksize=1) if e else p.map(층,[(*q,o) for q in Q for o in(True,False)],chunksize=1)
    n=3 if e else 4; w,h=R[0].size; I=Image.new('RGB',(w*n,h*-(-len(R)//n)),(226,238,244)); [I.paste(m,(j%n*w,j//n*h)) for j,m in enumerate(R)]
    if I.width>2400: I=I.resize((2400,I.height*2400//I.width),Image.LANCZOS)
    I.save(a[0],quality=88); print(I.size)
