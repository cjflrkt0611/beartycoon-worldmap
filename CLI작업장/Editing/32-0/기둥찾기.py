from 도구 import *
x0,x1,z0,z1=2830,3400,4820,5340; O=(x0,-40,z0); V=rdw(x0,x1,z0,z1,-40,90); B=CC.C.load_box(Path('../30-0/바탕섬'),x0,x1,z0,z1,-40,90)[:130,:z1-z0,:x1-x0]
h=hmap(V,O); b=hmap(B,O); md=ND.percentile_filter(h,30,25); n=names(V); art=np.array([bool(CC.C.ART(q)) for q in io.REG.names]+[False])[V].any(0)
up=h-md; c=(h-b>=4)&(up>=4)&~art; l,k=ND.label(c,np.ones((3,3))); out=[]; im=np.clip((h+30)*3,0,255).astype(np.uint8); im=np.stack([im]*3,-1)
S=ND.find_objects(l); P=[]
for i,o in enumerate(S):
    m=l[o]==i+1; a=int(m.sum())
    if a<9: continue
    w=np.argwhere(m); z,x=w.mean(0)+[o[0].start,o[1].start]; hh=int(up[o][m].max()); base=int(md[int(z),int(x)]); P.append(dict(i=i+1,x=int(x+x0),z=int(z+z0),a=a,h=hh,base=base)); im[l==i+1]=(255,60,60) if a<170 else (255,200,0)
print(len(P)); [print(p) for p in sorted(P,key=lambda p:-p['a'])]
im[(h-b>=2)&~c]=(60,160,255)
# 바닥 폭: 협곡 바닥(높이 -14~-2)
I=Image.fromarray(im).resize((1140,1040),0); d=ImageDraw.Draw(I); [d.text(((p['x']-x0)*2,(p['z']-z0)*2),str(p['i']),fill=(0,255,0)) for p in P]; I.save(PV/'_베른기둥.png'); np.savez_compressed('_베른기둥.npz',l=l.astype(np.int16),h=h,b=b,md=md); json.dump(P,open('_베른기둥.json','w'))
