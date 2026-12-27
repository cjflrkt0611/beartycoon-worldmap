"""28-0 마무리검사.py 굴|새벽|고목 걷기|빛"""
from 마무리도구 import *; import time; import 지금그림 as J; t0=time.time(); w,m=sys.argv[1:3]; J.SC['로비']=('새벽녘',(2940,3370,2980,3350,60,215)); T=lambda *a:print(f'[{time.time()-t0:.0f}s]',*a,flush=True)
V,O=rd(f'끝_{w}.npz'); A,_=J.load({'굴':'굴','새벽':'로비','고목':'큰고목'}[w]); W=lambda p:(int(p[2])+O[0],int(p[0])+O[1],int(p[1])+O[2])
ST={'굴':(1064,1158,56),'새벽':(3068,3228,90),'고목':(1050,2945,-10)}[w]
def start(st,x,z,y): 
    for r in range(8):
        for a in range(-r,r+1):
            for c in range(-r,r+1):
                k=np.nonzero(st[:,z+a-O[2],x+c-O[0]])[0]
                if len(k): 
                    b=k[abs(k+O[1]-y).argmin()]
                    if abs(b+O[1]-y)<9: return (int(b),z+a-O[2],x+c-O[0])
if m=='걷기':
    lo,hi={'굴':(0,120),'새벽':(0,90),'고목':(0,110)}[w]; R=[]
    for q in(A,V):
        q=q[lo:hi]; D,st=walk(q,(1,1,1)); s=start(st,*ST); D,st=walk(q,s); R.append((D,st)); T('시작',W((s[0]+lo,s[1],s[2])),'닿는 칸',int((D>=0).sum()))
    D0,D1=R[0][0],R[1][0]
    if w!='굴':
        for e in json.load(open('../../QA/22-8/건물재기.json',encoding='utf8')):
            x,y,z=e['자리']; a,h,l=e['크기']; i,j=z-O[2],x-O[0]
            if not(12<i<V.shape[1]-12 and 12<j<V.shape[2]-12): continue
            s=np.s_[max(0,y-O[1]-6):y-O[1]+9,max(0,i-l//2-2):i+l//2+3,max(0,j-a//2-2):j+a//2+3]; f=lambda D:(int((D[s]>=0).sum()),int(D[s][D[s]>=0].min()) if (D[s]>=0).any() else -1); print('건물',e['번호'],e.get('이름',''),e['자리'],'전',f(D0),'후',f(D1))
    N=Nm(V)
    for nm in('lectern','cake','campfire','decorated_pot','spruce_door','barrel'):
        c=np.argwhere(N.isin([nm])&(V!=A)); g=[ (D1[max(0,y-2):y+3,max(0,i-3):i+4,max(0,j-3):j+4]>=0).any() for y,i,j in c]; bad=[W(c[k]) for k in range(len(c)) if not g[k]]; print(nm,len(c),'못 가까이',len(bad),bad[:12])
    st1=R[1][1]; T('')
    # 못 돌아 나오는 구덩이: 닿지만 시작으로 못 가는 칸은 1칸 오르기·사다리뿐이라 근사로 잼
    np.savez_compressed(f'_걷기_{w}.npz',D=(D1>=0),st=st1)
else:
    y1={'굴':V.shape[0],'새벽':75,'고목':90}[w]; V=V[:y1]; A=A[:y1]; P=Nm(V).isin(PLN[:1]+['iron_chain']); fu=lut(full,V); st=np.zeros(V.shape,bool); st[1:-1]=fu[:-2]&P[1:-1]&P[2:]
    L1=light(V); L0=light(A); print('밝기 셈')
    p0=A==AIR; s0=np.zeros(V.shape,bool); s0[1:-1]=lut(full,A)[:-2]&p0[1:-1]&p0[2:]
    zn=ND.binary_dilation((V!=A).any(0),iterations=3); 
    for t,L,s in(('전',L0,s0),('후',L1,st)): q=s&zn[None]; print(t,'설 자리',int(q.sum()),'빛 0',int((q&(L==0)).sum()),f'{(q&(L==0)).sum()/max(1,q.sum()):.0%}')
    if w=='굴': g=np.load('_동굴안_길.npz'); q=st&ND.binary_dilation(g['RD'],iterations=2)[None]&(abs(np.arange(V.shape[0])[:,None,None]+O[1]-g['G'][None])<4); print('길 둘레 빛0',int((q&(L1==0)).sum()),'/',int(q.sum()),[W(p) for p in np.argwhere(q&(L1==0))[::60][:12]])
    np.save(f'_빛_{w}.npy',L1); T('')
