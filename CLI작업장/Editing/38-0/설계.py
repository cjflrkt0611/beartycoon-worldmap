"""38-0 새벽녘 건물 10채 실내 새로 꾸미기(정본은 읽기만). python 설계.py [번호…] → 안_<번호>.npz(바뀐 칸), 물건_<번호>.json(선반 물건)
칸막이 X=(세로줄 c, r0, r1, 문 r…) Z=(가로줄 r, c0, c1, 문 c…). 방 = (씨앗 c,r, 쓰임)"""
from 살림 import *
W_={2:('oak','green','stripped_oak_log','bricks','brick_stairs'),3:('oak','gray','stripped_oak_log','stone_bricks','stone_brick_stairs'),4:('oak','blue','stripped_oak_log','stone_bricks','stone_brick_stairs'),6:('oak','orange','stripped_oak_log','bricks','brick_stairs'),7:('oak','brown','stripped_oak_log','cobblestone','cobblestone_stairs'),8:('dark_oak','purple','stripped_oak_log','mud_bricks','mud_brick_stairs'),9:('oak','cyan','stripped_oak_log','stone_bricks','stone_brick_stairs'),10:('oak','red','stripped_oak_log','bricks','brick_stairs'),11:('oak','pink','stripped_oak_log','bricks','brick_stairs'),20:('oak','lime','stripped_oak_log','bricks','brick_stairs')}
# 쓰임: (벽 묶음 차례, 가운데 차례, 창 밑, 벽을 채우는 몫)
쓰임={
'목공방':(['목공대','벽난로','연장벽','목공대','짐더미','큰화분'],['작업상','목재더미'],['창가통','창가책상','창가작업대','창가상자'],.7),
'거실':(['벽난로','책장','깃발','화분대','긴의자','그릇장','큰화분'],['식탁3','차상'],['창가긴의자','창가화분','창가책장','창가밥상','창가서랍'],.6),
'부엌':(['조리대','화덕','그릇장','짐선반','곡식'],['식탁3','식탁2'],['창가통','창가화분','창가조리대','창가밥상'],.75),
'침실':(['침대','옷장','책상','세면대','화분대'],['깔개','차상'],['창가책상','창가화분','창가서랍','창가침대'],.6),
'가족침실':(['두침대','옷장','침대','장난감','책상','세면대'],['깔개','차상'],['창가책상','창가긴의자','창가침대','창가서랍'],.65),
'객실':(['침대','옷장','책상','침대','세면대','벽난로'],['깔개','깔개','차상'],['창가긴의자','창가화분','창가서랍','창가책상'],.55),
'합숙':(['이층침대','이층침대','옷장','침대','이층침대','무기장','세면대'],['식탁3','차상'],['창가통','창가긴의자','창가침대','창가상자'],.7),
'대장':(['용광로','작은용광로','모루대','담금질','무기장','모루대','짐선반'],['작업상'],['창가통','창가작업대','창가상자'],.7),
'무기가게':(['무기장','진열장','모루대','무기장','짐선반','깃발'],['진열상','작업상'],['창가통','창가긴의자','창가서랍','창가작업대'],.65),
'곡식창고':(['곡식','짐선반','곡식','연장벽','짐더미'],['곡식더미','짐가운데','보따리'],['창가통','창가상자','창가서랍'],.6),
'창고':(['짐선반','짐더미','술통벽','곡식','베틀','짐선반'],['짐가운데','목재더미','보따리'],['창가통','창가상자','창가서랍'],.75),
'다락창고':(['짐더미','곡식','짐선반','술통벽','베틀'],['보따리','짐가운데','목재더미','곡식더미'],['창가통','창가상자'],.5),
'접수':(['알림판','책장','지도대','깃발','긴의자','큰화분','무기장'],['지도상','차상'],['창가긴의자','창가화분','창가서랍','창가책장'],.6),
'서고':(['넓은책장','책장','넓은책장','책상','책장','지도대'],['책읽기'],['창가책상','창가긴의자','창가책장','창가책장'],.8),
'열람실':(['책장','책상','넓은책장','깃발','책장','화분대'],['책읽기','차상'],['창가책상','창가화분','창가책장','창가긴의자'],.7),
'회의실':(['지도대','책장','깃발','무기장','벽난로','큰화분'],['회의상','식탁5','지도상'],['창가긴의자','창가서랍','창가화분','창가책장'],.55),
'휴게실':(['벽난로','술통벽','그릇장','긴의자','악기','깃발','큰화분'],['식탁5','식탁3','차상'],['창가긴의자','창가화분','창가밥상','창가서랍'],.6),
'집무실':(['책장','책상','지도대','벽난로','깃발','화분대'],['지도상','차상'],['창가책상','창가화분','창가책장','창가서랍'],.65),
'훈련실':(['무기장','짐선반','무기장','깃발','긴의자'],['작업상'],['창가통','창가긴의자','창가상자'],.5),
'장터':(['진열장','짐선반','진열장','술통벽','베틀','짐더미'],['진열상','짐가운데'],['창가통','창가상자','창가서랍'],.6),
'상점':(['진열장','그릇장','진열장','짐선반','약장','베틀','화분대'],['진열상'],['창가통','창가화분','창가서랍','창가상자'],.75),
'사무실':(['책상','지도대','책장','알림판','짐선반','화분대'],['회의상','작업상'],['창가책상','창가책장','창가서랍'],.65),
'재단실':(['베틀','옷장','베틀','짐선반','책상','깃발'],['작업상'],['창가통','창가긴의자','창가책상','창가서랍'],.65),
'실험실':(['실험대','약장','넓은책장','표본장','실험대','약장'],['실험상'],['창가책상','창가화분','창가실험대','창가책장'],.75),
'약초방':(['약장','화분대','표본장','곡식','큰화분','약장'],['실험상','진열상'],['창가화분','창가실험대','창가서랍'],.7),
'온실':(['큰화분','화분대','표본장','큰화분','화분대'],['진열상','차상'],['창가화분','창가화분','창가긴의자'],.7),
'식당':(['벽난로','그릇장','술통벽','긴의자','깃발','큰화분'],['식탁5','식탁3'],['창가긴의자','창가화분','창가밥상','창가밥상'],.55),
'연회장':(['악기','벽난로','술통벽','깃발','그릇장','큰화분'],['긴상','식탁5'],['창가긴의자','창가화분','창가밥상','창가서랍'],.55),
'술집':(['술통벽','그릇장','벽난로','술통벽','악기','깃발'],['식탁3','차상'],['창가긴의자','창가밥상','창가서랍'],.65),
'로비':(['알림판','벽난로','긴의자','깃발','책장','큰화분','옷장'],['식탁3','차상'],['창가긴의자','창가화분','창가책장','창가서랍'],.55),
'찻방':(['책장','화분대','긴의자','그릇장','큰화분'],['차상','책읽기'],['창가긴의자','창가화분','창가밥상','창가책장'],.6),
'방앗간':(['곡식','짐더미','곡식','짐선반','술통벽','연장벽'],['맷돌','짐가운데','짐가운데'],['창가통','창가상자','창가작업대'],.55),
'방앗간집':(['조리대','침대','옷장','벽난로','책상','그릇장'],['식탁3'],['창가긴의자','창가화분','창가침대','창가조리대','창가서랍'],.6),
}
안={
2:{99:([],[(8,8,'목공방')]),104:([('X',12,3,11,7)],[(7,8,'가족침실'),(16,8,'거실')]),108:([],[(8,8,'다락창고')])},
3:{91:([],[(15,4,'대장'),(6,30,'무기가게')]),96:([('X',10,26,34,32),('X',20,26,34,29),('Z',12,12,18,15)],[(5,30,'침실'),(15,30,'거실'),(24,30,'재단실'),(15,5,'합숙'),(15,18,'창고')]),100:([('X',15,26,34,30)],[(8,30,'다락창고'),(20,30,'합숙')])},
4:{125:([('Z',10,3,9,6),('Z',20,3,9,6),('X',15,24,32,28),('Z',21,25,31,28)],[(12,4,'접수'),(6,15,'휴게실'),(6,28,'창고'),(23,28,'식당'),(28,15,'서고'),(28,4,'로비')]),
   130:([('Z',10,3,9,6),('Z',20,3,9,6),('X',12,24,32,28),('X',20,24,32,28),('Z',21,25,31,28),('Z',9,25,31,28),('X',14,1,7,4)],[(8,4,'회의실'),(19,4,'집무실'),(6,15,'열람실'),(6,28,'객실'),(16,28,'훈련실'),(26,28,'객실'),(28,15,'집무실')]),
   134:([('Z',10,3,9,6),('Z',20,3,9,6),('X',12,24,32,28),('X',20,24,32,28),('Z',21,25,31,28),('Z',9,25,31,28),('X',14,1,7,4)],[(8,4,'합숙'),(19,4,'휴게실'),(6,15,'합숙'),(6,28,'객실'),(16,28,'찻방'),(26,28,'객실'),(28,15,'재단실')]),
   138:([('X',16,24,32,28)],[(8,4,'다락창고'),(6,15,'서고'),(10,28,'다락창고'),(25,28,'합숙'),(28,15,'창고')])},
6:{90:([('Z',11,3,11,5,8),('Z',41,3,11,5,8)],[(18,5,'창고'),(5,25,'장터'),(15,45,'사무실')]),
   95:([('Z',12,3,11,7),('Z',21,3,10,6),('Z',31,3,10,6),('Z',41,3,10,6),('X',15,1,10,6),('X',15,42,51,46)],[(6,6,'로비'),(21,6,'집무실'),(6,16,'사무실'),(6,26,'서고'),(6,36,'사무실'),(8,46,'부엌'),(21,46,'식당')]),
   99:([('Z',12,3,11,7),('Z',21,3,10,6),('Z',31,3,10,6),('Z',41,3,10,6),('X',15,1,10,6),('X',15,42,51,46)],[(6,6,'찻방'),(21,6,'침실'),(6,16,'객실'),(6,26,'객실'),(6,36,'객실'),(8,46,'합숙'),(21,46,'휴게실')]),
   103:([('Z',25,3,10,7)],[(18,6,'다락창고'),(6,18,'창고'),(6,34,'다락창고'),(18,46,'재단실')])},
7:{96:([],[(20,30,'방앗간'),(20,55,'방앗간집')]),101:([],[(20,40,'창고')]),104:([],[(45,20,'곡식창고')]),112:([],[(20,20,'목공방')]),119:([],[(20,20,'휴게실')]),126:([],[(20,20,'찻방')])},
8:{111:([],[(20,5,'서고'),(5,8,'서고'),(13,15,'열람실')]),116:([('Z',9,11,17,14)],[(6,5,'침실'),(22,5,'서고'),(14,16,'열람실')]),120:([],[(5,5,'다락창고'),(22,5,'집무실'),(14,16,'찻방')])},
9:{92:([('Z',14,35,42,38),('X',22,15,21,18)],[(38,7,'약초방'),(28,18,'실험실'),(13,18,'서고'),(5,19,'표본')]),
   97:([('Z',14,35,42,38),('X',18,15,21,18),('X',28,15,21,18)],[(38,7,'실험실'),(13,18,'열람실'),(23,18,'서고'),(35,18,'실험실')]),
   101:([('Z',14,35,42,38),('X',18,15,21,18),('X',28,15,21,18)],[(38,7,'합숙'),(13,18,'침실'),(23,18,'침실'),(35,18,'찻방')]),
   105:([('X',26,15,21,18)],[(38,7,'온실'),(16,18,'다락창고'),(33,18,'약초방')])},
10:{93:([],[(10,17,'식당'),(18,6,'술집')]),98:([('Z',14,2,16,6)],[(6,9,'객실'),(8,18,'객실'),(18,6,'객실')]),102:([('Z',14,2,16,6)],[(6,9,'객실'),(8,18,'객실'),(18,6,'객실')]),106:([],[(8,16,'다락창고'),(18,6,'찻방')]),110:([],[(18,6,'객실')]),114:([],[(18,6,'열람실')]),118:([],[(18,6,'찻방')])},
11:{97:([('X',16,10,18,14)],[(8,14,'부엌'),(22,14,'술집'),(33,14,'식당')]),102:([('Z',10,29,39,34),('Z',20,29,39,34)],[(15,14,'다락창고'),(34,6,'합숙'),(34,15,'연회장'),(34,25,'가족침실')]),106:([('Z',15,30,39,34)],[(33,8,'다락창고'),(33,22,'합숙')])},
20:{90:([('Z',11,16,23,20),('Z',23,16,23,19)],[(10,6,'상점'),(20,17,'상점'),(20,29,'창고')]),95:([('X',13,1,9,5),('Z',11,16,23,20),('Z',22,16,23,19)],[(8,5,'침실'),(18,5,'거실'),(20,17,'부엌'),(20,29,'재단실')]),99:([('X',13,1,9,5)],[(8,5,'객실'),(18,5,'객실'),(20,22,'창고')]),103:([],[(10,4,'다락창고')])},
}
쓰임['표본']=(['표본장','책장','큰화분','책상'],['차상'],['창가화분'],.6)
# 원래 벽 한 겹에 막혀 못 가던 위층: 두 칸 폭 문간(세계 좌표 x,z)
트기={3:[(96,[(3090,3292),(3091,3292)])],4:[(138,[(3238,3224),(3239,3224)])],8:[(120,[(3163,3026),(3163,3027)]),(120,[(3157,3031),(3158,3031)])],11:[(102,[(3078,3129),(3078,3130)])],10:[(106,[(3299,3147)])],20:[(99,[(3140,3158),(3141,3158)])]}
깔개색=dict(거실='red',침실='brown',가족침실='green',객실='red',합숙='gray',접수='blue',서고='brown',열람실='green',회의실='blue',휴게실='brown',집무실='red',사무실='gray',재단실='light_gray',로비='red',찻방='green',연회장='red',방앗간집='brown')
def 든것(i):
    import b94_lib as LB; x0,x1,z0,z1,y0,y1=상자(i); K=set()
    for X in range(x0-1>>4,(x1+1>>4)+1):
        for Z in range(z0-1>>4,(z1+1>>4)+1):
            p=io.payload((LB.AR/f'r.{X>>5}.{Z>>5}.mca').read_bytes(),(Z&31)*32+(X&31)); _,r=io.parse(p)
            for e in (r['block_entities'][1][1] if 'block_entities' in r else []):
                if ('Items' in e and len(e['Items'][1][1])) or 'LootTable' in e or 'Book' in e: K.add(tuple(io.gint(e,t) for t in 'xyz'))
    return K
