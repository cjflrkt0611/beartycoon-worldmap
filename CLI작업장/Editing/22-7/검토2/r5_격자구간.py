"""구간별: 높이 차 지도 확대 + 자기상관 두 번째 봉우리 + 새 단차 방향."""
from 공통 import *
from PIL import Image,ImageDraw
d=np.load(TMP/'새벽_땅.npz'); H0,H1=d['H0'],d['H1']; e=H1-H0; X0,Z0=2400,2640
W={'북1':(2700,2960,2680,2780),'북2':(2960,3160,2680,2780),'북3':(3160,3460,2670,2790),'남1':(2600,2980,3490,3680),'동':(3580,3830,3080,3280),'남동':(3500,3820,3280,3560),'남2':(3150,3520,3490,3660)}
ims=[]
for n,(a,b,c,f) in W.items():
    s=np.s_[c-Z0:f-Z0,a-X0:b-X0]; E=e[s]; M=ndi.binary_dilation(E!=0,iterations=4)&(H0[s]>55); A=np.where(M,(E<=-2).astype(float)-(E[M]<=-2).mean(),0)
    P=(1024,1024); ff=lambda Q:np.fft.irfft2(abs(np.fft.rfft2(Q,s=P))**2,s=P); m=ff(M.astype(float)); r=np.where(m>300,ff(A)/np.maximum(m,1),0); r/=r[0,0]; best=[]
    R=np.fft.fftshift(r); cy=cx=512; q=R[cy-30:cy+31,cx-30:cx+31]; pk=(q==ndi.maximum_filter(q,5))&(q>.12)
    for y,x in np.argwhere(pk):
        y-=30; x-=30
        if y>0 or (y==0 and x>0): best.append((round(float(q[y+30,x+30]),2),int(x),int(y)))
    def ori(H):
        gy,gx=np.gradient(ndi.gaussian_filter(H.astype(float),1)); g=np.hypot(gx,gy); an=(np.degrees(np.arctan2(gx,-gy))%180); k=(g>1.5)&M; h=np.histogram(an[k],bins=12,range=(0,180))[0]; return (h/h.sum()*100).round().astype(int).tolist()
    # 등고선 진행 방향(0=동서, 45=북서-남동, 135=북동-남서)
    # 짧은 단차(새로 생긴)만
    st=((H1[s]-np.roll(H1[s],1,1))**2+(H1[s]-np.roll(H1[s],1,0))**2)
    print(n,'되풀이 봉우리(세기,dx,dz)',sorted(best)[::-1][:6],'\n  가파른 면 방향 % 15도씩 전',ori(H0[s]),'후',ori(H1[s]))
    p=np.full(E.shape+(3,),40,np.uint8); p[E<0]=np.stack([255+0*E[E<0],np.clip(200+E[E<0]*8,0,200),0*E[E<0]],1); p[E>0]=(0,140,255); ims.append(Image.fromarray(p).resize(((b-a)*3,(f-c)*3),0))
im=Image.new('RGB',(max(i.width for i in ims),sum(i.height+4 for i in ims)),'white'); y=0
for i,n in zip(ims,W): im.paste(i,(0,y)); ImageDraw.Draw(im).text((4,y+4),str(W[n]),fill='white'); y+=i.height+4
im.save(OUT/'새벽_깎은깊이.png'); print(im.size)
