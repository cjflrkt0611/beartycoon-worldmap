"""북동문~강~사막 어귀 길목: 예상 동선·높이·있는 구조물 지도"""
from 놓기 import *
if __name__=='__main__':
    o=sys.argv[1]; x0,x1,z0,z1=3440,4600,2780,3200; z=np.load('../38-0/동선.npz'); fl=z['flow']; w=z['w']; Z=np.load('../35-0/판독_전체_20261229.npz',allow_pickle=True); g=Z['ground'][z0:z1,x0:x1].astype(int); art=Z['art'][z0:z1,x0:x1]; tr=Z['tree'][z0:z1,x0:x1]; f=Z['fluid'][z0:z1,x0:x1].astype(int); b=Z['biome'][z0:z1,x0:x1]; bn=Z['biomes']
    c=np.clip(60+(g[...,None]-40)*1.3,30,230)*np.array([.8,1,.7]); c[f>g]=(60,100,200); c[tr]=c[tr]*.5+np.array([20,70,20]); c[art]=(230,80,60); F=np.kron(fl,np.ones((8,8)))[z0:z1,x0:x1]; m=F>=2; c[m]=c[m]*.55+np.array([255,230,60])*.45
    gy,gx=np.gradient(ND.gaussian_filter(g.astype(float),1)); c=np.clip(c*np.clip(1-.12*(gx+gy),.6,1.35)[...,None],0,255); I=Image.fromarray(c.astype(np.uint8)).resize(((x1-x0)*2,(z1-z0)*2)); d=ImageDraw.Draw(I); T=ImageFont.truetype('malgunbd.ttf',18)
    for x in range(3500,x1,100): d.line([((x-x0)*2,0),((x-x0)*2,I.height)],fill=(255,255,255)); d.text(((x-x0)*2+3,2),str(x),font=T,fill=(255,255,255))
    for y in range(2800,z1,100): d.line([(0,(y-z0)*2),(I.width,(y-z0)*2)],fill=(255,255,255)); d.text((3,(y-z0)*2),str(y),font=T,fill=(255,255,255))
    import importlib; sys.path[:0]=['../38-0']; 
    I.save(o); u,n=np.unique(b,return_counts=True); print([(str(bn[i]),int(k)) for i,k in zip(u,n) if k>3000])
    lb,k=ND.label(ND.binary_dilation(art,iterations=3)); sz=ND.sum(art,lb,range(1,k+1)); cm=ND.center_of_mass(art,lb,range(1,k+1)); print([(int(c[1])+x0,int(c[0])+z0,int(s)) for c,s in zip(cm,sz) if s>=12])
