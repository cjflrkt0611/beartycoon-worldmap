"""고원만 떼어 네 방향 정면(전 위/후 아래)과 위에서 본 음영(전/후). python g1_정면.py <고원>"""
from 공통 import *
from PIL import Image,ImageDraw,ImageFont
F=lambda s:ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',s)
def run(n,ks=None):
    c=np.load(WS/f'QA/22-7/{n}.npz')['c'] ; x0,x1,z0,z1=B[n]; y0=Y[n][0]; m=np.zeros((z1-z0,x1-x0),bool); m[c[:,2]-z0,c[:,0]-x0]=True; m=ndi.binary_fill_holes(ndi.binary_closing(np.pad(m,30),iterations=20))[30:-30,30:-30]; m=ndi.binary_dilation(m,iterations=4)
    A,N=get(n,'전'),get(n,'후'); T=C.tables(); col=np.array([C.color_of(q) for q in io.REG.names]+[(0,0,0)],np.float32); zz,xx=np.nonzero(m); sl=np.s_[:,zz.min():zz.max()+1,xx.min():xx.max()+1]; ims={}
    for w,V in (('전',A),('후',N)):
        s=(sol(V)|T['fluid'][V])&m[None]; V=V[sl]; s=s[sl]
        for k in 'NSWE':
            a,b=(V,s) if k in 'NS' else (V.transpose(0,2,1),s.transpose(0,2,1))
            if k in 'SE': a,b=a[:,::-1],b[:,::-1]
            hit=b.any(1); d=np.where(hit,np.argmax(b,1),b.shape[1]).astype(float); gy,gx=np.gradient(d); sh=np.clip(.8-np.clip(gx,-4,4)*.1+np.clip(gy,-3,3)*.1,.3,1.25)*np.clip(1-(d-ndi.minimum_filter(d,(1,11)))*.03,.45,1); yy,x_=np.mgrid[:d.shape[0],:d.shape[1]]
            p=col[a[yy,np.clip(d,0,b.shape[1]-1).astype(int),x_]]*sh[...,None]; p[~hit]=(150,190,235); p=p[::-1][20:]
            if k in 'NE': p=p[:,::-1]
            ims[k,w]=Image.fromarray(np.clip(p,0,255).astype(np.uint8))
        h=topy(sol(V)); i=np.indices(h.shape); gy,gx=np.gradient(h.astype(float)); p=col[V[h,i[0],i[1]]]*np.clip(.9+np.clip(gx+gy,-6,6)*.08,.35,1.3)[...,None]; ims['위',w]=Image.fromarray(np.clip(p,0,255).astype(np.uint8))
    for a,b in (('N','S'),('W','E')):
        W=max(ims[a,'전'].width,ims[b,'전'].width); H=ims[a,'전'].height; o=Image.new('RGB',(W,(H+4)*4),'white')
        for j,(k,w) in enumerate(((a,'전'),(a,'후'),(b,'전'),(b,'후'))): o.paste(ims[k,w],(0,j*(H+4))); ImageDraw.Draw(o).text((5,2+j*(H+4)),f'{n} {dict(N="북",S="남",W="서",E="동")[k]}쪽에서 {w}',font=F(16),fill='black',stroke_width=2,stroke_fill='white')
        o=o.resize((int(o.width*1.8),int(o.height*1.8)),0) if o.width<700 else o; o.save(OUT/f'정면_{n}_{a}{b}.png')
    a,b=ims['위','전'],ims['위','후']; o=Image.new('RGB',(a.width*2+6,a.height),'white'); o.paste(a,(0,0)); o.paste(b,(a.width+6,0)); o.save(OUT/f'위_{n}.png'); print(n,o.size,'왼쪽 위 좌표',xx.min()+x0,zz.min()+z0)
for n in sys.argv[1:]: run(n)
