"""정본 전체 지도에 새 자리 32·비워 둔 4·언덕 24. python 지도.py <저장>"""
import sys,os,json; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H]; from 곳 import 곳,비움; from PIL import Image,ImageDraw,ImageFont; Image.MAX_IMAGE_PIXELS=None
I=Image.open(H+'/../../../output/월드맵_전체지도/전체지도_20270101.png').convert('RGB').resize((2000,2000),Image.LANCZOS); d=ImageDraw.Draw(I); A=json.load(open(H+'/본/자리.json',encoding='utf8')); B=json.load(open(H+'/../40-1/자리.json',encoding='utf8')); f=lambda n:ImageFont.truetype('malgunbd.ttf',n); k=2000/6000
for v in B.values(): x,z=v['곰자리'][0]*k,v['곰자리'][2]*k; d.ellipse((x-7,z-7,x+7,z+7),fill=(70,110,220),outline=(255,255,255),width=2)
for n,(t,x,z) in 비움.items(): x,z=x*k,z*k; d.ellipse((x-15,z-15,x+15,z+15),fill=(130,130,130),outline=(255,255,255),width=3); d.text((x,z),str(n),font=f(17),fill=(255,255,255),anchor='mm')
for n,v in A.items(): x,z=v['곰자리'][0]*k,v['곰자리'][2]*k; d.ellipse((x-18,z-18,x+18,z+18),fill=(205,95,25),outline=(255,255,255),width=3); d.text((x,z),n,font=f(20),fill=(255,255,255),anchor='mm')
d.rectangle((8,1890,640,1992),fill=(250,250,250)); [d.text((20,1896+i*31),t,font=f(22),fill=(30,30,30)) for i,t in enumerate(('주황 새로 둘 자리 32   (위가 북쪽)','파랑 이미 넣은 언덕 24마리','회색 일부러 비워 둔 네 곳'))]; I.save(sys.argv[1],quality=88)
