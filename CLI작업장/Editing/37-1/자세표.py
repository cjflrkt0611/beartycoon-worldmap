from 새사람 import *; from 사람그림 import draw,PV; from PIL import Image,ImageDraw,ImageFont; from multiprocessing import Pool
def one(k): b=human(5,자세=k,머리='6e4526',옷='4f6a78',바지='6b5a44',띠='a8442c',**({'뜸':5} if '뜸' in k or k in('날기','떠서참선') else {}),**({'자리':'상자'} if k in('걸터앉','꼬아앉') else {}),손={'들기':'등','읽기':'책','안기':'통','내리치기':'망치','쓸기':'빗자루','기댐':'지팡이','올려봄':'망원경','메기':'도검'}.get(k)); return draw(None,None,b.world(0,0,0,28,1),(0,1.7,6),(0,1.05,0),28,(230,280),ss=2)
if __name__=='__main__':
    K=list(POSE); 
    with Pool(6) as p: L=p.map(one,K,chunksize=2)
    n=9; I=Image.new('RGB',(230*n,300*((len(K)+n-1)//n)),(255,255,255)); d=ImageDraw.Draw(I)
    for i,(k,a) in enumerate(zip(K,L)): I.paste(a,(i%n*230,i//n*300)); d.text((i%n*230+115,i//n*300+278),k,font=ImageFont.truetype('malgun.ttf',16),fill=(0,0,0),anchor='ma')
    I.save(PV/'자세표.png'); print(I.size)
