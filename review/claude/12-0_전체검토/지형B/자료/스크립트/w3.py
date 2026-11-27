import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render import *
G=load('ground',False); GN=load('gname',False); F=load('fluid',False); LV=load('lava',False); B4=load('biome4',False)
lut=blockcol()
R={k:v for k,v in REG.items()}
def hist_blocks(s):
    land=F[s]<=G[s]; v=GN[s][land]; c=np.bincount(v[v>=0],minlength=len(BL)).astype(float); return c/c.sum()
def hist_h(s):
    land=F[s]<=G[s]; v=G[s][land]; c,_=np.histogram(v,bins=np.arange(40,330,5)); return c/c.sum()
def hist_b(x0,z0,x1,z1):
    b=B4[z0//4:z1//4,x0//4:x1//4]; c=np.bincount(b[b>=0],minlength=len(BI)).astype(float); return c/c.sum()
def js(p,q):
    m=(p+q)/2
    def kl(a,b):
        k=a>0; return float((a[k]*np.log2(a[k]/b[k])).sum())
    return np.sqrt(0.5*kl(p,m)+0.5*kl(q,m))
def emd(p,q): return float(np.abs(np.cumsum(p)-np.cumsum(q)).sum()*5/100)  # 100블록 단위
H={}
for k,(x0,z0,x1,z1) in R.items():
    s=(slice(z0,z1),slice(x0,x1)); H[k]=(hist_blocks(s),hist_h(s),hist_b(x0,z0,x1,z1))
names=list(R); n=len(names)
D=np.zeros((n,n,4))
for i in range(n):
    for j in range(n):
        a,b=H[names[i]],H[names[j]]
        d1,d2,d3=js(a[0],b[0]),min(emd(a[1],b[1]),1.0),js(a[2],b[2])
        D[i,j]=[d1,d2,d3,(d1+d2+d3)/3]
pairs=sorted([(D[i,j,3],names[i],names[j],D[i,j,:3]) for i in range(n) for j in range(i+1,n)])
print('가장 닮은 쌍'); 
for p in pairs[:10]: print(round(p[0],3),p[1],p[2],np.round(p[3],3))
json.dump(dict(names=names,D=D.round(3).tolist(),pairs=[(round(float(p[0]),3),p[1],p[2],[round(float(x),3) for x in p[3]]) for p in pairs]),open(A/'w3.json','w',encoding='utf8'),ensure_ascii=False)
# 카드
CW,CH=330,470
S=Image.new('RGB',(4*CW,3*CH+40),(16,16,16)); d=ImageDraw.Draw(S)
d.text((8,8),'W3 지역 카드: 위에서 본 색(지역 상자, 같은 축척 1px=5블록) · 가운데 동서 단면 실루엣(Y40–320) · 주 지표 팔레트',fill=(255,255,255),font=FN(18))
SC=5
for i,k in enumerate(names):
    x0,z0,x1,z1=R[k]; s=(slice(z0,z1),slice(x0,x1))
    rgb=topcolor_l(G[s],GN[s],F[s],LV[s],lut); im=Image.fromarray(rgb).resize(((x1-x0)//SC,(z1-z0)//SC),Image.LANCZOS)
    if im.width>CW-10 or im.height>250:
        f_=min((CW-10)/im.width,250/im.height); im=im.resize((int(im.width*f_),int(im.height*f_)),Image.LANCZOS)
    X=(i%4)*CW; Y=40+(i//4)*CH
    d.text((X+6,Y+2),f'{k}  [{x0},{z0}]–[{x1},{z1}]',fill=(255,230,120),font=FN(15))
    S.paste(im,(X+5,Y+24))
    # 단면: 지역 상자 안 각 x의 최고 지면 (실루엣: 남쪽에서 본 윤곽)
    prof=np.max(np.where(F[s]<=G[s],G[s],F[s]),axis=0).astype(float)
    pw=CW-12; xs=np.linspace(0,len(prof)-1,pw).astype(int); pr=prof[xs]
    py0=Y+24+258; ph=90
    d.rectangle([X+5,py0,X+5+pw,py0+ph],fill=(150,190,235))
    for c in range(pw):
        hh=int((pr[c]-40)/280*ph); d.line([(X+5+c,py0+ph),(X+5+c,py0+ph-hh)],fill=(70,70,70))
    sea=int((63-40)/280*ph); d.line([(X+5,py0+ph-sea),(X+5+pw,py0+ph-sea)],fill=(40,80,200))
    d.text((X+8,py0+2),f'남쪽에서 본 실루엣 최고 Y{int(prof.max())}',fill=(0,0,0),font=FN(11))
    # 팔레트 막대
    hb=H[k][0]; top=np.argsort(-hb)[:6]; bx=X+5; by=py0+ph+8
    for t in top:
        w=int(hb[t]*pw); d.rectangle([bx,by,bx+w,by+18],fill=tuple(int(c) for c in lut[t])); bx+=w
    d.rectangle([bx,by,X+5+pw,by+18],fill=(90,90,90))
    lab=' · '.join(f'{BL[t]} {hb[t]*100:.0f}%' for t in top[:4])
    d.text((X+5,by+21),lab[:60],fill=(220,220,220),font=FN(11))
    hbio=H[k][2]; tb=np.argsort(-hbio)[:3]
    d.text((X+5,by+37),'바이옴: '+' · '.join(f'{BI[t]} {hbio[t]*100:.0f}%' for t in tb),fill=(180,200,255),font=FN(11))
S.save(FIG/'W3_지역카드.png'); print(S.size)
