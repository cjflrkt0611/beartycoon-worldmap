"""터 고르기 지도: 땅 높이 등고·길·건물·나무줄기 + 좌표 격자(읽기만)"""
import sys; sys.path.insert(0,'../26-0'); from 공통 import *; import json; PV8=WS/'Preview/28-0'
BX={'새벽녘':(2540,3760,2780,3700),'엘프':(840,2400,2700,4200)}; WIN={'새벽녘':(2960,3300,2990,3340),'엘프':(850,1250,2705,3060)}
n=sys.argv[1]; b=BX[n]; w=WIN[n]; d=np.load(f'지금_{n}.npz'); sl=(slice(None),slice(w[2]-b[2],w[3]-b[2]),slice(w[0]-b[0],w[1]-b[0])); V=ids(d['keys'])[d['v'][sl]]; NM=np.array(io.REG.names); T=C.tables()
s=~(T['air'][V]|T['plant'][V]|T['fluid'][V]|T['tree'][V]); nat=s&np.isin(NM[V],['grass_block','dirt','stone','podzol','moss_block','rooted_dirt','coarse_dirt','andesite','cobblestone','mossy_cobblestone','stone_bricks','gravel','mud','tuff','deepslate','cobbled_deepslate','stone_brick_slab','andesite_slab','cracked_stone_bricks','mossy_stone_bricks','polished_andesite','diorite'])
g=np.where(nat[:170].any(0),169-np.argmax(nat[:170][::-1],0),0); S=nat.shape; top=NM[V[g,np.arange(S[1])[:,None],np.arange(S[2])[None]]]
if n=='엘프':
    # 고목 그늘 밑: 뿌리(짙은 참나무)와 땅
    dk=np.isin(NM[V],['dark_oak_wood','dark_oak_log']); g=np.where(nat[:110].any(0),109-np.argmax(nat[:110][::-1],0),0); top=NM[V[g,np.arange(S[1])[:,None],np.arange(S[2])[None]]]; root=dk[40:100].any(0)
im=np.zeros(S[1:]+(3,),np.uint8); im[:]=(120,170,90); h=ndi.gaussian_filter(g.astype(float),1); sh=np.clip(.6+(h-np.percentile(h,2))/(np.percentile(h,98)-np.percentile(h,2)+1)*.6,.5,1.25); im=(im*sh[...,None]).clip(0,255)
road=~np.isin(top,['grass_block','dirt','podzol','moss_block','rooted_dirt','coarse_dirt','stone']); im[road]=(210,205,195)
if n=='엘프': im[root]=(90,55,25)
c=(g//4)%2; ed=(np.diff(g//4,axis=0,prepend=0)!=0)|(np.diff(g//4,axis=1,prepend=0)!=0); im[ed]*=.72
k=4; I=Image.fromarray(im.astype(np.uint8)).resize((S[2]*k,S[1]*k),0); D=ImageDraw.Draw(I)
for e in json.load(open(WS/'QA/22-8/건물재기.json',encoding='utf8')):
    x,y,z=e['자리']; a,q,l=e['크기']; D.rectangle([(x-a/2-w[0])*k,(z-l/2-w[2])*k,(x+a/2-w[0])*k,(z+l/2-w[2])*k],outline=(220,20,20),width=3); D.text(((x-w[0])*k,(z-w[2])*k),e['이름'],font=F(18),fill='white',stroke_width=2,stroke_fill='black',anchor='mm')
for x in range((w[0]+39)//40*40,w[1],40): D.line([((x-w[0])*k,0),((x-w[0])*k,I.height)],fill=(0,0,90),width=1); D.text(((x-w[0])*k+3,2),str(x),font=F(16),fill='white',stroke_width=2,stroke_fill='navy')
for z in range((w[2]+39)//40*40,w[3],40): D.line([(0,(z-w[2])*k),(I.width,(z-w[2])*k)],fill=(0,0,90),width=1); D.text((2,(z-w[2])*k+2),str(z),font=F(16),fill='white',stroke_width=2,stroke_fill='navy')
for z in range((w[2]+19)//20*20,w[3],20):
    for x in range((w[0]+19)//20*20,w[1],20): D.text(((x-w[0])*k,(z-w[2])*k),str(int(g[z-w[2],x-w[0]])-64),font=F(12),fill='yellow',stroke_width=1,stroke_fill='black',anchor='mm')
I.save(PV8/f'_터_{n}.png'); print(n,I.size,dict(zip(*np.unique(top[road],return_counts=True))))
