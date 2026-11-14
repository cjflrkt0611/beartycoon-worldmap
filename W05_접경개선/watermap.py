from revision import *
for dest,(x,z,X,Z) in {'elf':(360,2120,1760,3650),'akala':(3206,4638,3663,5119)}.items():
 s=np.s_[z:Z,x:X];a=g[s];f=water[s];colors=np.zeros((*a.shape,3),'u1');colors[:]=np.clip((a-40)[:,:,None]*2+[25,50,15],0,250);wet=f>=a;colors[wet]=np.where((f[wet]>=80)[:,None],[60,175,240],np.where((f[wet]>=70)[:,None],[30,115,205],[15,85,150]));im=Image.fromarray(colors);d=ImageDraw.Draw(im)
 for k in range((x//100+1)*100,X,100):d.line((k-x,0,k-x,Z-z),fill='gray');d.text((k-x+1,10),str(k))
 for k in range((z//100+1)*100,Z,100):d.line((0,k-z,X-x,k-z),fill='gray');d.text((6,k-z+2),str(k))
 im.thumbnail((760,760));im.save(HERE/(dest+'.png'))

