"""(읽기만) 던전 자리 묻힌 빈굴 전부(목록과 무관), 8호 묘실을 지상에서 걸어 닿는지"""
from cm import *; from scipy import ndimage as ND
B={1:(3627,3722,2435,2555),2:(4401,4475,3624,3705),3:(3754,3838,693,769),4:(1783,1858,4355,4426),5:(2867,2938,1295,1378),6:(508,595,2687,2778),7:(3009,3087,4285,4359),8:(2131,2202,2694,2755)}
class W0:
    def __init__(s,N,m=24): x0,x1,z0,z1=B[N]; s.o=(x0-m,-64,z0-m); s.V=C.load_box(L.AR,x0-m,x1+m+1,z0-m,z1+m+1,-64,130); s.sh=s.V.shape
    i=World.i; n=World.n; p=World.p; k=World.k
if sys.argv[1]=='굴':
  for N in B:
    w=W0(N); ps_=np.array([boxes(i)!=((0,0,0,1,1,1),) for i in range(len(io.REG.names))])[w.V]
    l,k=ND.label(ps_); sky=l[-1,0,0]; r=[]
    for i,s in enumerate(ND.find_objects(l),1):
        if i==sky: continue
        c=int((l[s]==i).sum())
        if c>=20: r.append((c,(s[2].start+w.o[0],s[0].start-64,s[1].start+w.o[2]),(s[2].stop-1+w.o[0],s[0].stop-65,s[1].stop-1+w.o[2]),dict(collections.Counter(io.REG.names[q] for q in w.V[s][l[s]==i]).most_common(3))))
    print(N,'하늘과 끊긴 빈굴 20칸↑',sorted(r,key=lambda t:-t[0])[:8],flush=True)
else:
  w=W0(8); K=Walk(w)
  y=next(Y for Y in range(120,-60,-1) if boxes(w.i(2120,Y,2745)) and 'leaves' not in w.n(2120,Y,2745))+1; f=K.floors(2120*4+2,2745*4+2,y-1,y+1); print('8호 지상 시작',(2120,y,2745),f)
  for st,t in((.6,'점프 없이'),(1.25,'점프 허용')):
    S,F=K.bfs((2120*4+2,2745*4+2,f[0]),st); print(t,'전체',len(S),'가장 낮은 높이',min(h for x,z,h in S))
    for nm,a in(('큰 묘실',(2179,2195,2715,2730)),('벽감 방',(2161,2171,2717,2728))): print('  ',nm,'닿은 칸',len({(x//4,z//4) for x,z,h in S if a[0]<=x//4<=a[1] and a[2]<=z//4<=a[3] and h<-13}))
