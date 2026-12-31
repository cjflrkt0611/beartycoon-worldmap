"""37-12 여럿이 있던 자리를 한 사람씩 떼고, 몰리거나 건물 안에만 있던 사람을 마을 곳곳으로 흩음(사용자 12/31). 정본은 읽기만.
T: id → (자리 이름, x, z, 하늘 밑, 높이 힌트, 바라볼 곳). 번호: 여럿 자리의 남는 사람(남음)은 그 번호 그대로, 떼어 낸 사람은 171번부터.
python 새자리.py → 새자리.json {id:[x,y,z,yaw]}"""
남음={6:'cheombeong',8:'kkureomi',11:'cheokcheok',14:'jeolttuk',15:'eusseuk',31:'kkutkkut',36:'kkeulkkeul',43:'ttoreu',45:'najik',46:'osun',52:'beolkeok',63:'paengpaeng',86:'holhol',96:'hudeul',97:'deolkeong',100:'deulsseok',105:'yeongcha',115:'bageul',118:'gukja',119:'chikchik',120:'bukjeok',123:'hwalhwal',127:'burya',151:'kkotkkot'}
# 짝으로 남기는 10자리(사용자 "짝을 아예 없애라는 건 아니야, 비율을 조금 줄이자"): 곁에 서되 저마다 다른 번호로 따로 말함. 값 = 짝의 자리가 옮겨졌을 때 곁에 설 간격
짝={'pongdang':('cheombeong',0),'hodeul':('jeolttuk',2.6),'enuri':('kkutkkut',0),'degul':('ttoreu',0),'dosun':('osun',0),'ppii':('holhol',2.8),'eoyeongcha':('yeongcha',0),'hururuk':('gukja',0),'milchirak':('bukjeok',2.2),'pukpuk':('kkotkkot',0)}
T={
# 드르렁들판·새벽녘마을
'kkureomi':('북쪽 천막 장터',3140,3126,1,None,(3150,3118)),
'neugeut':('서남쪽 천막 모닥불',2995,3300,1,None,(2994,3298)),
'ujjul':('길드 회관 문밖',3226,3205,1,None,(3226,3215)),
'jeolttuk':('큰 분수 북쪽 광장',3104,3186,1,None,(3117,3205)),
'sikeun':('동쪽 여관 가는 길',3246,3166,1,None,(3240,3150)),
'kkingkking':('서쪽 들머리 길',2972,3180,1,None,(3010,3190)),
'geukjeok':('연구소 앞길',3041,3270,1,None,(3037,3255)),
# 매마린마을
'teodeol':('마을 남쪽 길가',5259,3172,1,None,(5262,3150)),
# 모락모락마을
'sobok':('산주인 신전 가는 굴길',1002,1118,0,64,(985,1116)),
'kkangkkang':('용암 대장간 올라가는 굴',1067,1170,0,56,None),
'geureong':('볕 드는 마당',1095,1084,0,67,None),
'nogon':('동쪽 아랫굴',1124,1134,0,68,None),
# 소곤잎새마을
'bajjak':('서쪽 들머리',1362,2752,1,None,(1345,2752)),
'boseul':('북쪽 큰 나무 밑',1385,2714,1,None,(1378,2712)),
'chanchan':('서쪽 냇가',1357,2733,1,None,(1366,2745)),
# 그믐달마을
'chalbak':('달조각 나루',2088,4206,1,None,(2070,4206)),
'arisong':('마을 앞 풀밭',1996,4138,1,None,(2005,4130)),
'dudungsil':('널판 길 옆 물가',2044,4182,1,None,(2062,4176)),
'ppyongppyong':('섬 물가',2050,4262,1,None,(2060,4268)),
# 휘파람마을
# 37-13 하늘 제단 둘은 비움(사용자 "하늘 제단에는 엔피씨가 없었으면")
'mungmuk':('남동 고원 순례길 어귀',5417,2130,1,None,(5400,2130)),
'hudeul':('남 고원 별 보는 자리',4985,2284,1,None,(5062,1772)),
'gojeuneok':('서 고원 천막 앞',4462,1950,1,None,(4470,1975)),
# 삐거덕마을
'ppaekkom':('연구소 가는 언덕길',3176,4392,1,None,(3176,4378)),
'kungkung':('남쪽 숲길',3152,4478,1,None,(3149,4470)),
'giut':('시장 남쪽 길',3073,4442,1,None,(3069,4425)),
'wageul':('서쪽 모래밭',2892,4462,1,None,(2880,4462)),
'jjirit':('남쪽 전신탑 문밖',3096,4524,1,None,(3100,4532)),
'chalkak':('자물쇠 집 문밖',3160,4438,1,None,(3158,4430)),
'duribeon':('가운데 언덕길',3052,4478,1,None,(3040,4482)),
# 뭉게굴뚝단지
'burya':('부두 창고 앞길',3104,5190,1,None,(3104,5200)),
'bukjeok':('시장 남쪽 문 앞',3326,5118,1,None,(3326,5108)),
'kkamkkam':('서쪽 전신탑 앞길',2992,5084,1,None,(2980,5086)),
'hapum':('동쪽 다리 건너',3238,5098,1,None,(3260,5096)),
'pokpok':('남쪽 발전소 뒷길',3112,5094,1,None,(3120,5085)),
'kollok':('서쪽 섬 가운데 길',2996,5118,1,None,(2990,5110)),
'euracha':('부두 창고 동쪽 길',3140,5205,1,None,(3125,5196)),
# 텁터비사막
}
def 떼기(G):
    """카드.py가 부름: 여럿 자리를 한 사람씩 나누고 새 자리를 얹음"""
    import json,math,pathlib; Q=json.loads((pathlib.Path(__file__).parent/'새자리.json').read_text(encoding='utf8')); n=len(G)
    def 앞(p): a=math.radians(p[3]); return (p[0]-4*math.sin(a),p[1],p[2]+4*math.cos(a))
    for g in list(G):
        for k in list(g['사람']):
            if g['번호'] in 남음 and k!=남음[g['번호']]:
                n+=1; h=dict(번호=n,마을=g['마을'],자리=T[k][0] if k in T else g['자리'],사람={k:g['사람'].pop(k)},보기=g['보기'],소품=[],가리킴=[]); G.append(h)
    for g in G:
        (k,v),=g['사람'].items()
        if k in Q: g['사람'][k]=(*Q[k],v[4],v[5]); g['자리']=T.get(k if k in T else 짝.get(k,(k,))[0],(g['자리'],))[0]; g['보기']=앞(Q[k])
        if g['번호'] in 남음 or g['번호']>170: g['말']=[dict(때='처음',있음=[],없음=['m_'+k],줌='m_'+k,줄=[]),dict(때='다시',있음=[],없음=[],줌=None,줄=[])]; g['혼잣말']=[]
    w={k:g for g in G for k in g['사람']}
    for k,(a,d) in 짝.items():   # 서로 마주 보지 않고 둘 다 오는 사람 쪽을 봄
        if a in Q or a=='cheombeong': continue
        for u in(k,a): v=w[u]['사람'][u]; e=w[a]['보기']; w[u]['사람'][u]=(*v[:3],round(math.degrees(math.atan2(-(e[0]-v[0]),e[2]-v[2]))),*v[4:])
    a=next(g for g in G if 'cheombeong' in g['사람']); b=next(g for g in G if 'pongdang' in g['사람']); p=a['소품']; a['소품'],b['소품']=p[:2],p[2:]
    a['가리킴']=[('유성의 폭포',4314,1978,'북')]; b['가리킴']=[('매마린마을',5208,3103,'동')]
    b['말'].insert(1,dict(때='두 번째에 한 번',있음=['m_pongdang'],없음=['d_duo'],줌='d_duo',줄=[],선물=('minecraft:cooked_cod','로건이 잡은 제일 큰 생선',1)))
