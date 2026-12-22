"""목록(npz)을 얹은 뒤 새로 생긴 '밑이 빈 바위'가 어디에 얼마나 큰지."""
import sys, importlib.util; from pathlib import Path; WS=Path(__file__).resolve().parents[2]; sys.path.insert(0,str(WS/'Source'))
import numpy as np, b31_io as io, b94_lib as L; from scipy import ndimage as ndi
sp=importlib.util.spec_from_file_location('C',WS/'Source/12-13_공통.py'); C=importlib.util.module_from_spec(sp); sp.loader.exec_module(C)
sp=importlib.util.spec_from_file_location('W',WS/'Source/22-7_배열쓰기.py'); W=importlib.util.module_from_spec(sp); sp.loader.exec_module(W)
for n in sys.argv[1:]:
    d=np.load(WS/f'QA/22-7/{n}.npz'); c=d['c']; x0,y0,z0=c.min(0)-2; x1,y1,z1=c.max(0)+3
    V=C.load_box(WS/'Editing/22-7/시작리전',x0,x1,z0,z1,y0,y1); i=W.ids(d['keys']); N=V.copy(); N[c[:,1]-y0,c[:,2]-z0,c[:,0]-x0]=i[d['a']]; T=C.tables()
    S=lambda A: ~(T['air'][A]|T['plant'][A]|T['fluid'][A]|T['tree'][A]); s0,s1=S(V),S(N); o0=s0[1:]&~s0[:-1]; o1=s1[1:]&~s1[:-1]; new=o1&~o0
    print(n,'전 대조 다름',int((V[c[:,1]-y0,c[:,2]-z0,c[:,0]-x0]!=i[d['b']]).sum()),'빈밑 전',int(o0.sum()),'후',int(o1.sum()),'새로',int(new.sum()))
    # 틈 높이
    q=np.argwhere(new); g=[]
    for y,z,x in q:
        k=y
        while k>=0 and not s1[k,z,x]: k-=1
        g.append(y-k)
    print('  틈 높이 %',np.percentile(g,[10,50,90,99]) if len(g) else '-')
    lab,m=ndi.label(ndi.binary_dilation(new,iterations=2)); sz=np.bincount(lab[new]); 
    for j in np.argsort(sz)[::-1][:6]: p=q[lab[new]==j]; m_=p.mean(0).astype(int); print('  ',sz[j],'칸',m_[2]+x0,m_[0]+y0+1,m_[1]+z0,'퍼짐',np.ptp(p,0)[[2,0,1]])
