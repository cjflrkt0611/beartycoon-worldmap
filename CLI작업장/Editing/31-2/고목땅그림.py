import sys; sys.path[:0]=['../28-0','../26-0']; from 공통 import *; from 공통 import F as FT
def rd_(f,b=None): g=np.load(f); return ids(g['keys'])[g['v']],tuple(int(q) for q in g['o'])
def 땅(A,O,x0,x1,z0,z1,p,k=4,mark=()):
    A=A[:,z0-O[2]:z1-O[2],x0-O[0]:x1-O[0]]; h=ground(A[:110]); TT=C.tables(); w=TT['fluid'][A[:70]].any(0); top=A[h,np.arange(A.shape[1])[:,None],np.arange(A.shape[2])[None]]
    rgb=np.array([C.color_of(n) for n in io.REG.names]+[(0,0,0)],np.float32)[top]*np.clip(1+(h+O[1]+8)*.03,.45,1.6)[...,None]; wl=w&(TT['fluid'][A[:70]].argmax(0)>=h-1); rgb[wl]=(60,110,200); im=Image.fromarray(np.clip(rgb,0,255).astype(np.uint8)).resize(((x1-x0)*k,(z1-z0)*k),0); D=ImageDraw.Draw(im)
    for x in range((x0+19)//20*20,x1,20): D.line([((x-x0)*k,0),((x-x0)*k,(z1-z0)*k)],fill=(255,255,255) if x%100==0 else (120,120,120)); D.text(((x-x0)*k+2,2),str(x),fill='yellow',font=FT(13),stroke_width=2,stroke_fill='black')
    for z in range((z0+19)//20*20,z1,20): D.line([(0,(z-z0)*k),((x1-x0)*k,(z-z0)*k)],fill=(255,255,255) if z%100==0 else (120,120,120)); D.text((2,(z-z0)*k),str(z),fill='yellow',font=FT(13),stroke_width=2,stroke_fill='black')
    for x,z,c in mark: D.ellipse([(x-x0)*k-4,(z-z0)*k-4,(x-x0)*k+4,(z-z0)*k+4],outline=c,width=2)
    im.save(p); return h
if __name__=='__main__':
    A,O=rd_('_고목지금.npz'); 땅(A,O,950,1331,2690,2960,'../../Preview/31-3/_땅_고목.png')
    B0,_=rd_('../28-0/고목안.npz'); ims=[label(shade(V[:200]).resize((V.shape[2]*3//2,V.shape[1]*3//2)),t,26) for t,V in (('솎기 전 숲',B0),('지금',A))]; grid_im(ims,2).save('../../Preview/31-3/_위_비교.png')
