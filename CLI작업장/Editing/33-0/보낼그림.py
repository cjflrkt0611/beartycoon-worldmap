from PIL import Image, ImageDraw, ImageFont; import os
P='../../Preview/33-0/'; F=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',30)
def bar(t,w): i=Image.new('RGB',(w,48),(28,30,36)); ImageDraw.Draw(i).text((14,5),t,font=F,fill='white'); return i
def stack(L,out,w=1200):
    R=[]
    for t,f in L:
        if t: R.append(bar(t,w))
        i=Image.open(P+f); R.append(i.resize((w,int(i.height*w/i.width))))
    W=Image.new('RGB',(w,sum(i.height for i in R))); y=0
    for i in R: W.paste(i,(0,y)); y+=i.height
    W.save(P+out,quality=88); print(out,W.size)
for f in ('_용암_전','_용암_후','_마을등_전','_마을등_후','_신전옛','_신전새','_분수_전','_분수_후','_입구길1_전','_입구길1_후','_입구길2_전','_입구길2_후','_폐허여섯'): print(f,Image.open(P+f+'.png').size)
stack([('3. 분화구 용암길 · 전','_용암_전.png'),('3. 후 (끊긴 곳을 이음)','_용암_후.png'),('4. 마을 조명 · 전','_마을등_전.png'),('4. 후','_마을등_후.png')],'3-4_화산_전후.jpg')
stack([('7. 용암의 신전 · 전','_신전옛.png'),('7. 후 (곰 얼굴·곰상 없앰)','_신전새.png')],'7_신전_전후.jpg')
stack([('1. 새벽녘 분수 · 전','_분수_전.png'),('1. 후','_분수_후.png'),('2. 유성의 폭포 ① 입구 · 전','_입구길1_전.png'),('2. 후','_입구길1_후.png'),('2. ② 입구 · 전','_입구길2_전.png'),('2. 후','_입구길2_후.png')],'1-2_분수_폭포입구_전후.jpg')
stack([('8·11. 숲마을 새 물길과 고친 길','_숲물길.png'),('','_숲동선.png')],'8-11_숲마을.jpg')
