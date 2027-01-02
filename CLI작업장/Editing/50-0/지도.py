"""맵 전체 자리 지도(퍼즐별 색은 쓰지 않고, 언덕·꾸민 곳·새 자리로). python 지도.py <저장>"""
import sys,os,json; H=os.path.dirname(os.path.abspath(__file__)); from PIL import Image,ImageDraw,ImageFont; Image.MAX_IMAGE_PIXELS=None
S=2400; k=S/6000; I=Image.open(H+'/../../../output/월드맵_전체지도/전체지도_20270101.png').convert('RGB').resize((S,S),Image.LANCZOS); d=ImageDraw.Draw(I); sys.path.insert(0,H); from 있는것 import 언덕; f=lambda n:ImageFont.truetype('malgunbd.ttf',n); J=lambda p:json.load(open(f'{H}/../{p}/자리.json',encoding='utf8'))
def 점(v,n,c,r,t=15): x,z=v['곰자리'][0]*k,v['곰자리'][2]*k; d.ellipse((x-r,z-r,x+r,z+r),fill=c,outline=(255,255,255),width=2); n and d.text((x,z),n,font=f(t),fill=(255,255,255),anchor='mm')
for n,v in 언덕().items(): 점(v,n,(60,100,215),15)
for n,v in J('49-0').items(): 점(v,n,(205,95,25),15)
for n,v in J('50-0').items(): 점(v,n,(150,30,110),16,14)
d.rectangle((8,S-136,800,S-8),fill=(250,250,250)); [d.text((20,S-128+i*39),t,font=f(25),fill=c) for i,(t,c) in enumerate((('보라 새로 둔 126곳(57~182)  ·  위가 북쪽',(150,30,110)),('주황 이미 확인해 주신 32곳(25~56)',(205,95,25)),('파랑 언덕에 남긴 12마리(24마리에서 줄임)',(60,100,215))))]; I.save(sys.argv[1],quality=88)
