from 도구 import *; from concurrent.futures import ProcessPoolExecutor
X0,X1,Z0,Z1=4180,5700,1290,2330
def one(a):
    x,z=a; V=rdw(x,x+190,z,min(z+260,Z1),-45,215); s=~(TT['air']|TT['plant']|TT['tree'])[V]; g=np.where(s.any(0),V.shape[0]-1-np.argmax(s[::-1],0),0); t=np.take_along_axis(V,g[None],0)[0]; ct=np.array([CC.C.color_of(n) for n in io.REG.names]+[(0,0,0)],np.uint8); return x,z,g-45,ct[t]
if __name__=='__main__':
    H=np.zeros((Z1-Z0,X1-X0),np.int16); K=np.zeros(H.shape+(3,),np.uint8)
    with ProcessPoolExecutor(6) as ex:
        for x,z,g,c in ex.map(one,[(x,z) for x in range(X0,X1,190) for z in range(Z0,Z1,260)]): H[z-Z0:z-Z0+g.shape[0],x-X0:x-X0+g.shape[1]]=g; K[z-Z0:z-Z0+g.shape[0],x-X0:x-X0+g.shape[1]]=c
    np.savez_compressed('_바람지도.npz',h=H,k=K); gy,gx=np.gradient(H.astype(float)); I=Image.fromarray(np.clip(K*np.clip(1-.06*(gx+gy),.4,1.4)[...,None],0,255).astype(np.uint8)); d=ImageDraw.Draw(I)
    for x in range(4200,5700,100): d.line([(x-X0,0),(x-X0,I.height)],fill=(255,255,255)); d.text((x-X0+2,1),str(x),fill=(255,255,0))
    for z in range(1300,2330,100): d.line([(0,z-Z0),(I.width,z-Z0)],fill=(255,255,255)); d.text((1,z-Z0+1),str(z),fill=(255,255,0))
    I.save(PV/'_바람_위.png')
