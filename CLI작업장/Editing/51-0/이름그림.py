"""곰 22종 번호 그림표(이름 짓기 프롬프트에 붙일 그림): python 이름그림.py <저장 png>"""
import sys,os,glob; from PIL import Image,ImageDraw,ImageFont
os.chdir(os.path.dirname(os.path.abspath(__file__))); W,H,C=300,270,6; f=lambda z:ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',z)
S=sorted(glob.glob('곰/*_서.png')); assert len(S)==22; R=-(-22//C); I=Image.new('RGB',(W*C+20,H*R+80),'#f4ead2'); D=ImageDraw.Draw(I)
D.text((24,20),'우르시온의 숨은 곰돌이 22종 — 큰 그림: 서 있을 때, 작은 그림: 숨어 있을 때',font=f(26),fill='#4d422c')
for i,p in enumerate(S):
    x,y=10+i%C*W,70+i//C*H; D.rounded_rectangle((x+5,y+5,x+W-5,y+H-5),12,fill='#fffaf0',outline='#c2a777',width=2)
    for q,b in((p,(x+14,y+46,x+186,y+H-14)),(p.replace('_서','_숨'),(x+190,y+150,x+W-14,y+H-16))):
        m=Image.open(q).convert('RGBA'); r=min((b[2]-b[0])/m.width,(b[3]-b[1])/m.height); m=m.resize((int(m.width*r),int(m.height*r)),Image.LANCZOS); I.paste(m,(int((b[0]+b[2]-m.width)/2),b[3]-m.height),m)
    D.ellipse((x+14,y+12,x+52,y+50),fill='#254f40'); D.text((x+33,y+31),str(i+1),font=f(21),fill='#fff6d6',anchor='mm'); D.text((x+62,y+17),os.path.basename(p).split('_')[1],font=f(21),fill='#4d422c')
I.save(sys.argv[1]); print(I.size)
