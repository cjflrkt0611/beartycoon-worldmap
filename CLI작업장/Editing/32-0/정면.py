"""정면.py <이름> x0 x1 z0 z1 y0 y1 <NSEW> [npz]: 벽 정면 그림(가장 앞 단단한 칸, 깊이 음영)"""
from 도구 import *
def face(V,O,s,f=None,sc=2,ymax=None):
    k=~(TT['air']|TT['plant']|TT['tree'])[V]; 
    if s in 'NS': K=k if s=='N' else k[:,::-1]; ax=1
    else: K=k if s=='W' else k[:,:,::-1]; ax=2
    d=np.argmax(K,ax); hit=K.any(ax); W_=V if s in'NW' else (V[:,::-1] if s=='S' else V[:,:,::-1]); t=np.take_along_axis(W_,np.expand_dims(d,ax),ax).squeeze(ax); ct=np.array([CC.C.color_of(n) for n in io.REG.names]+[(0,0,0)],np.float32)[t]; dd=np.where(hit,d,V.shape[ax]).astype(float); gy,gx=np.gradient(dd); gy=np.clip(gy,-4,4); gx=np.clip(gx,-4,4); im=ct*np.clip(.95+.09*gy+.1*gx,.35,1.5)[...,None]; im*=np.clip(1-dd/dd.max()*.35,.4,1)[...,None]; im[~hit]=(150,190,235); im=im[::-1]
    if s in 'NE': im=im[:,::-1]
    I=Image.fromarray(np.clip(im,0,255).astype(np.uint8)).resize((im.shape[1]*sc,im.shape[0]*sc),0); D=ImageDraw.Draw(I); a0=O[0] if s in'NS' else O[2]; n=im.shape[1]
    for q in range((a0//50+1)*50,a0+n,50):
        p=(q-a0) if s in 'SW' else n-(q-a0); D.line([(p*sc,0),(p*sc,8)],fill=(255,255,0)); D.text((p*sc+2,0),str(q),fill=(255,255,0),stroke_width=1,stroke_fill=(0,0,0))
    if f: I.save(PV/f)
    return I
if __name__=='__main__':
    nm=sys.argv[1]; x0,x1,z0,z1,y0,y1=map(int,sys.argv[2:8]); V=rdw(x0,x1,z0,z1,y0,y1)
    for s in sys.argv[8]: face(V,(x0,y0,z0),s,f'_정_{nm}_{s}.png')
