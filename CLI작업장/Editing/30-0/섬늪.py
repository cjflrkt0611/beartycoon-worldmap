"""높이 지도 눈높이 그림(복셀 스페이스): 멀리.py 전|후 → Preview/30-0/_눈_<보기>_<전후>.png"""
import sys; ARG=sys.argv[:]; w=sys.argv[1]; sys.argv=['x']; exec(open('위지도.py',encoding='utf8').read().split("if __name__")[0])
A=w; X0,X1,Z0,Z1={'섬':(2560,4608,4096,5632),'늪':(1024,2560,3584,5120)}[w]; M=load(w); W=np.s_[0:Z1-Z0,0:X1-X0]; hs=M['hs'][W].astype(np.float32)-64; hg=M['hg'][W].astype(np.float32)-64; nm=M['names']; sf=M['sf'][W]
col=np.array([cof(n) for n in nm],np.float32)
for k in('snow','snow_block','powder_snow'): col[nm==k]=(238,244,250)
for i,n in enumerate(nm):
    if n in('packed_ice','ice','blue_ice'): col[i]=(150,190,240)
    if n.endswith('leaves'): col[i]=(46,84,46) if 'spruce' in n or 'dark' in n else (74,116,52)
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
AFT=len(ARG)>2
if AFT: exec(open('예상.py',encoding='utf8').read())
C0[nm[sf]=='lily_pad']=(70,120,58)
gy,gx=np.gradient(ndi.gaussian_filter(h,.7)); n=1/np.sqrt(gx**2+gy**2+1); li=np.clip((-gx*-.55-gy*-.35+.75)*n,0,None); sh=np.clip(.62+.42*li,.5,1.06); CS=np.clip(C0*sh[...,None]*np.array([1,1,1.0]),0,255)
V={'섬':{'네 섬 한눈에':(3450,5620,260,(3450,4700),84),'녹슨파도섬(서쪽에서)':(2760,4700,62,(3060,4460),64),'물방울개울가':(3690,4760,90,(3690,4420),66),'베른협곡':(3500,5330,110,(3120,5070),62),'꽃바람섬':(3560,5330,100,(3850,5060),62)},'늪':{'늪 한눈에':(1800,5060,230,(1750,4300),84),'서쪽 큰 물(잠긴 마을 자리)':(1530,4330,26,(1640,4190),72),'그믐달마을':(2240,4330,40,(2050,4235),60),'가운데 민둥 언덕':(1640,4560,40,(1760,4420),70),'동쪽 큰 물':(2230,4400,14,(2120,4240),74)}}[A]
PW,PH=1200,620; sky=np.linspace(0,1,PH)[:,None,None]*np.array([60,40,14],np.float32)+np.array([150,184,226],np.float32)
from concurrent.futures import ThreadPoolExecutor
def shot(k):
    x,z,up,(tx,tz),fov=V[k]; ey=float(h[max(0,z-Z0),x-X0]) if up<60 else 20; ey+=up+1.6; az=np.arctan2(tz-z,tx-x); f=PW/2/np.tan(np.radians(fov/2)); a=az+np.arctan((np.arange(PW)-PW/2)/f); ca,sa=np.cos(a),np.sin(a); fix=np.cos(a-az); pit=PH*.42 if up<60 else PH*.12
    im=np.broadcast_to(sky,(PH,PW,3)).astype(np.float32).copy(); yb=np.full(PW,PH); t=1.; hp=None; rows=np.arange(PH)[:,None]
    while t<1900:
        px=np.floor(x+ca*t).astype(int)-X0; pz=np.floor(z+sa*t).astype(int)-Z0; ok=(px>=0)&(px<h.shape[1])&(pz>=0)&(pz<h.shape[0]); px=px.clip(0,h.shape[1]-1); pz=pz.clip(0,h.shape[0]-1); H=np.where(ok,h[pz,px]+1,-18); c=np.where(ok[:,None],CS[pz,px],(62,104,180)); sy=(pit+(ey-H)/(t*fix)*f); sy=np.clip(sy,0,PH).astype(int)
        if hp is not None: st=H-hp>1.4; c=np.where(st[:,None],c*.86,c)
        fg=min(1,(t/(800 if AFT and A=='늪' else 1500))**1.3)*.62; c=c*(1-fg)+np.array([196,214,234])*fg; w_=sy<yb
        if w_.any():
            lo=sy[w_].min(); hi=yb[w_].max(); mk=(rows[lo:hi]>=sy)&(rows[lo:hi]<yb); im[lo:hi][mk]=np.broadcast_to(c,(hi-lo,PW,3))[mk]; yb=np.minimum(yb,sy)
        hp=H; t+=max(.45,t*.0022)
    I=Image.fromarray(im.clip(0,255).astype(np.uint8)); ImageDraw.Draw(I).text((12,8),f'{'예상' if AFT else '지금'} - {k}',font=F(24),fill='white',stroke_width=3,stroke_fill='black'); I.save(WS/f'Preview/30-0/_{A}{'예상' if AFT else '지금'}_{list(V).index(k)}.png')
if __name__=='__main__':
    with ThreadPoolExecutor(4) as ex: list(ex.map(shot,V))

