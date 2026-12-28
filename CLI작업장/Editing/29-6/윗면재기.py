"""고리 고원 윗면 재질 경계 가운데 16칸 넘게 곧은 것: 넣기 전 / 지금"""
import numpy as np; q=np.load('../_윗면.npz'); q0=q['q']; ox,oz=q['o']
for w in('전','후'):
    M=np.load(f'지도_사막_{w}.npz'); o=M['o']; n=M['names'].astype(str)[M['top']]; Z,X=min(q0.shape[0],o[1]+n.shape[0]-oz),q0.shape[1]; S=np.full((Z,X),'?',n.dtype); a,b=max(0,o[0]-ox),max(0,o[1]-oz); c=min(X,o[0]+n.shape[1]-ox); S[b:Z,a:c]=n[oz+b-o[1]:oz+Z-o[1],ox+a-o[0]:ox+c-o[0]]; G=q0[:Z]&(S!='?')
    for ax in(0,1):
        A=S if ax==0 else S.T; g=G if ax==0 else G.T; e=(A[1:]!=A[:-1])&g[1:]&g[:-1]; R=[]
        for r in np.flatnonzero(e.any(1)):
            d=np.flatnonzero(np.diff(np.r_[0,e[r].astype(int),0])); 
            for s,t in zip(d[::2],d[1::2]):
                if t-s>=16: R.append((int(t-s),('z=' if ax==0 else 'x=')+str(int(r+(oz if ax==0 else ox))),int(s+(ox if ax==0 else oz))))
        print(w,'z' if ax==0 else 'x','16칸↑',len(R),'가장 긴',sorted(R,reverse=True)[:4])
