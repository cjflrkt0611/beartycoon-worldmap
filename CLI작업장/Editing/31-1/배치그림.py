import numpy as np; from PIL import Image,ImageDraw,ImageFont; from scipy import ndimage as ND
d=np.load('_둘레.npz'); h,w,f=d['h'],d['w'],d['f']; x0,x1,z0,z1=900,1680,2640,3120; s=np.s_[z0-2048:z1-2048,x0:x1]; h,w,f=h[s].astype(float),w[s],f[s]; wet=w>=h; g=np.gradient(ND.gaussian_filter(h,1)); sh=np.clip(.82-(g[1]+g[0])*.1,.35,1.2)[...,None]; t=np.clip((h+16)/100,0,1)[...,None]; col=(np.array([150,185,110])*(1-t)+np.array([165,155,145])*t)*sh; dp=np.clip((w-h)/12,0,1)[...,None]; col=np.where(wet[...,None],np.array([120,185,235])*(1-dp)+np.array([50,110,205])*dp,col); col[f>=6]=[255,255,255]
S=2; im=Image.fromarray(np.clip(col,0,255).astype(np.uint8)).resize(((x1-x0)*S,(z1-z0)*S),1).convert('RGBA'); o=Image.new('RGBA',im.size); D=ImageDraw.Draw(o); p=lambda *a:[((x-x0)*S,(z-z0)*S) for x,z in a]; F=lambda n:ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',n)
Z=[('1',(230,80,60),[(1378,2856),(1410,2850),(1436,2862),(1440,2895),(1425,2925),(1400,2945),(1384,2950),(1392,2900)]),('2',(245,170,30),[(1440,2856),(1475,2862),(1492,2895),(1480,2935),(1448,2952),(1418,2950),(1430,2925),(1444,2895)]),('3',(150,80,200),[(1600,2815),(1655,2820),(1665,2900),(1650,2985),(1595,2990),(1588,2940),(1575,2905),(1600,2880)]),('4',(40,140,90),[(1412,2752),(1448,2768),(1468,2774),(1450,2796),(1408,2794),(1398,2770)])]
for n,c,q in Z: D.polygon(p(*q),fill=c+(120,),outline=c+(255,),width=4)
k=[(975,2905),(1035,2965),(1085,2915),(1100,2885),(1065,2790),(1035,2765),(1000,2795),(985,2850)]; D.polygon(p(*k),fill=(255,240,120,110),outline=(120,90,20,255),width=4)
q=p((1090,2905),(1150,2905),(1195,2892),(1196,2845),(1220,2842),(1245,2842),(1270,2842),(1291,2838),(1314,2838),(1338,2839),(1353,2849),(1369,2858),(1395,2875))
for a,b in zip(q[:-1],q[1:]):
    L=np.hypot(b[0]-a[0],b[1]-a[1]); n=max(1,int(L//14))
    for i in range(n): u=[a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n]; D.ellipse((u[0]-4,u[1]-4,u[0]+4,u[1]+4),fill=(255,255,255,255),outline=(0,0,0,255))
im=Image.alpha_composite(im,o).convert('RGB'); D=ImageDraw.Draw(im)
def T(x,z,s_,n=26): 
    a=((x-x0)*S,(z-z0)*S); b=D.textbbox(a,s_,font=F(n),anchor='mm'); D.rounded_rectangle((b[0]-8,b[1]-5,b[2]+8,b[3]+5),8,fill=(255,255,255),outline=(40,40,40)); D.text(a,s_,font=F(n),anchor='mm',fill=(20,20,20))
T(1030,2862,'고목 마을(이번 시안)',24); T(1412,2905,'1',30); T(1462,2905,'2',30); T(1628,2900,'3',30); T(1430,2780,'4',30); T(1325,2805,'깊은숨폭포',22); T(1525,2920,'호수',22); T(1215,2825,'안쪽 못',18); T(1255,2885,'폭포 뒤 굴길',18); T(1110,3050,'고리 고원',22)
im.save('../../Preview/31-1/호숫가마을_배치안.png'); print(im.size)
