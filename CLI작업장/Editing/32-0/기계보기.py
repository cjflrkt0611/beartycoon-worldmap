from 도구 import *
M=[(4742,3158),(1838,4454),(590,1406),(3062,3758),(4382,1118),(350,3134),(1646,350),(5630,1838),(5582,4070)]
W=[]
for k,(x,z) in enumerate(M):
    V=rdw(x-48,x+48,z-48,z+48,-40,220); O=(x-48,-40,z-48); n=names(np.arange(len(io.REG.names))); cu=np.char.find(n,'copper')>=0; c=cu[V]; p=np.argwhere(c)
    if len(p)==0: print(k+1,'구리 없음'); continue
    lo,hi=p.min(0),p.max(0); h=hmap(V,O); print(k+1,(x,z),'구리',len(p),'y',lo[0]-40,hi[0]-40,'z',lo[1]+z-48,hi[1]+z-48,'x',lo[2]+x-48,hi[2]+x-48,'땅',int(np.median(h)))
    topmap(V,O,f'_기계{k+1}.png',4); W.append(Image.open(PV/f'_기계{k+1}.png'))
I=Image.new('RGB',(384*3+16,384*3+16)); [I.paste(im,((i%3)*392,(i//3)*392)) for i,im in enumerate(W)]; I.save(PV/'_기계들.png')
