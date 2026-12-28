import sys; sys.path.insert(0,'검토A'); from 공 import *; from 길재기 import route
b=(5290,5490,2160,2350,-40,120); V=rdw(*b); O=(b[0],b[4],b[2]); N=put(V,O,['합_입구길2','합_출구2손질'])
for lab,A in(('전',V),('후',N)):
    print('==',lab)
    for s,e in [((5346,0,2252),(5438,34,2260)),((5438,34,2260),(5450,None,2300)),((5438,34,2260),(5445,None,2280))]:
        route(A,O,s,e)
    D,_=walk(np.where(names(A)=='cave_air',AIR,A),(34-O[1],2260-O[2],5438-O[0])) if True else 0; W=D>=0; g=np.argwhere(W); print('출구에서 걷는 칸',len(g),'x',g[:,2].min()+O[0],g[:,2].max()+O[0],'z',g[:,1].min()+O[2],g[:,1].max()+O[2],'y',g[:,0].min()+O[1],g[:,0].max()+O[1])
