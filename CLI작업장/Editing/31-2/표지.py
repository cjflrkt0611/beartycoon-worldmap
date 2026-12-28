"""표지.py <나갈 이름> <제목> <칸 수> <그림:글> ... 두 줄 칸 그림 붙이기"""
import sys; from PIL import Image,ImageDraw,ImageFont
out,ti,nc=sys.argv[1],sys.argv[2],int(sys.argv[3]); F=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',26); F2=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',34); it=[a.split('::') for a in sys.argv[4:]]; I=[Image.open(f'../../Preview/31-2/_g_{a}.png').convert('RGB') for a,_ in it]; w,h=I[0].size; R=(len(I)+nc-1)//nc; J=Image.new('RGB',(nc*(w+8)+8,60+R*(h+46)),'white'); D=ImageDraw.Draw(J); D.text((12,8),ti,font=F2,fill='black')
for i,(m,(a,t)) in enumerate(zip(I,it)): x,y=8+i%nc*(w+8),60+i//nc*(h+46); J.paste(m,(x,y+38)); D.text((x+4,y+1),t,font=F,fill='black')
J.save(f'../../Preview/31-2/{out}.png')
