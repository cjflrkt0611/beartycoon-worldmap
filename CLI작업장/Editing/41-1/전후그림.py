"""전후 눈높이 비교(왼쪽 지금, 오른쪽 설계)와 가까이 본 그림 모음"""
from PIL import Image
P='../../Preview/41-1/'; O=lambda n:Image.open(P+n).convert('RGB'); a,b=O('눈_멀_전.png'),O('눈_멀.png'); w,h=a.width//2,a.height//2; C=lambda i:((i%2)*w,(i//2)*h,(i%2)*w+w,(i//2)*h+h)
o=Image.new('RGB',(2*w+10,4*h+30),'white')
for i in range(4): o.paste(a.crop(C(i)),(0,i*(h+10))); o.paste(b.crop(C(i)),(w+10,i*(h+10)))
o.save(P+'전후_눈높이.png')
L=[('눈_건.png',0),('눈_건.png',1),('눈_건.png',2),('눈_위2.png',1),('눈_밑.png',0),('눈_고.png',2),('눈_고.png',3),('눈_위2.png',2)]; o=Image.new('RGB',(2*w+10,4*h+30),'white')
for j,(f,i) in enumerate(L): o.paste(O(f).crop(C(i)),((j%2)*(w+10),(j//2)*(h+10)))
o.save(P+'가까이.png')
