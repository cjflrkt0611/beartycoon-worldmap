from 도구 import *
x0,x1,z0,z1=700,1140,900,1330; V=rdw(x0,x1,z0,z1,-64,220); O=(x0,-64,z0); h=hmap(V,O); fl=(TT['fluid'][V]); air=TT['air'][V]; so=~air; roof=np.logical_or.accumulate(so[::-1],0)[::-1]; cave=air&roof; art=np.array([bool(CC.C.ART(q)) for q in io.REG.names]+[False])[V]
im=np.clip(h*1.1+20,0,255).astype(np.uint8); im=np.stack([im]*3,-1); im[cave[20:150].any(0)]=(80,120,220); im[(fl&roof)[4:150].any(0)]=(255,120,20); im[art[:60+0].any(0)]=(0,255,0)
I=Image.fromarray(im).resize((1320,1290),0); d=ImageDraw.Draw(I)
for x in range(750,1140,50): d.line([((x-x0)*3,0),((x-x0)*3,1290)],fill=(90,90,40)); d.text(((x-x0)*3+2,2),str(x),fill=(255,255,0))
for z in range(950,1330,50): d.line([(0,(z-z0)*3),(1320,(z-z0)*3)],fill=(90,90,40)); d.text((2,(z-z0)*3+2),str(z),fill=(255,255,0))
for lv in range(0,200,20):
    e=(h>=lv)^ND.binary_erosion(h>=lv)
    for z,x in np.argwhere(e)[::3]: d.point((int(x)*3,int(z)*3),fill=(255,255,255))
I.save(PV/'_화산땅.png')
n=names(np.arange(len(io.REG.names)))
for X,Z in((900,1100),(880,1090),(860,1100),(920,1070),(930,1130),(975,1100)): 
    c=V[:,Z-z0,X-x0]; print((X,Z),'땅',int(h[Z-z0,X-x0]),[(k-64,n[c[k]]) for k in range(1,len(c)) if c[k]!=c[k-1]][:16])
b=np.s_[4:150,1040-z0:1160-z0,830-x0:985-x0]; print('자리 안 빈칸',int(cave[b].sum()),'액체',int(fl[b].sum()),'인공',int(art[b].sum()),collections.Counter(n[V[b]].ravel().tolist()).most_common(10))
