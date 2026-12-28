"""30-2 지적이 정본에서 풀렸는지 그 자리를 직접 읽음"""
import sys; sys.path[:0]=['../26-0']; from 공통 import *; import collections
AR=Path(L.AR); BK=WS/'백업/15-1'; N=lambda:np.array(io.REG.names)
def bx(x0,x1,z0,z1,y0,y1): return C.load_box(AR,x0,x1,z0,z1,y0,y1)
# 1 만 어귀
for n,(x0,x1,z0,z1) in dict(꽃바람남=(3690,3850,5200,5360),꽃바람서=(3520,3680,4930,5070),녹슨동=(3190,3330,4350,4510)).items():
    V=bx(x0,x1,z0,z1,-20,-16); w=N()[V[2]]=='water'; l,k=ndi.label(w); s=np.bincount(l.ravel()); s[0]=0; print('1',n,'해수면 물 덩이(20칸↑)',sorted([int(q) for q in s if q>=20])[::-1][:4])
# 5 사다리
V=bx(3266,3267,4546,4547,-8,26)[:,0,0]; print('5 사다리 칸',[y-8 for y in range(34) if N()[V[y]]=='ladder'][:3],'…',sum(N()[V]=='ladder'))
# 4 서쪽 물길 z5030~5060
V=bx(3600,3650,5030,5061,-24,-17); d=(N()[V]=='water').sum(0); print('4 꽃바람 서쪽 물 깊이 가운데값(바다 칸)',float(np.median(d[d>0])),'얕은(3칸 아래) 비율',round(float((d<3).mean()),2))
# 7 난파선 밑 틈
# 12·13 반쪽 풀
for q in((3801,4,5062),(3790,4,5069),(3791,5,5072),(3793,5,5072),(3812,13,5105),(3522,0,4424),(3728,7,4607)):
    V=bx(q[0],q[0]+1,q[2],q[2]+1,q[1]-1,q[1]+2)[:,0,0]; print('12',q,N()[V].tolist(),end=' ')
print(); V=bx(4001,4002,400,401,11,16)[:,0,0]; print('14(설원)',N()[V].tolist())
V=bx(3530,3570,675,735,20,100); s=~(C.tables()['air'][:len(N())]|C.tables()['plant'][:len(N())]|C.tables()['tree'][:len(N())])[V]; t=s.shape[0]-1-np.argmax(s[::-1],0); print('5(설원) 풀밭 칸',int((np.take_along_axis(N()[V],t[None],0)[0]=='grass_block').sum()),'/2400')
