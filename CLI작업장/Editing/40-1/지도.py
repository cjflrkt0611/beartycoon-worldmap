"""언덕 24자리 지도 → 본/자리지도.jpg"""
import os; H=os.path.dirname(os.path.abspath(__file__)); os.chdir(H); from PIL import Image,ImageDraw,ImageFont; from 팩 import 자리읽기,번호; 자=자리읽기(); I=Image.open('본/언덕.jpg').convert('RGB').crop((60,220,1500,1260)); d=ImageDraw.Draw(I); F=ImageFont.truetype('malgunbd.ttf',20); f=ImageFont.truetype('malgunbd.ttf',15); C={'졸졸':'#ffb347','살금':'#b39ddb','돌':'#b0bec5','도토리':'#c98d4a','고리':'#ffffff','톡':'#f8bbd0','등불':'#ffe066','풍덩':'#4fc3f7','꽃':'#ff8a80','무늬':'#ff9b4a','배달':'#aed581'}
for i,s in 자.items(): x,z=s['곰자리'][0]-2350-60,s['곰자리'][2]-2450-220; r=15; d.ellipse([x-r,z-r,x+r,z+r],fill=C[s['퍼즐']],outline='black',width=2); d.text((x,z),str(i),font=F if i<10 else f,fill='black',anchor='mm')
W=Image.new('RGB',(1440,1040+190),'#f7f3e8'); W.paste(I,(0,0)); d=ImageDraw.Draw(W)
for k,(i,s) in enumerate(자.items()): x=16+(k//6)*360; y=1052+(k%6)*28; d.ellipse([x,y+2,x+22,y+24],fill=C[s['퍼즐']],outline='black'); d.text((x+11,y+13),str(i),font=f,fill='black',anchor='mm'); d.text((x+30,y+2),f"{s['곰']} · {s['퍼즐']} · {s['곳']}",font=f,fill='#222')
W.save('본/자리지도.jpg',quality=90)
