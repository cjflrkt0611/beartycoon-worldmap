"""높이 지도 눈높이 그림(복셀 스페이스): 멀리.py 전|후 → Preview/30-0/_눈_<보기>_<전후>.png"""
import sys; w=sys.argv[1]; sys.argv=['x']; exec(open('위지도.py',encoding='utf8').read().split("if __name__")[0])
X0,X1,Z0,Z1=2560,6100,0,2040; M=load('설원'); W=np.s_[Z0:Z1,X0-2048:X1-2048]; hs=M['hs'][W].astype(np.float32)-64; hg=M['hg'][W].astype(np.float32)-64; nm=M['names']; sf=M['sf'][W]
col=np.array([cof(n) for n in nm],np.float32)
for k in('snow','snow_block','powder_snow'): col[nm==k]=(238,244,250)
for i,n in enumerate(nm):
    if n in('packed_ice','ice','blue_ice'): col[i]=(150,190,240)
    if n.endswith('leaves'): col[i]=(58,92,58) if 'spruce' in n else (140,90,45)
    if n in('grass_block','short_grass','fern','tall_grass','large_fern','bush'): col[i]=(112,150,95)
C0=col[sf].copy(); wa=nm[sf]=='water'; C0[wa]=(62,104,180); h=hs.copy()
if w=='후':
    D=np.load('설계.npz'); s=np.s_[0:1500,3400-X0:5900-X0]; nat,new,m=D['nat'].astype(np.float32),D['new'].astype(np.float32),D['m']; dl=new-nat; tr=(M['tree'][W][s]>0)&m; g=np.hypot(*np.gradient(ndi.gaussian_filter(new,1.2)))
    H=h[s].copy(); K=C0[s].copy(); H[m]=new[m]; snow=np.array((238,244,250),np.float32); rock=np.array((118,120,124),np.float32); r=np.random.default_rng(3).random(new.shape)
    K[m]=snow; bl=(D['bluff']|(g>1.05))&m; K[bl]=rock*(.9+.2*r[bl,None]); K[D['pond']]=(150,190,240)
    ob=(D['obj']|tr)&m; H[ob]=(hs[s]+dl)[ob]; K[ob]=C0[s][ob]; 
    T=np.load('나무자리.npy') if Path('나무자리.npy').exists() else []
    for x,z,t in T:
        y=int(new[z,x-3400]); 
        for a in range(-3,4):
            for b in range(-3,4):
                d=np.hypot(a,b)
                if d<=3.2: zz,xx=z+a,x-3400+b; H[zz,xx]=max(H[zz,xx],y+t*(1-d/4)); K[zz,xx]=(52,84,58)
    h[s]=H; C0[s]=K
gy,gx=np.gradient(ndi.gaussian_filter(h,.7)); n=1/np.sqrt(gx**2+gy**2+1); li=np.clip((-gx*-.55-gy*-.35+.75)*n,0,None); sh=np.clip(.62+.42*li,.5,1.06); CS=np.clip(C0*sh[...,None]*np.array([1,1,1.0]),0,255)
V={'산장 쪽(강 서쪽 눈밭에서)':(3830,640,14,(3740,330),66),'다리에서 동쪽':(4040,850,14,(4850,850),62),'북쪽 산줄기':(4260,455,34,(4230,200),76),'동쪽 산줄기(동해안에서)':(5470,800,45,(4850,900),66),'하늘에서 북쪽':(4300,1480,190,(4300,560),80),'하늘에서 북서쪽':(5700,1250,170,(4850,600),78),'산장 언덕 위에서':(3800,455,6,(4300,760),70),'동쪽 산줄기 한가운데':(4700,850,6,(5000,720),72)}
PW,PH=1200,620; sky=np.linspace(0,1,PH)[:,None,None]*np.array([60,40,14],np.float32)+np.array([150,184,226],np.float32)
from concurrent.futures import ThreadPoolExecutor
def shot(k):
    x,z,up,(tx,tz),fov=V[k]; ey=float(h[max(0,z-Z0),x-X0]) if up<60 else 20; ey+=up+1.6; az=np.arctan2(tz-z,tx-x); f=PW/2/np.tan(np.radians(fov/2)); a=az+np.arctan((np.arange(PW)-PW/2)/f); ca,sa=np.cos(a),np.sin(a); fix=np.cos(a-az); pit=PH*.42 if up<60 else PH*.12
    im=np.broadcast_to(sky,(PH,PW,3)).astype(np.float32).copy(); yb=np.full(PW,PH); t=1.; hp=None; rows=np.arange(PH)[:,None]
    while t<1900:
        px=np.floor(x+ca*t).astype(int)-X0; pz=np.floor(z+sa*t).astype(int)-Z0; ok=(px>=0)&(px<h.shape[1])&(pz>=0)&(pz<h.shape[0]); px=px.clip(0,h.shape[1]-1); pz=pz.clip(0,h.shape[0]-1); H=np.where(ok,h[pz,px]+1,-18); c=np.where(ok[:,None],CS[pz,px],(62,104,180)); sy=(pit+(ey-H)/(t*fix)*f); sy=np.clip(sy,0,PH).astype(int)
        if hp is not None: st=H-hp>1.4; c=np.where(st[:,None],c*.86,c)
        fg=min(1,(t/1500)**1.3)*.62; c=c*(1-fg)+np.array([196,214,234])*fg; w_=sy<yb
        if w_.any():
            lo=sy[w_].min(); hi=yb[w_].max(); mk=(rows[lo:hi]>=sy)&(rows[lo:hi]<yb); im[lo:hi][mk]=np.broadcast_to(c,(hi-lo,PW,3))[mk]; yb=np.minimum(yb,sy)
        hp=H; t+=max(.45,t*.0022)
    I=Image.fromarray(im.clip(0,255).astype(np.uint8)); ImageDraw.Draw(I).text((12,8),f'{"지금" if w=="전" else "시안"} - {k}',font=F(24),fill='white',stroke_width=3,stroke_fill='black'); I.save(WS/f'Preview/30-0/_눈_{list(V).index(k)}_{w}.png')
if __name__=='__main__':
    q=np.s_[0:1500,3380-X0:5900-X0]; Image.fromarray(CS[q].astype(np.uint8)).resize((1260,750),Image.LANCZOS).save(WS/f'Preview/30-0/_위_{w}.png')
    with ThreadPoolExecutor(4) as ex: list(ex.map(shot,V))
