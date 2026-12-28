"""겉 재질 점섞임·창 주재질, 바이옴 색 곧은 경계, 마른 강 폭, 모래언덕 높이"""
from 공검 import *; from 위지도 import TINT
def runs(E,axis):
    """경계 참칸이 한 줄로 이어진 길이들"""
    e=E if axis==0 else E.T; o=[]
    p=np.zeros((e.shape[0]+2,e.shape[1]),np.int8); p[1:-1]=e; dd=np.diff(p,axis=0); 
    for x in np.nonzero(e.any(0))[0]: s=np.nonzero(dd[:,x]==1)[0]; t=np.nonzero(dd[:,x]==-1)[0]; o+=[(int(b-a),int(x),int(a)) for a,b in zip(s,t)]
    return o
# 바이옴
for w in('전','후'):
    M=np.load(HERE/f'지도_황혼_{w}.npz'); o=M['o']; bn=M['bn'].astype(str); f=np.array([TINT.get(k,((145,189,89),(119,171,47)))[1] for k in bn],float); C_=f[M['bio']]; r=[]
    q=np.s_[820-o[1]:2060-o[1],1980-o[0]:3470-o[0]]; C_=C_[q]; lf=np.isin(M['names'].astype(str),['oak_leaves','dark_oak_leaves'])[M['sf']][q]; near=ND.uniform_filter(lf.astype(np.float32),9)>.35
    ex=abs(np.diff(C_,axis=1)).sum(-1)>40; ez=abs(np.diff(C_,axis=0)).sum(-1)>40; R=[(L_,'x',x+1980,a+820) for L_,x,a in runs(ex,0)]+[(L_,'z',x+820,a+1980) for L_,x,a in runs(ez,1)]
    print('바이옴 색 경계',w,'곧은 구간 16↑',sum(t[0]>=16 for t in R),'24↑',sum(t[0]>=24 for t in R),'32↑',sum(t[0]>=32 for t in R),'긴 것',sorted(R,reverse=True)[:8]); print('  종류',len(np.unique(M['bio'][q])),collections.Counter(bn[M['bio'][q]].ravel()[::37].tolist()).most_common(9))
    ex2=ex&near[:,1:]; R2=[(L_,x+1980,a+820) for L_,x,a in runs(ex2,0)]; print('  잎 위 곧은 16↑(남북)',sum(t[0]>=16 for t in R2))
# 고원 윗면 점섞임
for w in('전','후'):
    M=np.load(HERE/f'지도_사막_{w}.npz'); o=M['o']; nm=M['names'].astype(str); q=np.s_[2690-o[1]:4070-o[1],4260-o[0]:5620-o[0]]; t=M['top'][q]; h=M['hg'][q].astype(float); gy,gx=np.gradient(ND.gaussian_filter(h,2)); flat=(np.hypot(gx,gy)<.3)&(h>=45); lab=np.zeros(t.shape,np.int32); k0=0; sp=0; 
    for i in np.unique(t[flat]):
        l,k=ND.label(t==i); z=np.bincount(l.ravel()); s=(z[l]<=3)&(l>0)&flat; sp+=int(s.sum())
    pr=[];kinds=[]
    for z in range(0,t.shape[0]-63,64):
        for x in range(0,t.shape[1]-63,64):
            f=flat[z:z+64,x:x+64]
            if f.mean()<.8: continue
            u,c=np.unique(t[z:z+64,x:x+64][f],return_counts=True); pr.append(c.max()/c.sum()); kinds.append(int((c>c.sum()*.02).sum()))
    print('고원 윗면',w,'평평 칸',int(flat.sum()),'1~3칸 점',sp,f'{sp/flat.sum():.1%}','창',len(pr),'주재질 비율 중앙',round(float(np.median(pr)),2),'85%↑ 창',f'{np.mean(np.array(pr)>=.85):.0%}','재질 수(2%↑) 중앙',np.median(kinds),collections.Counter(nm[t[flat]].tolist()).most_common(8))
    ds=np.isin(nm,['short_dry_grass'])[M['sf'][q]]; print('  마른풀',int(ds.sum()))
M0,M1=[np.load(HERE/f'지도_사막_{w}.npz') for w in('전','후')]; o=M0['o']; nm=M1['names'].astype(str); q=np.s_[2880-o[1]:3040-o[1],4700-o[0]:5060-o[0]]; r=np.isin(nm,['packed_mud','terracotta','orange_terracotta','light_gray_terracotta','coarse_dirt','gravel','brown_terracotta','red_terracotta'])[M1['top'][q]]&(M1['hg'][q]<10); l,k=ND.label(ND.binary_closing(r,iterations=2)); z=np.bincount(l.ravel()); z[0]=0; b=l==z.argmax(); D=ND.distance_transform_edt(b); from scipy.ndimage import maximum_filter; sk=(D==maximum_filter(D,5))&(D>2); W_=D[sk]*2; print('마른 강 칸',int(b.sum()),'폭 10·50·90%',np.percentile(W_,[10,50,90]).round(1),'범위',[(int(a.start),int(a.stop)) for a in ND.find_objects(b.astype(int))[0]],'깊이(전-후) 중앙',np.median((M0['hg'][q]-M1['hg'][q])[b]),'재질',collections.Counter(nm[M1['top'][q][b]].tolist()).most_common(6))
sd=np.isin(nm,['sand'])[M1['top']]; dh=(M1['hg']-M0['hg']).astype(int); m=sd&(dh>0); print('모래 돋움 칸',int(m.sum()),'분포',np.percentile(dh[m],[25,50,75,95,100])); 
