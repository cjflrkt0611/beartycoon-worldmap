from 걷 import *
M=N.copy(); air=K.index('minecraft:air'); gr=K.index('minecraft:grass_block[snowy=false]'); c=0
for x in range(3151,3161):
    for z in range(3213,3216):
        i,j=z-OZ,x-OX
        if WATt[M[49,i,j]]: continue
        q=NOEMP[M[50:60,i,j]]; c+=int(q.sum()); M[50:60,i,j]=air; 
        if x>=3153: M[49,i,j]=gr
print('깎는 칸',c)
R=field(M); s=(3148-OX,3212-OZ,min(R[3148-OX,3212-OZ])); print(s)
P=bfs(R,s,None,.6,.6); print('점프 없이: 서쪽 못',[v[2]+40 for v in near(P,3168,3206)],'굴',[v[2]+40 for v in near(P,3229,3177)],'호숫가',[v[2]+40 for v in near(P,3312,3174)],'다리2',[v[2]+40 for v in near(P,3154,3219)],'광장 남',[v[2]+40 for v in near(P,3150,3226)])
for z in (3211,3212): print('깎은 뒤 북쪽 턱',z,[(x,[f+40 for f in R.get((x-OX,z-OZ),[])][:1]) for x in range(3151,3161)])
# 지금: 다리 없이 남북, 다리별 폭
R0=field(N); 
for nm,ban in(('다리1만',lambda v:3217<=v[1]+OZ<=3221 and v[0]+OX>3147 ),('다리2만',lambda v:3217<=v[1]+OZ<=3221 and 3121<v[0]+OX<3150)):
    P=bfs(R0,(3148-OX,3212-OZ,s[2]),lambda v,b=ban:b(v) or v[0]+OX<3142,.6,.6); print(nm,bool(near(P,3150,3226)))
# 낮은 머리
L=[]
for z in range(3165,3215):
    for x in range(3174,3277):
        if 50. in R0.get((x-OX,z-OZ),[]):
            k=50
            while k<134 and not NOEMP[N[k,z-OZ,x-OX]]: k+=1
            if k-50==2: L.append((x,z,str(NM[N[k,z-OZ,x-OX]])))
print('머리 2칸뿐',len(L),L)
# 곧은 물가 17칸의 칸별
for z in range(3192,3198): print(z,''.join('~' if WATt[N[49,z-OZ,x-OX]] else 's' for x in range(3214,3250)))
# 잔디 아래 흙 1칸 드러난 벽(굴 안) : 굴에 닿은 흙
g=np.load(D+'_판.npz')['cave']; q=ND.binary_dilation(g&AIRt[N])&np.isin(NM[N],['dirt','grass_block']); q[:,:,:3178-OX]=0; q[:,:,3272-OX:]=0; print('굴 속 벽 흙',int(q.sum()),[C(p) for p in np.argwhere(q)][:12])
