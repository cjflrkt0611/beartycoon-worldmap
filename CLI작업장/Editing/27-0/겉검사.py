"""겉 시안 검사: 걸음, 뜬 덩어리, 받침, 물, 속에 닿는 변경, 어두운 설 자리. 겉검사.py [npz]"""
import sys; sys.path.insert(0,'../26-0'); from 걸음 import *; from collections import Counter
f=sys.argv[1] if len(sys.argv)>1 else '겉_새'; d=np.load(f'{f}.npz'); V=ids(d['keys'])[d['v']]; e=np.load('겉_지금.npz'); A=ids(e['keys'])[e['v']]; NM=np.array(io.REG.names+['?']); J=np.s_[40:200,75:426,75:426]; V=V[J]; A=A[J]; N=NM[V]; T=C.tables(); a=T['air'][V]; a0=T['air'][A]
W3=lambda p:(int(p[2])-175,int(p[0])-24,int(p[1])-175)
H,K=feet(V); s0=next((y,z,175) for z in(175+170,) for y in range(0,50) if H[y,z,175]>0); D,Pv=dist(H,K,[s0]); print('시작',W3(s0),'닿는 칸',len(D))
Dk=np.array(list(D)); Dv=np.array(list(D.values()))
def near(x,y,z,r=2): m=(abs(Dk-np.array([y+23,z+175,x+175]))<=r).all(1); return float(Dv[m].min()) if m.any() else None
for t,p in {'정문':(0,4,125),'동문':(125,4,0),'서문':(-125,4,0),'북문':(0,4,-125),'넓은 단 남':(0,26,122),'넓은 단 북':(0,26,-122),'둘째 단':(40,55,79),'사당 남':(0,76,55),'사당 서':(-55,76,0),'사당 북':(0,76,-55),'사당 동':(55,76,0),'꼭대기 단':(10,103,25),'정자':(8,105,10),'우물':(12,4,12)}.items(): print(t,near(*p))
# 못 돌아오는 칸: 되짚기
rev={}
lab,n=ndi.label(~a,np.ones((3,3,3))); c=np.bincount(lab.ravel()); big=c[1:].argmax()+1; fl=(lab>0)&(lab!=big); print('떠 있는 덩어리(26이웃)',int(fl.sum()),[(W3(p),str(N[tuple(p)])) for p in np.argwhere(fl)[:12]])
lab,n=ndi.label(~a); c=np.bincount(lab.ravel()); fl=(lab>0)&(lab!=c[1:].argmax()+1)&(V!=A); print('면으로 안 이어진 새 칸',int(fl.sum()),Counter(N[fl]).most_common(8),[(W3(p),str(N[tuple(p)])) for p in np.argwhere(fl)[:10]])
B=np.zeros_like(a); B[1:]=a[:-1]; U=np.zeros_like(a); U[:-1]=a[1:]
q=np.isin(N,['campfire','candle','lily_pad','soul_campfire','decorated_pot','sand','end_rod','cactus','dead_bush','short_dry_grass','tall_dry_grass'])&B; print('받침 없음',int(q.sum()),[(W3(p),str(N[tuple(p)])) for p in np.argwhere(q)[:8]])
q=np.isin(N,['lantern','iron_chain','soul_lantern'])&U; h=[tuple(p) for p in np.argwhere(q) if io.REG.props[V[tuple(p)]].get('hanging')!='false']; print('매달 데 없음',len(h),[(W3(p),str(N[p])) for p in h[:8]])
w=(N=='water'); lk=0; L=[]
for ax,sh in((0,-1),(1,1),(1,-1),(2,1),(2,-1)):
    r=np.roll(a,-sh,ax)&w; lk+=int(r.sum()); L+=[W3(p) for p in np.argwhere(r)[:3]]
print('새는 물',lk,L[:5])
# 속 공기에 닿는 변경(옛 겉 안쪽)
gz,gx=np.mgrid[-175:176,-175:176]; MM=np.maximum(abs(gx),abs(gz)); ins=np.zeros_like(a0)
lab0,_=ndi.label(a0&~np.isin(NM[A],['?'])); up=np.logical_and.accumulate(a0[::-1],0)[::-1]; room=a0&~up
for y in range(V.shape[0]): room[y]&=(MM<=96)
room=ndi.binary_dilation(room,np.ones((3,3,3))); ch=(V!=A)&room
for y in range(V.shape[0]): ch[y]&=(MM<=(min(95,124-(y-24)-3)))
print('속 방에 닿는 변경',int(ch.sum()),[(W3(p),str(NM[A[tuple(p)]]),str(N[tuple(p)])) for p in np.argwhere(ch)[:10]])
EM_={'lantern':15,'ochre_froglight':15,'pearlescent_froglight':15,'campfire':15,'soul_lantern':10,'soul_campfire':10,'candle':3,'end_rod':14}
LV=np.zeros(V.shape,np.int8)
for k,v in EM_.items(): LV[N==k]=v
op=a|np.isin(N,['water','lily_pad','iron_chain','lantern','white_stained_glass','jungle_leaves','candle'])|np.char.endswith(N,'_slab')|np.char.endswith(N,'_stairs')
for _ in range(15):
    m=LV.copy()
    for ax in range(3):
        m[tuple(slice(1,None) if i==ax else slice(None) for i in range(3))]=np.maximum(m[tuple(slice(1,None) if i==ax else slice(None) for i in range(3))],LV[tuple(slice(None,-1) if i==ax else slice(None) for i in range(3))]-1)
        m[tuple(slice(None,-1) if i==ax else slice(None) for i in range(3))]=np.maximum(m[tuple(slice(None,-1) if i==ax else slice(None) for i in range(3))],LV[tuple(slice(1,None) if i==ax else slice(None) for i in range(3))]-1)
    LV=np.where(op|(LV>0)&~op&np.isin(N,list(EM_)),m,LV)
up_=np.zeros_like(LV); up_[:-1]=LV[1:]; st=(H>=0)&~np.char.endswith(N,'_stairs')&~np.isin(N,['jungle_leaves']); 
for t,y0,y1,r0,r1 in(('주랑',3,3,99,136),('넓은 단',25,26,101,136),('둘째 단',54,54,73,84),('셋째 단',75,75,48,61),('꼭대기',102,104,0,28)):
    z=st[y0+24:y1+25]&(MM>=r0)&(MM<=r1); g=up_[y0+24:y1+25][z]; q=[W3((p[0]+y0+24,p[1],p[2])) for p in np.argwhere(z)[g==0]]; print('밤빛',t,'설 자리',len(g),'빛0',len(q),Counter((a//12*12,b,c//12*12) for a,b,c in q).most_common(5))
