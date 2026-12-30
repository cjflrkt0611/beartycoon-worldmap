import importlib.util,sys
exec(open('공용.py',encoding='utf8').read())
print(AR, time.ctime(max(p.stat().st_mtime for p in (AR/'region').glob('*.mca')) if (AR/'region').exists() else 0))
O=(4900,-40,2790); V=rdw(4900,5060,2790,2950,-40,60); h=hmap(V,O); np.savez_compressed('_광4.npz',V=V)
topmap(V,O,'_광4위.png',5,20)
eyes(V,O,[('남쪽에서',(4977,0,2905),(4977,2,2865),70),('동남',(5005,4,2895),(4975,0,2866),70),('서남',(4945,4,2895),(4978,0,2866),70),('가까이',(4977,-2,2880),(4977,0,2862),75)],'_광4눈.png')
print(h[60:100:2,50:105:3]); 
t=names(np.take_along_axis(V,(h-O[1])[None],0)[0]); print(collections.Counter(t[60:78,60:95].ravel()).most_common(8))
c=names(V[:, 2862-2790-4:2862-2790+1, 70:85]); print(collections.Counter(c.ravel()).most_common(12))
