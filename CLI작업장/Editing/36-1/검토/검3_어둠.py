"""지붕 밑 걷는 바닥 가운데 블록 빛 0: 자리와 전/후. 문 자리에서 걸어 15칸 안도 따로"""
_s=open('검토/검3_상태.py',encoding='utf8').read().split("if __name__=='__main__'")[0]; exec(_s); import pickle
for n in map(int,sys.argv[1:]):
    P,f=SITE[n]; O,V,B,ch=싣기(n); lo,hi=충돌(); Di=pickle.load(open(f'{os.environ["SC"]}/걸음{n}.pkl','rb'))['Di']; Lt,t=빛(V); L0,t0=빛(B); sky=np.cumprod(t[::-1],0)[::-1].astype(bool); b3=ND.binary_dilation(ch,iterations=3); N=names(V)
    q={(int(np.floor(k[2]+.01))-O[1],k[1]-O[2],k[0]-O[0]) for k in Di}; q=[k for k in q if k[0]>0 and hi[V[k[0]-1,k[1],k[2]]]==1 and hi[V[k]]<=lo[V[k]] and N[k]!='water' and not N[k[0]-1,k[1],k[2]].endswith(('_leaves','glass'))]
    nr=[k for k in q if b3[k]]; g=lambda K:[k for k in K if Lt[k]==0 and not sky[k]]; W=lambda k:(k[2]+O[0],k[0]+O[1],k[1]+O[2]); d=g(nr); o=[k for k in d if L0[k]==0 and hi[B[k]]<=lo[B[k]] and hi[B[k[0]-1,k[1],k[2]]]==1]; r=[k for k in q if np.hypot(*(np.array(W(k))-P)[[0,2]])<=14]
    print(f'던{n} 둘레3칸 바닥 {len(nr)} 빛0 {sum(Lt[k]==0 for k in nr)} 지붕 밑 빛0 {len(d)} (전에도 어두움 {len(o)}) 문 자리 14칸 안 바닥 {len(r)} 지붕 밑 빛0 {len(g(r))}, 문 자리 빛 {int(Lt[P[1]-O[1],P[2]-O[2],P[0]-O[0]])} 전 문 자리 14칸 안 밝았다가 어두워진 칸 {sum(1 for k in q if Lt[k]==0 and L0[k]>0)}')
    if d:
        l_,m=ND.label((lambda M:(M.__setitem__(tuple(np.array(d).T),True),M)[1])(np.zeros(V.shape,bool)),np.ones((3,3,3))); 
        for i in sorted(range(1,m+1),key=lambda i:-(l_==i).sum())[:6]: e=np.array([W(k) for k in np.argwhere(l_==i)]); print('    ',len(e),e.min(0).tolist(),'~',e.max(0).tolist(),'가운데',e[len(e)//2].tolist())
