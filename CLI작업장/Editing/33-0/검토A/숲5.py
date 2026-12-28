import sys; sys.path.insert(0,'검토A'); from 공 import *; from 길재기 import route
b=(1300,1490,2670,2820,-30,64); V=rdw(*b); O=(b[0],b[4],b[2]); N=put(V,O,['합_숲동선']); n=names(N); nv=names(V)
def reach(A):
    C=np.where(names(A)=='cave_air',AIR,A); y=[y for y in range(1,60) if C[y,2776-O[2],1410-O[0]]==AIR and C[y-1,2776-O[2],1410-O[0]]!=AIR and y+O[1]>-12][0]; return walk(C,(y,2776-O[2],1410-O[0]))[0]>=0,C
R,C=reach(N); R0,C0=reach(V)
# 통나무 굴 단면 (z=2730), x 1360-1378
sym=lambda a:{'air':'.','cave_air':',','water':'~'}.get(a,'#')
for lab,A,r in(('전',nv,R0),('후',n,R)):
    for z in (2720,2732,2742):
        print(lab,z); [print('  %3d'%y,''.join('o' if r[y-O[1],z-O[2],x-O[0]] else sym(A[y-O[1],z-O[2],x-O[0]]) for x in range(1360,1380))) for y in range(4,-12,-1)]
print('통나무 안 걷는 칸 전/후',[int(r[-10-O[1]:4-O[1],2716-O[2]:2746-O[2],1364-O[0]:1373-O[0]].sum()) for r in(R0,R)])
for s,e in [((1368,None,2712),(1368,None,2750)),((1410,-9,2776),(1404,None,2697)),((1343,None,2791),(1470,None,2774)),((1355,-8,2751),(1409,-4,2726)),((1344,-7,2728),(1353,-9,2758)),((1410,-9,2776),(1368,None,2706))]:
    print('후',end=' '); route(C,O,s,e,verbose=True)