def solve(a):
    from 공용 import np,io,rdw; from 후보자리 import grid; import scipy.ndimage as ND, math
    k,(nm_,x,z,sky,yh,look),P=a; from 걷는땅 import walk; R=30; y0,y1=(yh-14,yh+18) if yh is not None else (-64,320); V=rdw(x-R,x+R,z-R,z+R,y0,y1); nm=np.array(io.REG.names).astype(str); O=(x-R,y0,z-R)
    air,sol,st,ok,L=walk(V,nm); air=air>0; st=(st>0)&(ok>0); sk=~np.flip(np.maximum.accumulate(np.flip(~air,0),0),0); L=np.where(ok,L,-1); e=np.concatenate([L[:,0].ravel(),L[:,-1].ravel(),L[:,:,0].ravel(),L[:,:,-1].ravel()]); c=np.bincount(e[e>=0]); W=L==np.argmax(c)
    bad=np.array([q.endswith(('_leaves','_log','ice','glass','_wool')) or q in('campfire','soul_campfire','fire','lava','magma_block','cactus','sweet_berry_bush','barrel','chest','farmland','hay_block') for q in nm]+[False])[V]; hot=np.array([q in('campfire','soul_campfire','fire','lava','cactus','sweet_berry_bush','water') for q in nm]+[False])[V]
    near=ND.uniform_filter((W&st).astype(np.float32),(3,7,7))*147; G_=W&st&~ND.binary_dilation(hot,np.ones((3,3,3))); G_[1:]&=~bad[:-1]
    if sky: G_&=sk
    B=None
    for y,zz,xx in np.argwhere(G_):
        X,Z=xx+O[0]+.5,zz+O[2]+.5; d=math.hypot(X-x-.5,Z-z-.5)
        if d>16: continue
        n=min([math.hypot(X-p[0],Z-p[2]) for p in P if yh is None or abs(p[1]-y-O[1])<12] or [99]); s=d*.18-min(near[y,zz,xx],40)/9+max(0,14-n)*.6+(abs(y+O[1]-yh)*.35 if yh is not None else 0)
        if B is None or s<B[0]: B=(s,X,int(y)+O[1],Z,int(near[y,zz,xx]),round(d,1),round(n,1))
    if B is None: return k,None,None
    _,X,Y,Z,nr,d,n=B; ey=Y+1.5-O[1]
    def ray(t,m=9):
        for i in range(1,m*4):
            a,b,c=int(ey),int((Z+math.cos(t)*i/4)//1)-O[2],int((X-math.sin(t)*i/4)//1)-O[0]
            if not air[a,b,c]: return i/4
        return m
    best=max(range(0,360,15),key=lambda t:min(ray(math.radians(t+q)) for q in(-15,0,15))+(3.5*math.cos(math.radians(t)-math.atan2(-(look[0]-X),look[1]-Z)) if look else 0))
    return k,[X,Y,Z,(best+180)%360-180],(nr,d,n,nm[V[Y-O[1]-1,int(Z)-O[2],int(X)-O[0]]])
if __name__=='__main__':   # python 새자리.py [id…] : id를 주면 그 사람만 다시 풀어 얹음
    import sys,json,math; from multiprocessing import Pool
    from 카드 import G옛; P={k:v for g in G옛 for k,v in g['사람'].items()}; 
    J=[(k,v,[p[:3] for q,p in P.items() if q not in T]+[(u[1],u[4] or p_[1],u[2]) for q,u in T.items() if q!=k and u[1] for p_ in [P[q]]]) for k,v in T.items() if v[1] and (len(sys.argv)<2 or k in sys.argv[1:])]
    with Pool(7) as p: R=p.map(solve,J,chunksize=1)
    for k,v,i in R: print(k,T[k][0],v,'트임·옮김·이웃·발밑',i)
    Q={k:v for k,v,_ in R}; 
    if len(sys.argv)>1: O=json.load(open('새자리.json',encoding='utf8')); O.update(Q); json.dump(O,open('새자리.json','w',encoding='utf8'),ensure_ascii=False,indent=0); sys.exit()
    for k,(a,d) in 짝.items():   # 옮긴 짝은 곁에(옆으로 d칸, 조금 앞을 보게)
        if d and a not in Q: g=next(g for g in G옛 if a in g['사람']); x,y,z=P[a][:3]; Q[a]=[x,y,z,math.degrees(math.atan2(-(g['보기'][0]-x),g['보기'][2]-z))]
        if a in Q: x,y,z,t=Q[a]; r=math.radians(t); Q[k]=[x+math.cos(r)*d,y,z+math.sin(r)*d,t+18]; Q[a][3]=t-18
        if k=='milchirak': Q[k]=[x+math.sin(r)*d,y,z-math.cos(r)*d,t]; Q[a][3]=t   # 줄 서기: 피트 바로 뒤
    json.dump(Q,open('새자리.json','w',encoding='utf8'),ensure_ascii=False,indent=0)
