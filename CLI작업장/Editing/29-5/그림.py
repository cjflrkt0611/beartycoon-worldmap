import sys; sys.path[:0]=['../29-0','../28-0','../26-0']
from 짓기 import *; from 눈그림 import *; import 위지도 as U; PV=Path('../../Preview/29-5')
VW=[('북서 모래언덕',(4640,None,3190),(4700,2,3125),80),('남동 모래언덕 하늘에서',(5180,52,3840),(5300,-6,3700),75),('탁자바위',(4590,None,3500),(4560,2,3440),80),('마른 강',(5046,16,3050),(4900,-12,2975),76),('묻힌 참배길과 피라미드',(4650,2,3150),(4790,-2,3265),72),('고리 고원 윗면',(5290,92,2985),(5200,54,2915),80),('넓은 하늘에서',(4500,150,3950),(4780,0,3550),75)]
if __name__=='__main__':
    src=sys.argv[1]; V0=np.load('_상자.npy',mmap_mode='r'); KY=ids(np.load('_상자키.npy')); O0=(4260,-24,2660); d=np.load('안_사막.npz'); c=d['c']-np.array(O0); a=ids(d['keys'])[d['a']]
    for k in map(int,sys.argv[2].split(',')):
        t,e,l,f=VW[k]; r=260 if k==6 else 150; m=np.array((l[0]+e[0],l[2]+e[2]))/2; i0,i1=max(0,int(min(e[2],l[2]-60)-O0[2]-r*.6)),min(V0.shape[1],int(max(e[2],l[2]+60)-O0[2]+r*.6)); j0,j1=max(0,int(min(e[0],l[0]-60)-O0[0]-r*.6)),min(V0.shape[2],int(max(e[0],l[0]+60)-O0[0]+r*.6)); V=KY[np.array(V0[:,i0:i1,j0:j1])]
        if src=='후': q=(c[:,2]>=i0)&(c[:,2]<i1)&(c[:,0]>=j0)&(c[:,0]<j1); V[c[q,1],c[q,2]-i0,c[q,0]-j0]=a[q]
        O=(O0[0]+j0,O0[1],O0[2]+i0)
        if e[1] is None: col=V[:,e[2]-O[2],e[0]-O[0]]; e=(e[0]+.5,int(np.nonzero(col!=AIR)[0].max())+1+O[1]+(6 if src=='후' else 6),e[2]+.5)
        pic(Sc(V,O),e,l,f,size=(800,500),title=('지금' if src=='전' else '시안')+' · '+t).save(PV/f'_v_{src}_{k}.png')
