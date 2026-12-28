import sys,json; sys.path[:0]=['../28-0','../26-0']; from 공통 import *; from 공통 import F as FT
V=np.load('_언덕.npy',mmap_mode='r'); T_=ids(json.load(open('_언덕_이름.json'))); X0,Z0,Y0=2560,2540,-64; TT=C.tables(); COLR=np.array([C.color_of(n) for n in io.REG.names]+[(0,0,0)],np.float32)[T_]
def 위(x0,x1,z0,z1,p,k=1,tree=False,ycut=None,mark=()):
    A=V[:(ycut-Y0 if ycut else None),z0-Z0:z1-Z0,x0-X0:x1-X0]; s=~(TT['air'][T_]|TT['plant'][T_]|(np.zeros_like(TT['tree'][T_]) if tree else TT['tree'][T_]))[A]; h=np.where(s.any(0),A.shape[0]-1-np.argmax(s[::-1],0),0); top=A[h,np.arange(A.shape[1])[:,None],np.arange(A.shape[2])[None]]; g=h.astype(float); gy,gx=np.gradient(g); sh=np.clip(.9-(gx+gy)*.07,.35,1.4)
    rgb=COLR[top]*sh[...,None]; im=Image.fromarray(np.clip(rgb,0,255).astype(np.uint8)).resize((int((x1-x0)*k),int((z1-z0)*k)),0 if k>=1 else Image.BILINEAR); D=ImageDraw.Draw(im); st=20 if k>=3 else 50 if k>=1.5 else 100
    for x in range(-(-x0//st)*st,x1,st): D.line([((x-x0)*k,0),((x-x0)*k,8)],fill='yellow'); D.text(((x-x0)*k+2,2),str(x),fill='yellow',font=FT(13),stroke_width=2,stroke_fill='black')
    for z in range(-(-z0//st)*st,z1,st): D.line([(0,(z-z0)*k),(8,(z-z0)*k)],fill='yellow'); D.text((2,(z-z0)*k),str(z),fill='yellow',font=FT(13),stroke_width=2,stroke_fill='black')
    for i,(x,z) in enumerate(mark): D.ellipse([(x-x0)*k-5,(z-z0)*k-5,(x-x0)*k+5,(z-z0)*k+5],outline='red',width=2); D.text(((x-x0)*k+7,(z-z0)*k-8),str(i),fill='white',font=FT(14),stroke_width=2,stroke_fill='red')
    im.save(p); return h+Y0
def 옆(ax,c,a0,a1,y0,y1,p,k=4):
    A=(V[y0-Y0:y1-Y0,c-Z0,a0-X0:a1-X0] if ax=='x' else V[y0-Y0:y1-Y0,a0-Z0:a1-Z0,c-X0])[::-1]; rgb=COLR[A].copy(); rgb[TT['air'][T_][A]]=(225,235,250); im=Image.fromarray(rgb.astype(np.uint8)).resize(((a1-a0)*k,(y1-y0)*k),0); D=ImageDraw.Draw(im)
    for a in range(-(-a0//20)*20,a1,20): D.text(((a-a0)*k,0),str(a),fill='red',font=FT(13))
    for y in range(-(-y0//10)*10,y1,10): D.text((0,(y1-y)*k-14),str(y),fill='red',font=FT(12))
    im.save(p)
if __name__=='__main__':
    PV='../../Preview/31-3/'; R=[r for r in json.load(open('_언덕_굴.json')) if r['n']>=40][:60]
    위(2560,3960,2540,3960,PV+'_언덕_위.png'); 위(3080,3300,3000,3340,PV+'_언덕_굴터.png',5,mark=[(r['속'][0],r['속'][2]) for r in R])
