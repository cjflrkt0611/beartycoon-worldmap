from 공 import *
V,O=load(12); A,_=load(12,'전'); T=tabs(); N=names(); pas=T['pas']; ch=A!=V
nt=~pas&~tab(lambda n,p:n.endswith(('_leaves','_log','_wood','_wool','_fence')) or n in('lantern','hay_block','barrel','campfire'))
sf=lambda U:np.where(nt[U].any(0),U.shape[0]-1-np.argmax(nt[U][::-1],0),0)+O[1]
h0,h1=sf(A),sf(V); zz,xx=np.mgrid[O[2]:O[2]+V.shape[1],O[0]:O[0]+V.shape[2]]; ang=np.degrees(np.arctan2(zz-1938,xx-4938)); D=np.hypot(xx-4938,zz-1938)
def ring(h,y):
    r=[]
    for a in range(-180,180,5):
        m=(abs((ang-a+180)%360-180)<2.5)&(h>=y)&(D<60); q=np.sort(D[m]); 
        # 가운데에서 이어지는 바깥 끝
        k=0
        for v in q:
            if v-k>2.5: break
            k=v
        r.append(k)
    return np.array(r)
for y in range(162,182):
    r=ring(h1,y); print(y,'반지름 평균',round(r.mean(),1),'흔들림',round(r.std()/max(r.mean(),.1),3),'최소/최대',round(r.min(),1),round(r.max(),1))
# 동~남쪽 비탈 한 줄 단면
for a in(0,20,45,70,90,135,180,-90,-45):
    print(a,'단면',[int(h1[int(round(1938+d*np.sin(np.radians(a))))-O[2],int(round(4938+d*np.cos(np.radians(a))))-O[0]]) for d in range(6,56,2)])
# 불가 둘레 원형
q=tab(lambda n,p:n=='coarse_dirt')[V]&ch
f=np.argwhere(ch.any(0)&(np.hypot(xx-4911,zz-1941)<8)); 
print('불가 둘레 높이'); [print(z,' '.join(str(int(h1[z-O[2],x-O[0]])-150) for x in range(4902,4922))) for z in range(1932,1952)]
# 나무-돌탑 대조
tr=tab(lambda n,p:n.endswith(('_leaves','_log','_wood')) and not n.startswith('stripped')); l,k=ND.label(tr[A],np.ones((3,3,3))); t=l[166-O[1],1964-O[2],4936-O[0]]; m=l==t; print('돌탑이 자른 나무: 전 칸',int(m.sum()),'후 남은',int((m&tr[V]).sum()),'범위',[(int(q.start+o),int(q.stop+o)) for q,o in zip(ND.find_objects(l)[t-1],(O[1],O[2],O[0]))])
i=np.argwhere(m&tr[V]); print('잎·줄기 옆 새 돌',int((ND.binary_dilation(m&tr[V])&ch&nt[V]).sum()))
# 원래 돌담(전) 칸 변화
wl=tab(lambda n,p:n.endswith(('_bricks','_wall')) or n in('andesite','stone','cobblestone','polished_andesite','tuff'))[A]; print('원래 돌 칸 바뀜',int((wl&ch).sum()),'새 칸이 옛 돌담에 맞닿음',int((ch&~pas[V]&ND.binary_dilation(wl)).sum()))
b=ch&~pas[V]&ND.binary_dilation(wl); print(sorted({(int(x+O[0])//4*4,int(z+O[2])//4*4) for y,z,x in np.argwhere(b)})[:40])
