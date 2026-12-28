from 자동 import *
# 여섯 고원 위에서 본 바뀜: 파냄(파랑)/메움(빨강) 두께
c,b,a=chg('바람벽'); ea=(TT['air']|TT['plant'])[a]; eb=(TT['air']|TT['plant'])[b]; x0,z0,x1,z1=4270,1290,5640,2420; dn=np.zeros((z1-z0,x1-x0),int); up=dn.copy(); k=ea&~eb; np.add.at(dn,(c[k][:,2]-z0,c[k][:,0]-x0),1); k=~ea&eb; np.add.at(up,(c[k][:,2]-z0,c[k][:,0]-x0),1)
H=[]; 
for x in range(x0,x1,274):
    H.append(np.concatenate([hmap(rdw(x,min(x+274,x1),z,min(z+226,z1),-60,250),(x,-60,z)) for z in range(z0,z1,226)],0))
H=np.concatenate(H,1); np.savez_compressed('검토B/_벽지도.npz',H=H,dn=dn,up=up,o=(x0,z0))
g=np.clip(128+(np.roll(H,1,0)-H)*14+(np.roll(H,1,1)-H)*14,30,240).astype(float); im=np.stack([g]*3,-1); im[...,2]+=np.clip(dn*3,0,140); im[...,0]+=np.clip(up*4,0,150); im=np.clip(im,0,255).astype(np.uint8); I=Image.fromarray(im); d=ImageDraw.Draw(I)
for x in range(4300,x1,100): d.text((x-x0,2),str(x),fill=(255,255,0)); d.line([(x-x0,0),(x-x0,z1-z0)],fill=(90,90,40))
for z in range(1300,z1,100): d.text((2,z-z0),str(z),fill=(255,255,0)); d.line([(0,z-z0),(x1-x0,z-z0)],fill=(90,90,40))
I.save('../../Preview/33-0/_검토B_고원위.png'); print(H.shape,'최대 파냄 두께',dn.max(),'최대 메움',up.max())
