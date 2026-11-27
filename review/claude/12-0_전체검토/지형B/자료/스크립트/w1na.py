import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render import *
from scipy import ndimage as nd
CROPS={'화산':(1100,1150),'황혼':(2760,1420),'툰드라':(4200,620),'북동설산':(5150,1000),'바람':(4900,1900),'엘프':(990,2860),
 '로비':(3130,3200),'사막':(4900,3450),'쌍둥이산':(1780,3760),'늪':(1790,4420),'바다섬(아칼라·포니)':(3500,4700),'중앙들판':(2900,2250)}
VAN={'jagged':'바닐라 뾰족 봉우리(jagged_peaks)','windswept':'바닐라 바람 언덕·늪(windswept_hills)','badlands':'바닐라 악지·사막(badlands)','darkforest':'바닐라 짙은 숲(dark_forest)','savanna':'바닐라 사바나 고원(savanna_plateau)','amplified':'바닐라 Amplified 세계(jagged_peaks 둘레)'}
def lut_for(blocks):
    global BL
    keep=BL; BL=blocks
    import common; common.BL=blocks; l=blockcol(); common.BL=keep; BL=keep; return l
def metrics(G, land, nat=None):
    G=G.astype(np.float32)
    res={}
    v=G[land]; res['기복(p95-p5)']=int(np.percentile(v,95)-np.percentile(v,5))
    r=G-nd.gaussian_filter(G,6); res['잔굴곡(σ6)']=round(float(r[land].std()),2)
    sl=np.zeros_like(G)
    for dz,dx in ((0,3),(3,0)): sl=np.maximum(sl,np.abs(np.roll(np.roll(G,-dz,0),-dx,1)-G)/3)
    res['경사1↑%']=round(100*float((sl[land]>=1).mean()),1); res['평지(경사<0.15)%']=round(100*float((sl[land]<0.15).mean()),1)
    # 같은 간격 1칸 계단
    eq=0; tot=0
    for A_ in (G, G.T):
        for row in A_[::2]:
            d=np.diff(row); pos=np.nonzero(np.abs(d)==1)[0]; sg=np.sign(d[pos])
            if len(pos)<3: continue
            L=np.diff(pos); same=(sg[1:]==sg[:-1])
            # 사이에 다른 단차 없는 구간만
            for i in range(len(L)-1):
                if same[i] and same[i+1] and 3<=L[i]<=24 and 3<=L[i+1]<=24:
                    tot+=1; eq+= (L[i]==L[i+1])
    res['같은간격계단%']=round(100*eq/max(tot,1),1)
    # 원뿔: 봉우리(반경 40 최고, 둘레보다 25↑)의 방향별 경사 변동
    mx=nd.maximum_filter(G,81); pk=np.argwhere((G==mx)&land&(G-nd.minimum_filter(G,81)>=25)&(nat if nat is not None else True))
    cones=0; npk=0; seen=[]
    for (z,x) in pk:
        if any(abs(z-a)<40 and abs(x-b)<40 for a,b in seen): continue
        seen.append((z,x))
        if z<40 or x<40 or z>=G.shape[0]-40 or x>=G.shape[1]-40: continue
        npk+=1; drops=[]
        for a in np.radians(np.arange(0,360,22.5)):
            zz=int(z+36*np.sin(a)); xx=int(x+36*np.cos(a)); drops.append(G[z,x]-G[zz,xx])
        drops=np.array(drops)
        if drops.min()>0 and drops.std()/drops.mean()<0.2: cones+=1
    res['봉우리']=npk; res['원뿔(방향차<0.2)']=cones
    return res
rows=[]; tiles=[]
lut0=blockcol()
G=load('ground',False); GN=load('gname',False); F=load('fluid',False); LV=load('lava',False)
for nm,(cx,cz) in CROPS.items():
    x0,z0=cx-320,cz-320; s=(slice(z0,z0+640),slice(x0,x0+640))
    g,gn,f,lv=G[s],GN[s],F[s],LV[s]; land=f<=g
    CL=load('cls',False)[s]; m=metrics(g,land,(CL>0)&(CL<8)); m['이름']=nm; m['자리']=[x0,z0]; rows.append(m)
    im=top_img(g,gn,f,lv,lut0,x0,z0,1,ticks=128); tiles.append((nm,im,m))
for k,lab in VAN.items():
    d=np.load(A/'van'/f'{k}.npz'); js=json.load(open(A/'van'/f'{k}.json',encoding='utf8'))
    lt=lut_for(js['blocks']); g=d['ground']; land=d['fluid']<=g
    m=metrics(g,land); m['이름']=lab; m['자리']=d['origin'].tolist(); rows.append(m)
    im=top_img(g,d['gname'],d['fluid'],d['lava'],lt,int(d['origin'][0]),int(d['origin'][1]),1,ticks=128); tiles.append((lab,im,m))
json.dump(rows,open(A/'w1na.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
for r in rows: print(r)
# 그림: 6열
T=330; cols=6; n=len(tiles); rws=(n+cols-1)//cols
S=Image.new('RGB',(cols*T,rws*(T+58)+40),(18,18,18)); d=ImageDraw.Draw(S)
d.text((8,8),'W1-나 언덕 생김새: 우리 맵 지역(640×640블록) vs 바닐라 26.2 새 세계(같은 축척·같은 음영, 위에서 본 지면)',fill=(255,255,255),font=FN(18))
for i,(nm,im,m) in enumerate(tiles):
    X=(i%cols)*T; Y=40+(i//cols)*(T+58)
    S.paste(im.resize((T-6,T-6),Image.LANCZOS),(X+3,Y))
    col=(255,230,120) if nm.startswith('바닐라') else (255,255,255)
    d.text((X+4,Y+T-4),nm,fill=col,font=FN(14))
    d.text((X+4,Y+T+14),f"기복{m['기복(p95-p5)']} 잔굴곡{m['잔굴곡(σ6)']} 경사1↑{m['경사1↑%']}%",fill=(200,200,200),font=FN(12))
    d.text((X+4,Y+T+30),f"같은간격계단{m['같은간격계단%']}% 봉우리{m['봉우리']}·원뿔{m['원뿔(방향차<0.2)']}",fill=(200,200,200),font=FN(12))
S.save(FIG/'W1나_지역_바닐라_비교.png'); print(S.size)
