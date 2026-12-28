"""검토 2차 지적 다시 재기(새 목록 기준, 정본 읽지 않음). 섬검사.py <이름>"""
import sys; from _눈 import *; nm=sys.argv[1]
def top(V,y0):
    T=C.tables(); so=~T['air'][V]&~T['fluid'][V]&~T['plant'][V]&~T['tree'][V]; t=V.shape[0]-1-np.argmax(so[::-1],0)+y0; return t,so
S=-18
def cove(t,B,name,x0,x1,z0,z1):
    q=t[z0-B[2]:z1-B[2],x0-B[0]:x1-B[0]]; w=q<S; lb,k=ndi.label(w,np.ones((3,3))); z=np.bincount(lb.ravel())[1:]; o=ndi.binary_opening(np.pad(q<=S-2,8,mode='edge'),iterations=4)[8:-8,8:-8]; l2,k2=ndi.label(o); print(name,'물 칸',int(w.sum()),'물 덩이',sorted(z.tolist())[::-1][:4],'깊이2·폭8 물길 덩이',sorted(np.bincount(l2.ravel())[1:].tolist())[::-1][:4],'깊이 분포',np.percentile(q[w],[10,50,90]) if w.any() else '')
B={'꽃바람':(3560,4100,4790,5330),'녹슨':(2820,3340,4180,4700),'물방울':(3480,4010,4180,4700)}.get(nm)
def neck(t,B,name,x,z):
    w=t<=S-1; D=ndi.distance_transform_edt(w); lo=None
    for r in np.arange(1,12,.5):
        l,k=ndi.label(D>=r); 
        j=[(D[z-B[2]-12:z-B[2]+13,x-B[0]-12:x-B[0]+13]>=r)]; q=l[z-B[2]-12:z-B[2]+13,x-B[0]-12:x-B[0]+13]; q=q[q>0]; far=l[5:-5,5] if x<(B[0]+B[1])/2 else l[5:-5,-6]
        if len(q) and np.isin(np.unique(q),np.unique(far[far>0])).any(): lo=r
    print(name,'어귀 물길 폭(깊이 1 이상) 약',None if lo is None else 2*lo)
if nm=='꽃바람' or nm=='녹슨':
    V=view(nm,(*B,-60,60)); t,so=top(V,-60)
    if nm=='꽃바람': cove(t,B,'남쪽 만',3735,3808,5255,5300); cove(t,B,'서쪽 만',3585,3632,4978,5020); cove(t,B,'서쪽 길 끝 앞',3575,3664,5030,5060); neck(t,B,'남쪽 만',3770,5272); neck(t,B,'서쪽 만',3612,4998)
    else: cove(t,B,'동쪽 만',3236,3290,4410,4455); neck(t,B,'동쪽 만',3252,4432); N=np.array(io.REG.names); print('기중기 사다리',[(x,y,z) for x in range(3262,3272) for z in range(4542,4551) for y in range(-10,3) if N[V[y+60,z-B[2],x-B[0]]]=='ladder'][:20])
    # 한 칸 너비 모래 띠: y=-18 모래인데 앞뒤가 물·더 높은 땅
    N=np.array(io.REG.names); sa=(np.isin(N[V[S+60]],['sand']))&(t==S); th=sa&~ndi.binary_opening(sa,np.ones((2,2))); print('폭 1 모래 줄 칸',int(th.sum()),'/ y-18 모래',int(sa.sum()))
    up=ndi.maximum_filter(t,3); cl=sa&(up>=S+3); lb,k=ndi.label(cl,np.ones((3,3))); z=np.bincount(lb.ravel())[1:]; print('절벽(3칸 이상) 바로 밑 모래 칸',int(cl.sum()),'긴 줄(12칸 이상)',[(int(c),int(q[1].start+B[0]),int(q[0].start+B[2])) for c,q in zip(z,ndi.find_objects(lb)) if c>=12])
