# ───── 5. 배, 말리는 줄, 천, 등
def boat(x,z,f,c):
    F_=Fr(B,x,-14,z,f)
    for v in range(0,9):
        hw=[0,1,2,2,2,2,2,1,0][v]
        for u in range(-hw,hw+1): F_.p(u,v,0,'spruce_planks'); (abs(u)==hw or v in(0,8)) and F_.p(u,v,1,'dark_oak_slab')
    F_.p(0,4,1,'dark_oak_log'); [F_.p(0,4,h,'dark_oak_fence') for h in range(2,7)]
    for h in range(3,7):
        for u in range(1,8-h): F_.p(u,4,h,c)
    F_.p(0,7,1,'barrel',facing='up',open='false'); BE.append((*F_.w(0,7),-13,'barrel')); F_.p(0,1,2,'lantern',hanging='false')
def boats():
    nb=0
    for x,z,f,c in((1522,2920,'north','white_wool'),(1518,2895,'south','light_blue_wool'),(1500,2925,'west','white_wool'),(1470,2968,'north','cyan_wool'),(1432,2990,'north','white_wool'),(1498,2870,'west','lime_wool')):
        F_=Fr(B,x,0,z,f); q=np.array([(F_.w(u,v)[1]-Z0,F_.w(u,v)[0]-X0) for u in range(-3,4) for v in range(-1,10)])
        if occ[q[:,0],q[:,1]].any() or not LAKE[q[:,0],q[:,1]].all(): continue
        boat(x,z,f,c); occ[q[:,0],q[:,1]]=1; nb+=1
    print('배',nb); return nb
# 판자길 등과 난간 기둥
nl_=0
for ln in DECKS:
    P_=line(ln)
    for k in range(6,len(P_),20):
        for sg in((1,-1) if k%40==6 else(-1,1)):
            a,b=P_[k]; c,e=P_[min(k+2,len(P_)-1)]; L_=np.hypot(c-a,e-b)+1e-6; x,z=int(round(a-(e-b)/L_*2*sg)),int(round(b+(c-a)/L_*2*sg)); i,j=z-Z0,x-X0
            if occ[i,j] and not LND[i,j] or not (LAKE[i,j] or LND[i,j]) or any(abs(x-h[0])+abs(z-h[1])<4 for h in HUT): continue
            y=int(LVL[i,j]); [B.s(x,yy,z,'stripped_spruce_log') for yy in range(int(G0[i,j])+1,y+2)]; B.s(x,y+2,z,'spruce_fence'); B.s(x,y+3,z,'lantern',hanging='false'); occ[i,j]=1; nl_+=1; break
# 생선 말리는 줄: 물가 빈터
nd=0; sp=np.argwhere((dc>2.5)&(dc<7)&~occ&~LAKE&(G<-9)); r.shuffle(sp)
for i,j in sp:
    if nd>=5: break
    q=np.s_[i-1:i+2,j-3:j+4]
    if occ[q].any() or LAKE[q].any() or np.ptp(G[q])>1 or B.P[int(G[i,j])+1-Y0:int(G[i,j])+4-Y0][(slice(None),)+q].any(): continue
    y=int(G[i,j]); x,z=j+X0,i+Z0
    for u in(-3,0,3): [B.s(x+u,yy,z,'spruce_fence') for yy in range(int(G[i,j+u])+1,y+3)]
    for u in(-2,-1,1,2): B.s(x+u,y+2,z,'spruce_fence'); 
    B.s(x-2,y+1,z+1,'barrel',facing='up',open='false') if G[i+1,j-2]==y else 0; occ[q]=1; nd+=1
print('판자길 등',nl_,'말림대',nd,'노점',ns)
