"""빠졌을 때 나올 수 있나(직접 짠 걷기). 땅: 발 칸·머리 칸 빔, 밑이 꽉 찬 칸이나 발 칸이 아래 반블록. 1칸 뛰어오르기(머리 위 한 칸 더 빔), 내려서기·떨어지기는 자유.
물: 물 안 상하좌우, 수면 칸(위가 물 아님)에서 뭍은 같은 높이(발 y)나 한 칸 위(발 y+1, 곧 수면 칸과 같은 높이 블록 위)까지만. 떨어지는 물을 타고 오름은 켜고 끔"""
from 읽기 import *
from scipy import ndimage as ND
ST=np.array([[[0]*3]*3,[[0,1,0],[1,1,1],[0,1,0]],[[0]*3]*3])
def masks(p,A):
    n=p.T(lambda n,q:(n in AIR or PL(n) or WT(n,q)))[A]; w=p.T(WT)[A]; fl=p.T(lambda n,q:n=='water' and q.get('level')!='0')[A]
    hb=p.T(lambda n,q:n.endswith('_slab') and q.get('type')=='bottom')[A]; fen=p.T(lambda n,q:n.endswith(('_fence','_wall')) or 'lantern' in n)[A]; return n,w,fl,hb,~n&~hb&~fen
def U(a): b=np.zeros_like(a); b[1:]=a[:-1]; return b
def D(a): b=np.zeros_like(a); b[:-1]=a[1:]; return b
def side(a):
    b=np.zeros_like(a); b[:,1:]|=a[:,:-1]; b[:,:-1]|=a[:,1:]; b[:,:,1:]|=a[:,:,:-1]; b[:,:,:-1]|=a[:,:,1:]; return b
def flood(M,start,climb=True):
    n,w,fl,hb,sol=M; u1=D(n); u1[-1]=1; u2=D(u1); u2[-1]=1; land=((n&~w&U(sol))|hb)&u1; surf=w&~D(w)&u1; ok=land|(n&(u1))|w; seen=np.zeros_like(n); seen[start]=1; fr=seen.copy()
    while fr.any():
        new=side(fr)&(land|n)&u1|side(fr&w)&w
        new|=side(U(fr&land&u2))&land|side(U(fr&surf&u2))&land
        new|=D(fr&~land)&n|D(fr&w)&w
        new|=U(fr&(w if climb else w&~fl))&w
        fr=new&~seen; seen|=fr
    return seen,land,surf
def rim(s): return [int(s[:,0].sum()),int(s[:,-1].sum()),int(s[:,:,0].sum()),int(s[:,:,-1].sum())]
if __name__=='__main__':
    p=P('폭'); ox,oy,oz=p.O
    for t,A in(('전',p.V),('후',p.N)):
        M=masks(p,A); n,w,fl,hb,sol=M; s0=w&~D(w)&~fl; s0[56:]=0; l,c=ND.label(s0,ST)
        for i in range(1,c+1):
            q=np.argwhere(l==i)
            if len(q)<3: continue
            st=tuple(q[len(q)//2]); r=[]
            for climb in(True,False):
                s,land,su=flood(M,st,climb); r.append((int((s&land).sum()),rim(s&land)))
            print(t,'물 Y',int(st[0])+oy,'칸',len(q),'가운데',(int(q[:,2].mean())+ox,int(q[:,1].mean())+oz),'| 폭포 타고 오름 O: 밟는 칸, 북남서동 끝',r[0],'| X:',r[1],flush=True)
