import json,os,sys; import numpy as np; from PIL import Image,ImageDraw,ImageFont,ImageEnhance,ImageFilter
H=os.path.dirname(os.path.abspath(__file__)); os.chdir(H); D=json.load(open('본/새끌림.json',encoding='utf8')); S=json.load(open('본/끌림_있는것.json',encoding='utf8')); z=np.load('본/끌림.npz'); c=np.load('본/새끌림.npz'); k=3.6; W=int(6000/k)
I0=Image.open('../35-0/_위지도_큰판.png').convert('RGB').resize((W,W),Image.LANCZOS); I=ImageEnhance.Color(ImageEnhance.Brightness(I0).enhance(.8)).enhance(.7); d=ImageDraw.Draw(I,'RGBA'); fb=lambda s:ImageFont.truetype('malgunbd.ttf',s)
def dot(x,z_,r,f,o=(20,20,20),w=2): x,z_=x/k,z_/k; d.ellipse((x-r,z_-r,x+r,z_+r),fill=f,outline=o,width=w)
for s in S: dot(s[0],s[1],4,(235,240,245,230),(40,50,60),1)
for t,r,f in(('작은',6,(255,222,89)),('중간',10,(255,145,40)),('큰',16,(226,44,44))): [dot(n['x'],n['z'],r,f) for n in D['새'] if n['크기']==t]
L=dict(산들바람언덕=(3120,2780),드르렁들판=(2240,2960),화끈화끈마운틴=(1000,520),꾸벅나른숲=(760,2480),바스락노을숲=(2720,1060),겨울잠설원=(4700,420),둥실구름고원=(4950,1500),텁터비사막=(4950,4020),쌍둥이산=(1740,3560),그믐달늪지대=(1700,4420),녹슨파도섬=(3060,4220),참방대는물가=(3760,4160),울긋불긋협곡=(3060,5340),살랑꽃화원=(3830,5340))
for n,(x,y) in L.items(): d.text((x/k,y/k),n,font=fb(21),fill=(255,255,255),anchor='mm',stroke_width=4,stroke_fill=(25,30,35))
m=560; J=Image.new('RGB',(W+m+30,W),(247,246,240)); J.paste(I,(0,0)); e=ImageDraw.Draw(J); x0=W+15
e.text((x0,14),'구경거리를 고르게 놓는 안',font=fb(34),fill=(40,38,34)); y=70
cnt={t:sum(n['크기']==t for n in D['새']) for t in('큰','중간','작은')}
for r,f,t in((5,(235,240,245),f'지금 있는 것 {len(S)}곳'),(14,(226,44,44),f'새로: 큰 것 {cnt["큰"]}곳 (높이 24칸쯤, 멀리서 보임)'),(10,(255,145,40),f'새로: 중간 것 {cnt["중간"]}곳 (높이 13칸쯤)'),(7,(255,222,89),f'새로: 작은 것 {cnt["작은"]}곳 (높이 6칸쯤)')): e.ellipse((x0+16-r,y+14-r,x0+16+r,y+14+r),fill=f,outline=(30,30,30),width=2); e.text((x0+42,y),t,font=fb(20),fill=(50,48,44)); y+=36
def heat(cov):
    a=np.full((250,250,3),(150,178,205),np.uint8); q=z['Q']//24; a[q[:,1],q[:,0]]=np.where(cov[:,None],(255,214,92),(70,74,84)); return Image.fromarray(a).resize((m-10,m-10),Image.NEAREST)
y+=16
for t,cv in((f'지금: 구경거리가 보이거나 코앞인 땅 {c["cov"].mean():.0%}',c['cov']),(f'놓은 뒤: {c["cov3"].mean():.0%}',c['cov3'])): e.text((x0,y),t,font=fb(21),fill=(40,38,34)); J.paste(heat(cv),(x0,y+34)); y+=m+40
e.text((x0,y-2),'노랑 = 보이거나 72칸 안, 어두운 색 = 아무것도 안 보임',font=fb(16),fill=(100,94,84)); e.text((x0,y+22),'보이는 거리는 192칸(12청크)으로 계산. 마을 안은 뺌',font=fb(16),fill=(100,94,84))
J.save(sys.argv[1],quality=90); print(J.size,cnt)
