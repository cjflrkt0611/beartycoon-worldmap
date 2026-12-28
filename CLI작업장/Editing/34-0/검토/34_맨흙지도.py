from 공통검 import *
X0,X1,Z0,Z1=4090,5700,1250,2620; W=np.zeros((Z1-Z0,X1-X0,3),np.float32); B=np.zeros((Z1-Z0,X1-X0),np.uint8); G=np.zeros((Z1-Z0,X1-X0),np.int16)
for x in range(X0,X1,300):
    for z in range(Z0,Z1,300):
        x2,z2=min(x+300,X1),min(z+300,Z1); V=rdw(x,x2,z,z2,-40,190); T=TT; s=~(T['air']|T['plant']|T['tree'])[V]; g=V.shape[0]-1-s[::-1].argmax(0); i,j=np.mgrid[:z2-z,:x2-x]; t=V[g,i,j]; n=names(t); c=np.array([CC.C.color_of(q) for q in io.REG.names]+[(0,0,0)],np.float32)[t]; W[z-Z0:z2-Z0,x-X0:x2-X0]=c; G[z-Z0:z2-Z0,x-X0:x2-X0]=g-40; b=np.zeros(t.shape,np.uint8); b[np.isin(n,['coarse_dirt','dirt','rooted_dirt','packed_mud'])]=1; b[n=='dirt_path']=2; b[np.isin(n,['gravel'])]=3; B[z-Z0:z2-Z0,x-X0:x2-X0]=b
gy,gx=np.gradient(G.astype(float)); lum=W.mean(2)*np.clip(1-.06*(gx+gy),.5,1.4)*.55+60; I=np.repeat(lum[...,None],3,2)
for v,c in((1,(255,120,0)),(2,(255,0,0)),(3,(80,160,255))): m=ND.maximum_filter((B==v).astype(np.uint8),2)>0; I[m]=c
I=Image.fromarray(np.clip(I,0,255).astype(np.uint8)); d=ImageDraw.Draw(I); f=ImageFont.truetype('malgun.ttf',14)
for x in range(4100,5700,100): d.line([(x-X0,0),(x-X0,I.height)],fill=(255,255,255) if x%500==0 else (150,150,150)); d.text((x-X0+2,2),str(x),fill=(255,255,0),font=f)
for z in range(1300,2620,100): d.line([(0,z-Z0),(I.width,z-Z0)],fill=(150,150,150)); d.text((2,z-Z0),str(z),fill=(255,255,0),font=f)
I.save(PV/'검토_맨흙지도.png'); np.savez_compressed('검토/_맨흙.npz',B=B,G=G)
# 낮은 땅(y<40)의 맨흙 덩이 목록
low=(G<60)&(B>0)&(B<3); l,k=ND.label(ND.binary_dilation(low,iterations=2)); l*=low; R=[]
for i,s in enumerate(ND.find_objects(l),1):
    if s is None: continue
    q=l[s]==i; n=int(q.sum())
    if n>=12: R.append((n,int((B[s][q]==2).sum()),[s[1].start+X0,s[1].stop-1+X0],[s[0].start+Z0,s[0].stop-1+Z0],int(np.median(G[s][q]))))
R.sort(key=lambda r:(r[3][0]//100,r[2][0])); print('낮은 땅 맨흙 덩이 12칸↑',len(R)); [print(' 칸',r[0],'흙길',r[1],'x',r[2],'z',r[3],'y',r[4]) for r in R]
