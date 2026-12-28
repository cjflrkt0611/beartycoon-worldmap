import numpy as np, itertools
L=['합_용암잇기','합_등줄이기','합_신전새얼굴','합_숲동선','합_입구길1','합_입구길2','../32-0/합_출구2손질','합_풍화바위_서','합_풍화바위_북서','합_풍화바위_북동','합_풍화바위_남동','합_풍화바위_남','합_분수깃발']+['합_폐허_'+k for k in '가나다라마바']
S={}
for f in L:
    d=np.load(f+'.npz',allow_pickle=True); c=d['c'].astype(np.int64); S[f]=(c[:,0]+4000)*4000000000+(c[:,1]+100)*1000000+(c[:,2]+4000); print(f,len(c),'x',c[:,0].min(),c[:,0].max(),'y',c[:,1].min(),c[:,1].max(),'z',c[:,2].min(),c[:,2].max(),'중복',len(c)-len(np.unique(S[f])))
for a,b in itertools.combinations(L,2):
    n=len(np.intersect1d(S[a],S[b]))
    if n: print('겹침',a,b,n)
