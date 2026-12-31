"""새 사람들을 정본의 실제 자리에 세워 본 그림(읽기만). python 장면.py [번호…]"""
from 사람그림 import *; from 새인물 import C,human; import 새종족그림 as SG, 공용, sys, itertools; from multiprocessing import Pool
io_=__import__('공용').io
import re
FLAT={'언덕','늪','고원'}
LIM={'노을숲':2,}
# 이름: (제목, 가운데 x y z, 사람들(id 또는 (종족,번호)), 거리)
P={'굴뚝':('뭉게굴뚝단지 발전소 옆 짐터',(3174,19,5030),['pokpok',('두더지',1),'ppeolppeol','burya','kkamkkam','hapum','jongjong'],10.5),
 '고원':('휘파람마을 북동 고원',(5452,147,1470),['holhol','ppii','hwii','napul','gojeuneok','hallang','chorong'],10.5),
 '노을숲':('바스락노을숲 꽃봉오리 샘 곁',(2930,4,1290),['basak','banjjak','nz_akari','nz_gensai','nz_shigure','nz_muku','nz_koharu'],10),
 '언덕':('산들바람언덕 따그닥 마구간 옆',(2866,94,3500),['binggeul','teobeok','hill_shep','hill_kite'],7.4),
 '사막':('텁터비사막 황금사장 무덤 앞',(4972,-9,3334),['pukpuk',('모래여우',0),'hilkkeum','swieom','challang',('모래여우',3)],10),
 '설원':('겨울잠설원 썰매 비탈 아래',(3703,50,521),['ssaengssaeng','hoho','snow_scout','euracha_h',('털매머드',0)],10.5),
 '늪':('그믐달마을 필사 공방 둘레',(1975,2,4160),['arisong',('개구리',0),'sagak','ttobak'],8.5)}
def body(k):
    if isinstance(k,str): v=C[k]; return human(v[2][0],**v[2][1]),v[3]
    x=SG.R[k[0]][1][k[1]]; return x[1](**x[2]),x[3]
def one(q):
    title,(cx,cy,cz),L,dist=P[q]; R=34; b=(cx-R,cx+R,cz-R,cz+R,max(-64,cy-16),cy+34); V=rdw(*b); N=np.array(io_.REG.names+['?']).astype(str); nm=N[V]; air=np.vectorize(lambda s: bool(re.search(r'(^|:)(air|cave_air|void_air|short_grass|grass|fern|.*carpet|snow|leaf_litter|.*flower.*|dandelion|poppy|.*petals|light|short_dry_grass|dead_bush|bush)$',s)))(N)[V]; O=(b[0],b[4],b[2]); wet=np.vectorize(lambda s: bool(re.search('water|fence|wall|leaves|_log|_wood|hay|cactus|lily|mangrove_roots',s)))(N)[V]
    if q in FLAT: soil=np.vectorize(lambda s: bool(re.search('grass_block|dirt|mud|moss_block|podzol|path',s)))(N)[V]; top=air.shape[0]-1-np.argmax(~air[::-1],0); wet|=~soil|(np.arange(air.shape[0])[:,None,None]!=top[None])
    def gnd(x,z,lim=0):
        i,j=int(np.floor(x))-O[0],int(np.floor(z))-O[2]
        for d in range(0,(lim or LIM.get(q,1))+1):
            for y in ({cy+d,cy-d}):
                k=y-O[1]
                if air[k,j,i] and air[k+1,j,i] and not air[k-1,j,i] and not wet[k-1,j,i]: return y
    if q in FLAT:   # 둘레 20칸에서 가장 평평한 8×8 자리로 옮김
        H=np.full((49,49),-999)
        for i in range(-24,25):
            for j in range(-24,25): g=gnd(cx+i,cz+j,9); H[i+24,j+24]=-999 if g is None else g
        c=[]
        for i in range(5,44):
            for j in range(5,44):
                h=H[i-5:i+6,j-5:j+6]; g=H[i,j]
                if g>-999: c.append(((abs(h-g)>0).mean()*100+np.hypot(i-24,j-24)*.4,i,j,g))
        _,i,j,g=min(c); cx,cz,cy=cx+i-24,cz+j-24,int(g)
    # 자리: 가운데서 가까운 순, 서로 1.9칸 이상
    B=[body(k) for k in L]; best=None
    for yaw in range(0,360,15):
        a=np.radians(yaw); f=np.array([np.sin(a),np.cos(a)]); s=np.array([f[1],-f[0]]); e=np.array([cx+.5+f[0]*dist,cy+3.1,cz+.5+f[1]*dist]); S=[]; ok=0
        for u,w in sorted(itertools.product(np.arange(-4.6,4.7,.8),np.arange(-3.5,3.6,.9)),key=lambda t:t[0]**2+2.2*t[1]**2):
            x,z=cx+.5+s[0]*u+f[0]*w,cz+.5+s[1]*u+f[1]*w; g=gnd(x,z)
            if g is None or any(np.hypot(x-p[0],z-p[2])<1.7 for p in S) or any(abs(u-p[3])<1.15 for p in S): continue
            if any(not(0<=int(np.floor(y))-O[1]<air.shape[0]) or not air[int(np.floor(y))-O[1],int(np.floor(zz))-O[2],int(np.floor(xx))-O[0]] for t in np.linspace(0,.96,40) for h in(.5,1.6) for xx,y,zz in [e+(np.array([x,g+h,z])-e)*t]): continue
            S.append((x,g,z,u)); 
            if len(S)==len(L): break
        if best is None or len(S)>len(best[0]): best=(S,e,yaw)
    S,e,yaw=best; Bs=[]; ft=[]; r=np.random.default_rng(3)
    if not S: return q,0
    S=sorted(S,key=lambda t:abs(t[3]))
    for (x,y,z,u),(bd,sc) in zip(S,B): Bs+=bd.world(x,y,z,-yaw+float(r.integers(-26,27)),sc); ft.append((x,y,z,.55))
    m=np.mean([[p[0],p[1]+1.05,p[2]] for p in S],0); I=draw(V,O,Bs,e,m,62,(1000,600),title=title,feet=ft); I.save(PV/f'장면_{q}.png'); return q,len(S),len(L),yaw
if __name__=='__main__':
    with Pool(6) as p: print(p.map(one,sys.argv[1:] or list(P),chunksize=1))
