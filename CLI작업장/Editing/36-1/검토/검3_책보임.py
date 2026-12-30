"""던8 묶인 책 앞면·던3 얼굴이 방 어디서 보이는지: 걸어 닿는 칸마다 눈에서 앞면 표본까지 트임"""
exec(open('검토/검3_공.py',encoding='utf8').read()); import pickle
for n,T in((8,[(1734.98,y+.5,z+.5) for y in range(74,78) for z in range(4844,4851)]),(3,[(x+.5,y+.5,3410.02) for y in(16,17,18,19) for x in(4955,4957,4959)])):
    O,V,B,ch=싣기(n); lo,hi=충돌(); so=hi[V]>lo[V]; Di=pickle.load(open(f'{os.environ["SC"]}/걸음{n}.pkl','rb'))['Di']; S=[k for k in Di if (n==8 and 1735<=k[0]<=1765 and abs(k[1]-4847)<=14 and k[2]<66) or (n==3 and k[1]>3410 and abs(k[0]-4968)<16)]; R=[]
    for k in S:
        e=np.array([k[0]+.5,k[2]+1.62,k[1]+.5]); s=0
        for t in T:
            t=np.array(t); m=np.linalg.norm(t-e); p=np.floor(e+(t-e)*(np.arange(.3,m-.3,.15)/m)[:,None]).astype(int)-O; s+=not so[p[:,1],p[:,2],p[:,0]].any()
        R.append(s/len(T))
    R=np.array(R); i=np.argsort(-R)[:5]; print('던',n,'선 자리',len(S),'앞면 절반 넘게 보이는 자리',int((R>=.5).sum()),'하나도 안 보이는 자리',int((R==0).sum()),'가장 잘 보이는',[(S[j],round(R[j],2)) for j in i]); 
    if n==8: print([ (x,names(V)[74-O[1]:79-O[1],4847-O[2],x-O[0]].tolist()) for x in range(1733,1742)])