def NPC칸(x0,x1,z0,z1):
    from 카드 import G; return [(p[0],p[1],p[2]) for g in G for p in g['사람'].values() if x0<=p[0]<=x1+1 and z0<=p[2]<=z1+1]
밖소품={(x,97,z) for x in range(3064,3068) for z in range(3120,3123)}|{(3076,91,3271),(3076,92,3271),(3078,91,3271),(3076,91,3274),(3078,91,3275),(3095,93,3273),(3038,90,3230),(3040,90,3230),(3040,91,3230),(3040,90,3233),(3038,90,3234),(3130,90,3171),(3130,91,3171),(3128,90,3178),(3128,91,3178),(3225,125,3234)}
버릴=('chest','barrel','crafting_table','bookshelf','potted_','flower_pot','loom','lectern','composter','stonecutter','cartography_table','fletching_table','campfire','furnace','smoker','cauldron','brewing_stand','smithing_table','grindstone','anvil','hay_block','_carpet')
def 만들기(i,log=print):
    V,nm,O=읽기(i,1); A=V.copy(); rng=np.random.default_rng(i); w,c,lg,br,bs=W_[i]; P=dict(나무=w,색=c,통=lg,벽돌=br,벽돌계단=bs); F=가구(P); M=가운데(P); M['깔개']=(3,3,[]); x0,x1,z0,z1,y0,y1=상자(i); npc=NPC칸(x0,x1,z0,z1); full=든것(i); items={}; REP=[]
    r0,f0,h0,d0=방(i,V,nm); 문간={}
    for y_,L_ in 트기.get(i,[]):
        for x_,z_ in L_:
            k_=y_-O[1]; V[k_:k_+2,z_-O[2],x_-O[0]]=AIR; 문간.setdefault(y_,[]).append((z_-O[2],x_-O[0]))
    for y,(parts,rooms) in 안[i].items():
        k=y-O[1]; r,f,h,d=방(i,V,np.array(io.REG.names).astype(str)); near=lambda z,x,n=2.6:any(abs(p[1]-y)<3 and np.hypot(p[0]-O[0]-x-.5,p[2]-O[2]-z-.5)<n for p in npc)
        # 1) 흩어진 옛 가구 치우기(사람 곁·물건 든 상자·벽돌 화덕은 남김)
        cur=np.array(io.REG.names).astype(str); 가구칸=np.array([any(q in n for q in 버릴) for n in cur])[V[k:k+3]].any(0); inroom=ND.binary_dilation(r[k],iterations=2,mask=r[k]|가구칸)&~np.pad(np.zeros((V.shape[1]-2,V.shape[2]-2),bool),1,constant_values=True)
        for dy in(0,1,2):
            for z,x in np.argwhere(inroom):
                n=cur[V[k+dy,z,x]]
                if (x+O[0],y+dy,z+O[2]) in 밖소품 or (i==3 and y==91 and ('campfire' in n or 'furnace' in n)): continue
                if dy and 'pot' in n and not (cur[V[k,z,x]] in('air','cave_air') or any(q in cur[V[k,z,x]] for q in 버릴) or cur[V[k,z,x]].endswith(('_slab','_stairs','_fence'))): continue   # 창턱 화분은 그대로
                if any(q in n for q in 버릴) and not near(z,x) and (x+O[0],y+dy,z+O[2]) not in full and (r[max(0,k-1):k+3,max(0,z-1):z+2,max(0,x-1):x+2]).any() and not (i==11 and x<9 and y==97): V[k+dy,z,x]=AIR
        # 2) 칸막이: 벽 재질을 그대로 잇고, 창·계단과 부딪히면 한두 칸 옮김
        nm2=np.array(io.REG.names).astype(str); r,f,h,d=방(i,V,nm2); plas=B('white_terracotta'); post=B('stripped_dark_oak_log'); stairs=(r[k+1]|r[k-1])&~r[k]; 
        문칸=np.zeros(V.shape[1:],bool)
        for t,a,b0,b1,*door in parts:
            best=None
            for sh in(0,1,-1,2,-2,3,-3,4,-4):
                L=[(q,a+sh) if t=='X' else (a+sh,q) for q in range(b0-2,b1+3)]; L=[(z,x) for z,x in L if 0<=z<V.shape[1] and 0<=x<V.shape[2]]; on=[q for q in L if r[k][q]]; 토막=[]
                for q in on:
                    if 토막 and abs(q[0]-토막[-1][-1][0])+abs(q[1]-토막[-1][-1][1])==1: 토막[-1].append(q)
                    else: 토막.append([q])
                while len(토막)>1 and len(토막[0])<3: 토막.pop(0)      # 벽 너머 처마 밑 자투리는 뺌
                while len(토막)>1 and len(토막[-1])<3: 토막.pop()
                on=[q for t_ in 토막 for q in t_]
                if len(on)<3: continue
                zz=[q[0] for q in on]; xx=[q[1] for q in on]; e=[(min(zz)-1,on[0][1]),(max(zz)+1,on[0][1])] if t=='X' else [(on[0][0],min(xx)-1),(on[0][0],max(xx)+1)]
                bad=sum('glass' in nm2[V[k+j][q]] or nm2[V[k+j][q]].endswith('_door') for q in e for j in(0,1,2)); 뚫=(max(zz)-min(zz)+max(xx)-min(xx)+1)-len(on); st=sum(stairs[max(0,z-2):z+3,max(0,x-2):x+3].any() for z,x in on); bn=sum(near(z,x,1.6) for z,x in on)
                on_=np.zeros_like(r[k]); on_[tuple(np.array(on).T)]=1; za,zb,xa,xb=max(0,min(zz)-2),max(zz)+3,max(0,min(xx)-2),max(xx)+3; lw,_=ND.label((r[k]&~on_)[za:zb,xa:xb]); q0=on[len(on)//2]   # 둘레에서 양옆이 이어져 있으면 벽 노릇을 못 함
                옆=[lw[q[0]-za+(0 if t=='X' else e_),q[1]-xa+(e_ if t=='X' else 0)] for q in on for e_ in(-1,1)]; 새는=bool((set(옆[::2])&set(옆[1::2]))-{0}) or not any(옆[::2]) or not any(옆[1::2])
                if 새는: continue
                막=bad*1.3+뚫*2+st*3+bn*9+abs(sh); sc=막+bad*4
                if 막<10 and (best is None or sc<best[0]): best=(sc,on)
            if best is None: REP.append((y,'칸막이 못 둠',t,a,best and best[0])); continue
            on=best[1]; D={(q+j) for q in door for j in(0,1)}; 
            for z,x in on:
                q=z if t=='X' else x; top=k
                while top<V.shape[0]-1 and nm2[V[top,z,x]] in('air','cave_air','lantern','iron_chain') and top<k+7: top+=1
                if q in D: 문칸[z,x]=1
                for j in range(k,top):
                    if q in D and j<k+2+(top-k>3): continue
                    e_=min(abs(q-m) for m in D) if D else 9; V[j,z,x]=post if (q not in D and e_==1) or q in(on[0][0 if t=='X' else 1],on[-1][0 if t=='X' else 1]) else B('dark_oak_slab',type='top') if q in D and j==k+2+(top-k>3) else plas if j>k else B('stone_bricks') if k<14 and y==min(안[i]) else B('dark_oak_planks')
        nm2=np.array(io.REG.names).astype(str); r,f,h,d=방(i,V,nm2); up=r[k+1]|r[k-1]; lad=nm2[V[k]]=='ladder'; hole=np.array([n in('air','cave_air') for n in nm2])[V[k-1]]&np.array([n in('air','cave_air') for n in nm2])[V[k]]; hole&=ND.binary_dilation(r[k]) 
        lab,_=ND.label(r[k]); doors=[]
        for t,a,b0,b1,*door in parts: pass
        # 문·계단·사람 자리: 길로 이어 비워 둠
        keep=ND.binary_dilation(up&~r[k],iterations=2)|ND.binary_dilation(lad,iterations=2)|ND.binary_dilation(d[k],iterations=2)|ND.binary_dilation(hole&~r[k],iterations=1)
        N=[(int(p[2]-O[2]),int(p[0]-O[0])) for p in npc if abs(p[1]-y)<2.5]
        for z,x in N: keep[z-1:z+2,x-1:x+2]=1
        slabdoor=문칸&r[k]; keep|=ND.binary_dilation(slabdoor,iterations=2)
        for z,x in 문간.get(y,[]): keep[z-2:z+3,x-2:x+3]=1; slabdoor[z,x]=1   # 새로 튼 문간도 방 경계
        keep&=r[k]
        # 길: 비워 둔 덩이끼리 가장 짧은 길
        from collections import deque
        def path(mask):
            L,nL=ND.label(mask,np.ones((3,3))); out=np.zeros_like(mask); 
            if nL<2: return out
            seen={1}; src=np.argwhere(L==1); tree=[tuple(q) for q in src]
            while True:
                Q=deque(tree); par={q:None for q in tree}; hit=None
                while Q:
                    q=Q.popleft()
                    if L[q] and L[q] not in seen: hit=q; break
                    for a_,b_ in((1,0),(-1,0),(0,1),(0,-1)):
                        p=(q[0]+a_,q[1]+b_)
                        if p not in par and r[k][p]: par[p]=q; Q.append(p)
                if hit is None: return out
                seen.add(L[hit]); 
                q=hit
                while q is not None: out[q]=1; tree.append(q); q=par[q]
                tree+=[tuple(q) for q in np.argwhere(L==L[hit])]
        way=path(keep); 
        # 방 나누기: 문 칸을 막고 덩이로
        m=r[k]&~slabdoor; lab,nl=ND.label(m); 
        for (cx,cz,use) in rooms:
            q=np.argwhere(lab>0); t=q[np.argmin(((q-[cz,cx])**2).sum(1))] if len(q) else None
            if t is None: continue
            C=lab==lab[tuple(t)]; lab[C]=0; n0=int(C.sum()); wl,cl,wn,fill=쓰임[use]; 큰=n0>110
            S=방판(V,k,C,rng,keep&C); T0=sum((~S.C0[z+dz,x+dx]) for z,x in np.argwhere(C) for dx,dz in DIR.values()); used=0; reps=0
            # 가운데 먼저(큰 방은 줄지어), 그다음 벽
            침대칸=0
            if use in('합숙','객실','침실','가족침실'):   # 침대부터
                for g in (['이층침대','이층침대'] if use=='합숙' else ['두침대'] if use=='가족침실' else [])+['침대','홑침대','창가침대']:
                    if 침대칸>=max(1,n0//60): break
                    L=F[g]; pos=S.벽자리(max(q[0] for q in L)+1); rng.shuffle(pos); pos=sorted(pos,key=lambda q:q[0])
                    for _,dd,z,x in pos:
                        if S.벽(z,x,dd,L,g): 침대칸+=1; used+=2; break
            got=0; area=C.copy(); dist=ND.distance_transform_cdt(np.pad(C,1),'chessboard')[1:-1,1:-1]; mc=max(1,n0//45)
            cl=list(cl); rng.shuffle(cl) if use in('침실','객실','가족침실') else None
            for g,좁힘 in ([('가운데침대',1)]*max(1,n0//60) if use in('합숙','객실','침실','가족침실') and not 침대칸 else [])+[(g,3 if n0>70 else 2) for g in cl*3]+[(g,2) for g in cl*4]:   # 넓은 곳 먼저, 좁고 긴 방은 옆으로 한 칸 길만 남겨도 둠
                if got>=mc: break
                w_,d_,L=M[g]; cand=[]
                for ro in(0,1):
                    ww,dd=(w_,d_) if not ro else (d_,w_)
                    for z,x in np.argwhere(C):
                        if z+dd>C.shape[0] or x+ww>C.shape[1]: continue
                        bx=dist[z:z+dd,x:x+ww]
                        if bx.min()<좁힘 or not S.C[z:z+dd,x:x+ww].all() or S.R[z:z+dd,x:x+ww].any(): continue
                        cand.append((-int(bx.min()),abs(z+dd/2-np.argwhere(C)[:,0].mean())+abs(x+ww/2-np.argwhere(C)[:,1].mean()) if not got else 0,ro,int(z),int(x)))
                for _,_,ro,z,x in sorted(cand)[:40]:
                    cells={}
                    for u,v,hh,b in L:
                        n,p=b if isinstance(b,tuple) else (b,{}); p=dict(p)
                        if ro:
                            u,v=v,u
                            if 'facing' in p: p['facing']={'north':'west','west':'north','south':'east','east':'south'}.get(p['facing'],p['facing'])
                            if p.get('axis') in('x','z'): p['axis']='z' if p['axis']=='x' else 'x'
                        cells[(k+hh,z+v,x+u)]=B(n,**p)
                    if S.tryput(cells,None,(),g):
                        got+=1; ww,dd=(w_,d_) if not ro else (d_,w_); S.R[max(0,z-1):z+dd+1,max(0,x-1):x+ww+1]=1
                        # 깔개
                        깔=깔개색.get(use)
                        if 깔:
                            for zz in range(z-1,z+dd+1):
                                for xx in range(x-1,x+ww+1):
                                    if S.C[zz,xx] and S.air(k,zz,xx) and not slabdoor[zz,xx] and full is not None: V[k,zz,xx]=B(깔+'_carpet')
                        break
            S.R|=way&C; order=list(wl)*4; 창=0
            for name in order:
                if used>=fill*T0: break
                L=F[name]; W=max(q[0] for q in L)+1; pos=S.벽자리(W); rng.shuffle(pos); pos=sorted(pos,key=lambda q:q[0]); reps+=1
                if reps>len(wl) and S.done[name]>=2+n0//90: continue
                for _,dd,z,x in pos:
                    if S.벽(z,x,dd,L,name): used+=W; break
            glass=lambda z,x,dd:any(q in S.n(k+1,z+DIR[dd][1],x+DIR[dd][0]) for q in('pane','glass')); W0=sum(glass(z,x,dd) for z,x in np.argwhere(C) for dd in DIR); 창=0; miss=0; order=list(wn); rng.shuffle(order)
            for name in order*8:
                if 창>=.62*W0 or miss>len(wn)+2: break
                L=F[name]; W=max(q[0] for q in L)+1; pos=[q for q in S.벽자리(W) if any(glass(q[2]+DIR[CW[OPP[q[1]]]][1]*u,q[3]+DIR[CW[OPP[q[1]]]][0]*u,q[1]) for u in range(W))]; rng.shuffle(pos); hit=0
                for _,dd,z,x in pos:
                    if S.벽(z,x,dd,L,name): hit=sum(glass(z+DIR[CW[OPP[dd]]][1]*u,x+DIR[CW[OPP[dd]]][0]*u,dd) for u in range(W)); break
                창+=hit; miss=0 if hit else miss+1
            # 아직 휑한 자리(가구에서 세 칸 넘게 떨어진 곳)에 작은 것 하나씩
            작은='작은짐' if '창고' in use or use in('방앗간','장터') else '작은화분'; w_,d_,L=M[작은]
            for _ in range(6):
                빈=ND.distance_transform_cdt(np.pad(S.C,1),'chessboard')[1:-1,1:-1]*S.C; c_=[(z,x) for z,x in np.argwhere((빈>=3)&~S.R) if S.C[z:z+d_,x:x+w_].all() and S.C[z:z+d_,x:x+w_].size==w_*d_]
                if not c_: break
                z,x=max(c_,key=lambda q:빈[q])
                if not S.tryput({(k+hh,z+v,x+u):B(b[0],**b[1]) if isinstance(b,tuple) else B(b) for u,v,hh,b in L},None,(),작은): S.R[z,x]=1
            for q,it in S.items.items(): items[q]=it
            # 등: 가까이 빛이 없으면 천장에 매닮
            EMI=('lantern','campfire','lava','torch','candle','glowstone','shroomlight','ochre','sea_l')
            nmx=np.array(io.REG.names).astype(str); li=np.array([any(e in n for e in EMI) and 'chain' not in n for n in nmx])[V[k:k+6]].any(0); 
            for z,x in sorted(map(tuple,np.argwhere(C)),key=lambda q:-dist[q]):
                if dist[z,x]<2: break
                if li[max(0,z-4):z+5,max(0,x-4):x+5].any(): continue
                j=k+2
                while j<V.shape[0]-1 and nmx[V[j,z,x]] in('air','cave_air') and j<k+9: j+=1
                if j-k<3 or not np.array(h)[j,z,x]: continue
                V[j-1,z,x]=B('lantern',hanging='true'); li[z,x]=1
                if j-k>5: V[j-1,z,x]=B('iron_chain',axis='y'); V[j-2,z,x]=B('lantern',hanging='true')
            REP.append((y,use,n0,dict(S.done),int(S.C.sum()),[(int(a[1])+O[0],int(a[0])+O[2]) for a in np.argwhere(C)]))
    # 식탁마다 케이크가 있던 것을 셋에 하나만 남기고 촛불·꽃으로
    nmz=np.array(io.REG.names).astype(str)
    for n_,q in enumerate(np.argwhere((nmz[V]=='cake')&(V!=A))):
        if n_%3: V[tuple(q)]=B('potted_poppy') if n_%3==1 else B('candle',candles='2',lit='true',waterlogged='false')
    ch=np.argwhere(V!=A)
    np.savez_compressed(f'안_{i}.npz',V=V,A=A,O=np.array(O),keys=np.array(io.REG.keys)); json.dump([[int(q[2])+O[0],int(q[0])+O[1],int(q[1])+O[2],it] for q,it in items.items() if 'shelf' in io.REG.names[V[q]]],open(f'물건_{i}.json','w',encoding='utf8'))
    return i,len(ch),REP
if __name__=='__main__':
    ks=list(map(int,sys.argv[1:])) or list(안)
    with Pool(5) as p:
        for i,n,R in p.imap(만들기,ks,chunksize=1):
            print('■',i,이름[i],'바뀐 칸',n)
            for a in R: print('   ',*a[:5])
