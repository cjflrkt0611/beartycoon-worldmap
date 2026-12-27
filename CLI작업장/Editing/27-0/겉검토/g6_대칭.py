from g2_그래프 import *
V=full(); O=full('겉_지금'); K=io.REG.keys; Rr=165
v=V[:, 250-Rr:251+Rr,250-Rr:251+Rr]; o=O[:, 250-Rr:251+Rr,250-Rr:251+Rr]; ch=v!=o; n=2*Rr+1
nm=io.REG.names; pr=io.REG.props
CL={'prismarine_bricks':'면색','lapis_block':'면색','orange_terracotta':'면색','yellow_terracotta':'면색','cyan_wool':'면깃','blue_wool':'면깃','orange_wool':'면깃','yellow_wool':'면깃'}
F=['south','east','north','west']
def key(i,rt=0,mir=False):
    p=dict(pr[i]); a=CL.get(nm[i],nm[i])
    if 'facing' in p and p['facing'] in F:
        j=(F.index(p['facing'])+rt)%4
        if mir: j={0:0,2:2,1:3,3:1}[j]
        p['facing']=F[j]
    if p.get('axis') in('x','z') and rt%2: p['axis']={'x':'z','z':'x'}[p['axis']]
    if 'shape' in p and mir: p['shape']=p['shape'].translate(str.maketrans({}))
    return a+str(sorted(p.items()))
ids_={}
def cv(rt,mir=False):
    t=np.zeros(len(nm),np.int64)
    for i in np.unique(v): t[i]=ids_.setdefault(key(int(i),rt,mir),len(ids_)+1)
    return t[v]
# (x,z)->(z,-x) 남→동 : 동면 칸 (w,-u). 남 배열을 돌려 견줌
base=cv(0); gz,gx=np.mgrid[-Rr:Rr+1,-Rr:Rr+1]
def rotarr(A,k):   # A[y,z,x] 남 → k번 돌림
    for _ in range(k): A=np.flip(A.transpose(0,2,1),1)
    return A
rc=lambda A,k: rotarr(A,k)
AIRID=ids_[key(int(np.unique(v)[[nm[i] for i in np.unique(v)].index('air')]))]
inv={b:a for a,b in ids_.items()}
def rep(t,D,A,B,lim=14):
    m=np.maximum(abs(gx),abs(gz)); q=np.argwhere(D); print(f'== {t}: 다른 칸 {len(q)}')
    if not len(q): return
    lab,nn=ndi.label(D,np.ones((3,3,3))); sz=np.bincount(lab.ravel())[1:]; bx=ndi.find_objects(lab)
    for c in np.argsort(-sz)[:lim]:
        s=bx[c]; p=np.argwhere(lab[s]==c+1)[0]+[a.start for a in s]; print('  ',int(sz[c]),'칸 x',s[2].start-Rr,s[2].stop-1-Rr,'y',s[0].start-64,s[0].stop-1-64,'z',s[1].start-Rr,s[1].stop-1-Rr,'예',(int(p[2])-Rr,int(p[0])-64,int(p[1])-Rr),inv.get(int(A[tuple(p)])),'↔',inv.get(int(B[tuple(p)])))
if __name__=='__main__':
    # 겉만: 두 쪽 중 한쪽이라도 바뀐 칸 또는 단 위
    MM=np.maximum(abs(gx),abs(gz)); shell=np.zeros(v.shape,bool)
    for y in range(-14,132): shell[y+64]=(MM>=(97 if y<26 else min(98,124-y)-2))&(MM<=(134 if y<4 else 138 if y<30 else 160)) if y>=3 else (MM>=133)&(MM<=153)
    for k in(1,2,3):
        B=rc(cv(k),k); D=(base!=B)&shell; rep(f'남면을 {k}번 돌린 것과 다름',D,base,B)
    M=np.flip(cv(0,True),2); D=(base!=M)&shell; rep('좌우(x) 거울',D,base,M)
    M=np.flip(cv(0,False),2) 
