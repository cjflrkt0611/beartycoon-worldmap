"""눈높이 그림 묶음: python g3_눈.py 출력이름 상자 'ex,ey,ez,lx,ly,lz' ...  (각 자리 전/후 나란히)"""
from 공통 import *
from PIL import Image,ImageDraw,ImageFont
o,n=sys.argv[1:3]; V=[get(n,w) for w in '전후']; org=(B[n][0],Y[n][0],B[n][2]); rows=[]
for a in sys.argv[3:]:
    v=list(map(float,a.split(','))); r=[C.eye_img(q,org,tuple(v[:3]),tuple(v[3:]),size=(560,360),fov=80,maxd=230,step=.4) for q in V]; im=Image.new('RGB',(1126,364),'white'); im.paste(r[0],(0,0)); im.paste(r[1],(566,0)); ImageDraw.Draw(im).text((5,3),f'{n} 눈 {a}  전 | 후',font=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',15),fill='black',stroke_width=2,stroke_fill='white'); rows.append(im)
im=Image.new('RGB',(1126,364*len(rows)),'white'); [im.paste(r,(0,364*i)) for i,r in enumerate(rows)]; im.save(OUT/f'눈_{o}.png')
