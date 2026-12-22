"""새벽녘 남은 마름모 = 땅속 빈칸 보호 구역인지. + 톱니(마루 V홈) 수와 흙 옆면, 손댄 끝 45도 경계."""
from 공통 import *
from scipy.ndimage import distance_transform_cdt as cdt
from PIL import Image
d=np.load(TMP/'새벽_땅.npz'); H0,H1=d['H0'],d['H1']; CV=np.zeros(H0.shape,bool)
for k in [k for k in B if k[:2]=='새벽']:
    V=get(k,'전')[20:175]; T=C.tables(); s=sol(V); rf=np.logical_or.accumulate(s[::-1],0)[::-1]; c=((~s&rf&~T['tree'][V]).sum(0)>=4); CV[B[k][2]-2640:B[k][3]-2640,B[k][0]-2400:B[k][1]-2400]=c
c0=ndi.binary_opening(CV,iterations=3); dc=cdt(~c0,'taxicab'); e=H1-H0; low=e<=-4; keep=e==0; ed=np.zeros(low.shape,bool)
for r in ((1,0),(-1,0),(0,1),(0,-1)):
    n1=np.roll(H1,r,(0,1)); ed|=np.roll(low,r,(0,1))&keep&(H1-n1>=4)&(H1-n1>np.roll(H0,r,(0,1))*-1+H0+3)
band=ndi.binary_dilation(low,iterations=8)&keep
print('새 단차 남은 칸',int(ed.sum()),'중 동굴에서 정확히 10칸(마름모 끝)',int((dc[ed]==10).sum()),'8~10',int(((dc[ed]>=8)&(dc[ed]<=10)).sum()),' 띠 전체 남은 칸의 비율',round(float((dc[band]==10).mean()),3),'띠 안 동굴 10칸 안 비율',round(float((dc[band]<=10).mean()),2)); print('바뀐 칸 중 동굴 10칸 안',int((dc[e<0]<=10).sum()),'/',int((e<0).sum()))
print('동굴 덩어리(띠 안)',ndi.label(c0&ndi.binary_dilation(low,iterations=12))[1])
# 마루 톱니: 고원 가장자리 윗면(H0>=70)에서 폭 3~14칸 남은 이가 양옆 모두 4칸↑ 낮아짐
def teeth(H,M):
    o=np.zeros(H.shape,bool)
    for ax in (0,1):
        for w in range(3,15):
            a=np.roll(H,-1,ax)*0
            l=H-np.roll(H,1,ax)>=4; r=H-np.roll(H,-1,ax)>=4
            m=l&np.roll(r,-(w-1),ax)
            for i in range(w): o|=np.roll(m,i,ax)
    return o&M
M=ndi.binary_dilation(low,iterations=6); 
for q,(a,b,c_,f) in {'북':(2600,3480,2670,2800),'서':(2590,2700,2800,3140),'남서':(2580,2980,3500,3680),'남동':(3150,3830,3280,3680),'북동':(3560,3830,3000,3280)}.items():
    s=np.s_[c_-2640:f-2640,a-2400:b-2400]; r=[]
    for H in (H0,H1): t=teeth(H,M&(H>=60))[s]; r+=[int(t.sum()),ndi.label(t)[1]]
    print(q,'홀로 선 이빨 칸/덩어리 전',r[:2],'후',r[2:])
im=np.full(H0.shape+(3,),45,np.uint8); im[c0]=(90,90,160); im[(dc<=10)&~c0]=(70,70,110); im[e<=-1]=(255,150,0); im[ed]=(255,0,0); Image.fromarray(im[880:1000,300:600]).resize((1200,480),0).save(OUT/'새벽_동굴보호_마름모.png')
