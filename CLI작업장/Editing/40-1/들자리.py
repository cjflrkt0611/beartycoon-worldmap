"""언덕 바깥 들판에서 퍼즐 놓을 평평한 자리 찾기. 언덕 전체 땅 높이(판독)로 (반지름, 허용 높낮이) 창을 훑고 예상 동선이 옅고 나무·사람·물에서 떨어진 곳"""
import numpy as np, scipy.ndimage as ND
z=np.load('../40-1/본/언덕.npz'); m,g,f,art,tree,fl,o,P=[z[k] for k in('m','g','f','art','tree','fl','o','P')]
def 찾(cx,cz,R,r,tol,n=4):
    k=np.hypot(*np.mgrid[-r:r+1,-r:r+1])<=r+.3; bad=(tree>0)|(art>0)|(fl>g); a,b=cz-o[1],cx-o[0]; S=(slice(a-R,a+R+1),slice(b-R,b+R+1)); hi=ND.maximum_filter(g[a-R-r:a+R+r+1,b-R-r:b+R+r+1],footprint=k)[r:-r,r:-r]; lo=ND.minimum_filter(g[a-R-r:a+R+r+1,b-R-r:b+R+r+1],footprint=k)[r:-r,r:-r]; B=ND.maximum_filter(bad[a-R-r:a+R+r+1,b-R-r:b+R+r+1],footprint=k)[r:-r,r:-r]
    s=np.where((hi-lo<=tol)&~B&m[S],ND.maximum_filter(f[S],9)*2+np.hypot(*np.mgrid[-R:R+1,-R:R+1])*.03,1e9); C=[]; zz,xx=np.mgrid[0:s.shape[0],0:s.shape[1]]
    while len(C)<n and s.min()<1e8: i,j=np.unravel_index(s.argmin(),s.shape); C.append((int(j+cx-R),int(g[S][i,j])+1,int(i+cz-R),round(float(f[S][i,j]),1))); s[(zz-i)**2+(xx-j)**2<(2*r)**2]=1e9
    return C
if __name__=='__main__':
    for t,a in dict(졸졸북서=(2850,2790,50,9,1),졸졸북서넓=(2850,2790,60,12,2),거석돌=(2969,2930,45,4,0),도토리남동=(3450,3430,80,9,0),도토리남동1=(3450,3430,80,8,1),고리서=(2540,3430,50,14,2),밀밭물방울=(3260,3000,50,10,1),배달=(3480,3080,50,10,1),무늬야영=(2805,2880,30,3,0),반딧불남숲=(3130,3440,60,10,2),도토리숲=(3130,3430,60,3,1),아치=(3422,3410,18,2,1),남동끝=(3560,3420,60,10,1),북=(3120,2800,60,10,1)).items(): print(t,찾(*a))
