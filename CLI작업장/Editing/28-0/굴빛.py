"""화산 속 어두운 자리에 빛: 길섶 돌등, 그 밖은 바위에 빛버섯(shroomlight). 끝_굴.npz 를 고치고 목록 다시"""
from 마무리도구 import *; import 지금그림 as J; V,O=rd('끝_굴.npz'); A,_=J.load('굴'); g=np.load('_동굴안_길.npz'); RD,G=g['RD'],g['G']; r=np.random.default_rng(5); L=light(V); ch=V!=A
P=Nm(V).isin(['air','iron_chain']); st=np.zeros(V.shape,bool); st[1:-1]=lut(full,V)[:-2]&P[1:-1]&P[2:]; near=ND.binary_dilation(ch.any(0)); nat=Nm(V).isin(['tuff','basalt','smooth_basalt','dripstone_block','cobbled_deepslate','stone','blackstone','coarse_dirt'])
rd2=ND.binary_dilation(RD,iterations=5)&~ND.binary_dilation(RD); wall=B=Bd(V,O); V=B.V; k=[0,0]
D=np.argwhere(st&(L==0)&near[None]); D=D[r.permutation(len(D))]; lit=L.astype(np.int16)
def add(y,z,x,p):   # 대충 빛: 택시 거리로 어림(벽은 뒤에 다시 셈)
    a=np.s_[max(0,y-9):min(V.shape[0],y+10),max(0,z-9):min(V.shape[1],z+10),max(0,x-9):min(V.shape[2],x+10)]; q=np.ogrid[a]; np.maximum(lit[a],np.where(sum(abs(u-v) for u,v in zip(q,(y,z,x)))<=9,3,0),out=lit[a])
for _ in range(2):
    for y,z,x in D:
        if lit[y,z,x]>0: continue
        c=[(y+dy,z+a,x+b) for a in range(-4,5) for b in range(-4,5) for dy in(-1,0,1) if 0<=z+a<V.shape[1] and 0<=x+b<V.shape[2] and rd2[z+a,x+b] and st[y+dy,z+a,x+b] and P[y+dy+2,z+a,x+b] and nat[y+dy-1,z+a,x+b]]
        if c: 
            q=c[r.integers(len(c))]; V[q]=B.id('cobbled_deepslate_wall'); V[q[0]+1,q[1],q[2]]=B.id('lantern'); add(q[0]+1,q[1],q[2],0); k[0]+=1; P[q]=0; st[q]=0
        elif nat[y-1,z,x] and not RD[z,x]:
            for t in range(int(r.integers(1,4))):
                a,b=(0,0) if t==0 else r.integers(-1,2,2); q=(y-1,min(max(z+a,0),V.shape[1]-1),min(max(x+b,0),V.shape[2]-1))
                if nat[q] and V[q[0]+1,q[1],q[2]]==AIR: V[q]=B.id('shroomlight')
            add(y,z,x,0); k[1]+=1
    lit=light(V).astype(np.int16); D=np.argwhere(st&(lit==0)&near[None]); D=D[r.permutation(len(D))]; print('돌등',k[0],'빛버섯',k[1],'남은 빛0',len(D))
print('받침',support(V,V!=A),'이음',connect(V,V!=A)); u,i=np.unique(V,return_inverse=True); np.savez_compressed('끝_굴.npz',v=i.reshape(V.shape).astype(np.uint16),keys=np.array([io.REG.keys[q] for q in u]),o=np.array(O)); listing('28-0_화산속',V,O)
