import sys; sys.path.insert(0,'검토A'); from 공 import *; import collections
b=(1680,1920,4690,4950,-28,115); V=rdw(*b); O=(b[0],b[4],b[2]); N=put(V,O,['합_학원땅_가']); n=names(N); nv=names(V); ch=V!=N
print('없앤 이름 전부',collections.Counter(nv[ch].tolist()).most_common(60)); print('놓은 이름 전부',collections.Counter(n[ch].tolist()).most_common(40))
sol0=~(TT['air']|TT['plant']|TT['fluid'])[V]; sol1=~(TT['air']|TT['plant']|TT['fluid'])[N]
win=np.array([('glass' in q) or q.endswith(('_door','_trapdoor')) or q in('iron_bars',) for q in io.REG.names]+[False])[V]
new=sol1&~sol0; print('창·문 칸',int(win.sum()))
hit=np.zeros_like(win)
for ax,s in((1,1),(1,-1),(2,1),(2,-1)): hit|=np.roll(new,s,ax)&win
g=np.argwhere(hit); print('새 바위가 붙은 창·문',len(g),collections.Counter(nv[hit].tolist()).most_common(8))
l,k=ND.label(ND.binary_dilation(hit,iterations=2)); 
for i,s in enumerate(ND.find_objects(l)[:25]): q=np.argwhere((l[s]==i+1)&hit[s]); p=q[0]+[t.start for t in s]; print('   ',len(q),P(O,p),nv[tuple(p)])
# 건물 안으로 새 바위가 들어갔나: 전에 덮인(지붕 있는) 빈칸이 바위로
C=np.where(nv=='cave_air',AIR,V)
rf=np.cumsum((sol0)[::-1],0)[::-1]-sol0
ins=new&(rf>2); print('전에 위가 덮였던 빈칸을 메운 칸',int(ins.sum()))
np.save('검토A/_ins.npy',np.argwhere(ins))
