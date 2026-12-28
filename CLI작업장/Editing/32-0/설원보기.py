from 도구 import *
x0,x1,z0,z1=3000,4500,130,1000; Hs=[]
G=np.zeros((z1-z0,x1-x0),np.int16); T=np.zeros(G.shape,np.int32); F=np.zeros(G.shape,bool); AR=np.zeros(G.shape,bool); TR=np.zeros(G.shape,bool)
for x in range(x0,x1,250):
    V=rdw(x,x+250,z0,z1,-20,230); so=~(TT['air']|TT['plant']|TT['tree'])[V]&~np.isin(names(V),['snow']); H=V.shape[0]; t=H-1-so[::-1].argmax(0); s=np.s_[:,x-x0:x-x0+250]; G[s]=t-20; T[s]=np.take_along_axis(V,t[None],0)[0]; F[s]=TT['fluid'][T[s]]|np.isin(names(T[s]),['ice','packed_ice','blue_ice']); AR[s]=(TT['art'][V]).any(0); TR[s]=TT['tree'][V].any(0); del V
np.savez_compressed('_설원.npz',G=G,F=F,AR=AR,TR=TR,o=np.array([x0,z0])); 
sh=np.clip(150+(np.roll(G,1,0)-G)*14+(np.roll(G,1,1)-G)*14,40,240); im=np.stack([sh*.9+G*.3,sh*.95+G*.2,sh],-1).clip(0,255).astype(np.uint8); im[F]=[70,130,220]; im[TR]=im[TR]//2+np.array([0,60,20],np.uint8); im[AR]=[230,60,40]; im=Image.fromarray(im); dr=ImageDraw.Draw(im)
for x in range(x0,x1,100): dr.line([(x-x0,0),(x-x0,z1-z0)],fill=(255,255,0)); dr.text((x-x0+2,2),str(x),fill=(200,0,0))
for z in range(z0-z0%100+100,z1,100): dr.line([(0,z-z0),(x1-x0,z-z0)],fill=(255,255,0)); dr.text((2,z-z0+2),str(z),fill=(200,0,0))
im.save('../../Preview/32-0/_설원.png')
