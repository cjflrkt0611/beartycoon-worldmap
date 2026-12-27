"""배치도: 화산 속 평면·단면(지금/안), 새벽녘 위에서(지금/안)"""
import sys; sys.path.insert(0,'../26-0'); from 공통 import *; PV8=WS/'Preview/28-0'; col=np.array([C.color_of(n) for n in io.REG.names]+[(0,0,0)],np.float32)
_c=C.color_of; _m={'wheat':(198,170,70),'carrots':(70,130,45),'potatoes':(85,140,55),'beetroots':(95,110,50),'farmland':(95,65,40)}; C.color_of=lambda n:_m.get(n) or _c(n)
def ld(f): d=np.load(f); return ids(d['keys'])[d['v']],(tuple(int(q) for q in d['o']) if 'o' in d else None)

def cm():
    c=np.array([C.color_of(n) for n in io.REG.names]+[(0,0,0)],np.float32)
    for i,n in enumerate(io.REG.names):
        if n in('lava',): c[i]=(255,120,20)
        if n in('shroomlight','ochre_froglight','lantern'): c[i]=(255,225,140)
        if n=='orange_stained_glass': c[i]=(250,190,90)
    for i,n in enumerate(io.REG.names):
        if c[i][0]>150 and c[i][2]>150 and c[i][1]<110 and not n.startswith(('magenta','purple')): c[i]=(60,120,200) if n=='water' else (110,108,104)
    return c
def note(im,L):
    D=ImageDraw.Draw(im)
    for x,y,t in L: D.text((x,y),t,font=F(21),fill='white',stroke_width=4,stroke_fill=(20,20,30),anchor='mm')
    return im
def plan(I,V,c):
    import json; g=np.load('_동굴안_길.npz'); G,RD=g['G'],g['RD']; O=(950,36,995); m=G>0; i,j=np.nonzero(m); q=c[V[(G[m]-36).astype(int),i,j]]; J=I*0+np.array([34,34,38]); J[m]=q*np.clip(.55+(G[m]-50)/50,.55,1.15)[:,None]; J[RD]=J[RD]*.35+np.array([205,190,160])*.65; lv=(V[:20]==ids(['minecraft:lava'])[0]).any(0)&~RD; J[lv]=(255,120,20)
    for x,y,z,f,l in json.load(open('_굴집.json')): a,b=z-O[2],x-O[0]; J[a-1:a+2,b-1:b+2]=(255,205,90)
    for x,y,z in json.load(open('_노점.json')): a,b=z-O[2],x-O[0]; J[a-2:a+3,b-2:b+3]=(225,70,60)
    return J
if sys.argv[1]=='굴':
    N,O=ld('동굴안.npz'); d=np.load('지금_동굴.npz'); A=ids(d['keys'])[d['v']][O[1]+64:O[1]+64+N.shape[0],O[2]-780:O[2]-780+N.shape[1],O[0]-820:O[0]-820+N.shape[2]]; c=cm(); AR_=ids(['minecraft:air'])[0]; k=4; im=[]
    for V,t in((A,'지금'),(N,'안')):
        # 평면: Y80에서 아래로 처음 만나는 블록(위층 바닥 82는 따로)
        cut=88-O[1]; s=V[:cut]!=AR_; hg=cut-1-np.argmax(s[::-1],0); I=c[V[hg,np.arange(V.shape[1])[:,None],np.arange(V.shape[2])[None]]]; sh=np.where(hg==cut-1,.28,np.clip(.45+(hg+O[1]-45)/45,.5,1.15)); I=I*sh[...,None]; I=plan(I,V,c) if t=='안' else I; im.append((t,'평면',Image.fromarray(I.clip(0,255).astype(np.uint8)).resize((V.shape[2]*k,V.shape[1]*k),0)))
        S=V[:,1102-O[2]]; I=c[S]*np.where(S==AR_,1,.8)[...,None]; I[S==AR_]=(46,50,66); im.append((t,'단면',Image.fromarray(I[::-1].clip(0,255).astype(np.uint8)).resize((V.shape[2]*k,V.shape[0]*k),0)))
    w=im[0][2].width; h1=im[0][2].height; h2=im[1][2].height; W=Image.new('RGB',(w*2+10,h1+h2+10),'white')
    P_=lambda x,z:((x-O[0])*k,(z-O[2])*k); Y_=lambda x,y:((x-O[0])*k,(O[1]+N.shape[0]-y)*k)
    note(im[2][2],[(*P_(x,z),t) for t,x,z in(('장터굴',1126,1092),('남동 살림굴',1108,1142),('남쪽 어귀',1062,1150),('대장간굴(큰 화덕)',996,1096),('온천굴',1022,1046),('북쪽 어귀',1080,1036),('남서 살림굴',1014,1146),('윗굴',1126,1050),('돌다리',1068,1078),('용암 못',1070,1104))])
    note(im[3][2],[(*Y_(992,90),'대장간굴'),(*Y_(1126,82),'장터굴'),(*Y_(1070,142),'분화구에서 내리는 용암'),(*Y_(1062,47),'용암 못')])
    for i,(t,q,m) in enumerate(im): label(m,f'{t} · {q}',26); W.paste(m,((i//2)*(w+10),(i%2)*(h1+10)))
    W.save(PV8/'화산속_배치도.png'); print(W.size)
elif sys.argv[1]=='숲':
    im=[]; d=np.load('지금_고목.npz'); A=ids(d['keys'])[d['v'][24:110,40:671,60:680]]; Vs=[(A,'지금')]
    for k in(30,50): N,O=ld(f'솎은숲_{k}.npz'); Vs.append((N[:86],f'나무 {k//10}할 솎음'))
    for V,t in Vs: m=shade(V[:80]).crop((130,130,600,560)).resize((940,860),Image.LANCZOS); label(m,t+' · 위에서(고목 가지 아래만)',26); im.append(m)
    W=Image.new('RGB',(940*3+20,860),'white'); [W.paste(m,(i*950,0)) for i,m in enumerate(im)]; W.resize((1880,573),Image.LANCZOS).save(PV8/'잎새_나무솎기_위에서.png')
else:
    N,O=ld('새벽안.npz'); d=np.load('지금_새벽녘.npz'); A=ids(d['keys'])[d['v'][O[1]+64:O[1]+64+N.shape[0],O[2]-2780:O[2]-2780+N.shape[1],O[0]-2540:O[0]-2540+N.shape[2]]]; im=[]
    for V,t in((A,'지금'),(N,'안')): m=shade(V); m=m.crop((0,30,340,370)).resize((1020,1020),Image.LANCZOS); label(m,t+' · 위에서',26); im.append(m)
    note(im[1],[(630,205,'잔치 천막과 야영 천막촌'),(470,650,'못 둘레 장터'),(165,830,'남서쪽 천막촌')]); W=Image.new('RGB',(2050,1020),'white'); W.paste(im[0],(0,0)); W.paste(im[1],(1030,0)); W.save(PV8/'새벽녘_위에서.png')
