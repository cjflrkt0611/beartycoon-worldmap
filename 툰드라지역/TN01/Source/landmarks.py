"""Volumetric masonry, gate, towers, vaulted bridge, vegetation. All y are block indices."""
import numpy as np,math,random,json
from pathlib import Path
from terrain import D,WP,QA,BR,BASE,CX,CZ,W,H
NAMES=['air','stone','andesite','coarse_dirt','grass_block','dirt_path','gravel','snow_block','tuff','bedrock','deepslate','water','ice','packed_ice','blue_ice','dirt','stone_bricks','cracked_stone_bricks','cobblestone','polished_andesite','stone_brick_slab','snow','spruce_log','spruce_leaves','stripped_spruce_log','spruce_planks','spruce_fence','lantern','mossy_stone_bricks','chiseled_stone_bricks','dark_oak_log','dark_oak_leaves','red_terracotta','brown_terracotta','waxed_oxidized_cut_copper','stone_brick_wall','short_grass','dead_bush','spruce_trapdoor','spruce_log_x','spruce_log_z','stripped_spruce_log_x','stripped_spruce_log_z','tuff_bricks','polished_tuff','moss_block','podzol','spruce_stairs_e','spruce_stairs_w','spruce_stairs_n','spruce_stairs_s','pale_oak_leaves','birch_leaves','yellow_terracotta','oak_log','oak_leaves']
def build():
 a=np.load(WP/'terrain.npz');h=a['height'];t=a['terrain'];road=a['road'];ice=a['ice'];slope=a['slope'];rng=random.Random(72164)
 out={};features=[];i=NAMES.index
 def put(x,y,z,k):
    if 0<=x<W and 0<=z<H and -64<=y<320:out[(int(x),int(y),int(z))]=int(k)
 def pillar(x,z,y0,y1,kind):
    for y in range(y0,y1+1):put(x,y,z,kind(x,y,z) if callable(kind) else kind)
 def stone(x,y,z):
    grain=((x*73856093)^(z*19349663)^(y*83492791))%53
    field=math.sin(x*.17+z*.08+y*.11)+math.sin(z*.24-y*.19)
    if field>1.18 and y<BASE+5:return 28 if grain%4 else 18
    if field<-.94:return 43 if grain%6 else 8
    return 17 if grain<7 else 18 if grain<10 else 16
 def foot(x,z,top):
    pillar(x,z,min(int(h[z,x])+1,top),top,stone)
 def arch_open(u,y,r,leg,base):
    return abs(u)<=r and y>=base and (y<=leg or (y-leg)**2+u*u<=(r+.35)**2)
 # Bridge spandrels above an elliptical vault, dressed archivolts on both visible faces.
 west,east,bz,deck=BR;mid=(west+east)//2
 for x in range(west,east+1):
    u=x-mid; spring=69;half=44
    underside=spring+int(32*math.sqrt(max(0,1-(u/half)**2))) if abs(u)<half else 54
    for z in range(bz-6,bz+7):
      ground=int(h[z,x]);face=abs(z-bz)>=5
      ymin=max(ground+1,underside if face else underside+2)
      for y in range(ymin,deck):
       k=19 if face and (y<underside+3 or y==deck-2) else stone(x,y,z);put(x,y,z,k)
      put(x,deck,z,19 if abs(z-bz)>=5 else 16 if (x//5+z//4)%7 else 43)
      if abs(z-bz)==6:
       put(x,deck+1,z,16)
       if (x-west)%6<3:put(x,deck+2,z,16)
       elif (x-west)%6==4:put(x,deck+2,z,21)
    if abs(u) in (42,43,44,45,46):
     for sign in (-1,1):
      for j in range(6,9):
       z=bz+sign*j;pillar(x,z,int(h[z,x])+1,deck+3,stone);put(x,deck+4,z,20)
 features.append({'name':'bridge','ends_xz':[[west,bz],[east,bz]],'deck_y':deck,'clear_deck_width':11})
 # Outer shell: low curtain, tall flanking keeps, crenellations and irregular breaks.
 def wall(x1,z1,x2,z2,base,height,thick=3,door=None,damage=0):
    horiz=(z1==z2);length=abs(x2-x1)+abs(z2-z1);sx=int(np.sign(x2-x1));sz=int(np.sign(z2-z1))
    for j in range(length+1):
     cx=x1+sx*j;cz=z1+sz*j
     ruin=max(0,math.sin(j/8.7+damage*.8)*.72+math.cos(j/13.8)*.46-.20) if damage else 0
     cap=base+height-int(damage*ruin)
     for n in range(-(thick//2),thick//2+1):
      x=cx+(0 if horiz else n);z=cz+(n if horiz else 0)
      for y in range(min(int(h[z,x])+1,base+1),cap+1):
       if door and arch_open(cx-door[0] if horiz else cz-door[0],y,door[1],base+door[2],base+1):continue
       # narrow slit openings along walls, open on both sides
       if j%23 in (8,9) and base+5<=y<=base+8 and not door:continue
       put(x,y,z,19 if y in (base+2,cap-1) and damage<5 else stone(x,y,z))
      if n==0 or thick==1:
       if j%6<3 and ruin<.7:pillar(x,z,cap+1,cap+2,16)
       elif (j//7)%3!=1:put(x,cap+1,z,21)
 def tower(cx,cz,r,tall,broken=0,enter='south'):
    top=BASE+tall;lo=BASE
    for x in range(cx-r-1,cx+r+2):
     for z in range(cz-r-1,cz+r+2):
      dx,dz=x-cx,z-cz;d=max(abs(dx),abs(dz));ch=abs(dx)+abs(dz)
      if d>r+1 or ch>r*2-1:continue
      if d<=r and ch<=r*2-3:foot(x,z,BASE)
      shell=(d>=r-1 or ch>=2*r-4)
      if d>r or ch>r*2-3:
       if d<=r+1 and ch<=2*r-1 and shell:
        pillar(x,z,min(int(h[z,x])+1,BASE+1),BASE+3,stone)
       continue
      crown=top-(int(max(0,math.sin(.24*dx+.31*dz)+.1)*broken) if broken else 0)
      for y in range(BASE+1,crown+1):
       if not shell:continue
       # open access inwards and slit windows.
       if dz>0 and abs(dx)<=2 and y<=BASE+5:continue
       if (abs(dx)<=1 and abs(dz)>=r-2 or abs(dz)<=1 and abs(dx)>=r-2) and (9<=y-BASE<=13 or tall-11<=y-BASE<=tall-6):continue
       if tall>34 and ((abs(dz)>=r-2 and min(abs(dx-4),abs(dx+4))<=1) or (abs(dx)>=r-2 and min(abs(dz-4),abs(dz+4))<=1)) and top-12<=y<=top-6:continue
       put(x,y,z,19 if y in (BASE+5,BASE+16,top-4) else stone(x,y,z))
      if shell:
       if ((dx+r)//3+(dz+r)//3)%2==0:pillar(x,z,crown+1,crown+3,16)
       else:put(x,crown+1,z,21)
      elif not broken or dz<0:
       put(x,top-3,z,25); 
       if (dx+2*dz)%7!=1:put(x,top-2,z,21)
    # Stairwell on the inner perimeter; gaps in landing for stair access.
    pts=[(x,-r+3) for x in range(-r+3,r-2)]+[(r-3,z) for z in range(-r+4,r-2)]+[(x,r-3) for x in range(r-4,-r+2,-1)]+[(-r+3,z) for z in range(r-4,-r+2,-1)]
    for y in range(1,tall-2):
     px,pz=pts[(y-1)%len(pts)];nx,nz=pts[y%len(pts)]
     face=47 if nx>px else 48 if nx<px else 50 if nz>pz else 49
     for inset in (0,1):
      x=cx+px-(int(np.sign(px))*inset if abs(px)==r-3 else 0);z=cz+pz-(int(np.sign(pz))*inset if abs(pz)==r-3 else 0)
      put(x,BASE+y,z,face)
      for cl in (1,2,3):put(x,BASE+y+cl,z,0)
    features.append({'name':'tower','center':[cx,cz],'radius':r,'crown_y':top+3})
 west,east,north,south=783,967,276,383
 wall(west,south,east,south,BASE,13,5,(876,6,5),2)
 wall(west,north,east,north,BASE,15,3,damage=9);wall(west,north,west,south,BASE,13,3,damage=5);wall(east,north,east,south,BASE,14,3,damage=7)
 for cx,cz,r,tall,broke in [(west,north,10,47,2),(east,292,11,43,0),(west,south-7,7,23,3),(east-1,south-5,8,25,4),(862,south,6,21,0),(890,south,6,20,1),(829,north+4,7,26,6)]:
    tower(cx,cz,r,tall,broke)
 # Dressed stone framing the arch on the approach side, window slits, engaged buttresses.
 for dx in range(-8,9):
    for y in range(BASE+1,BASE+15):
     if arch_open(dx,y,8,BASE+5,BASE+1) and not arch_open(dx,y,6,BASE+5,BASE+1):put(876+dx,y,south+3,19 if (abs(dx)+y)%7 else 29)
 for x in (799,816,835,849,903,921,941,954):
    for xx in (x-1,x,x+1):
     for y in range(BASE+1,BASE+12):
      put(xx,y,south+3,stone(xx,y,south+3))
      if y<BASE+7:put(xx,y,south+4,stone(xx,y,south+4))
     put(xx,BASE+12,south+3,20)
    for j in (0,1):
     for y in range(BASE+6,BASE+9):
      for z in range(south-2,south+3):put(x+6+j,y,z,0)
 # Ruined great hall: buttresses and actual arched clerestory voids, partly collapsed east end.
 for z in (292,315):
    for x in range(832,925):
     ux=(x-832)%16-8;cap=BASE+24-int(max(0,(x-899)/2.6))-int(max(0,math.sin(x*.19)*2))
     for q in (-1,0,1):
      zz=z+q
      for y in range(int(h[zz,x])+1,cap+1):
       if arch_open(ux,y,5,BASE+13,BASE+6) or (z==315 and abs(x-876)<5 and y<BASE+7):continue
       put(x,y,zz,stone(x,y,zz))
      if cap>=BASE+1:put(x,cap+1,zz,21)
     if (x-832)%16 in (0,1,2):
      zz=z+(2 if z==315 else -2);pillar(x,zz,int(h[zz,x])+1,cap-4,stone)
 wall(832,292,832,315,BASE,18,3,damage=6);wall(923,292,923,315,BASE,9,3,damage=6)
 # Traces of the old settlement away from the maintained road.
 for cx,cz,scale in [(625,685,15),(1008,575,11),(556,773,10),(744,713,8),(1032,442,8)]:
    base=int(h[cz,cx]);length=scale*2
    for xx in range(cx-scale,cx+scale+1):
     u=xx-cx;cap=base+int(max(2,6+3*math.sin(u/5)-abs(u)/6))
     for zz in (cz,cz+1):
      for yy in range(int(h[zz,xx])+1,cap+1):
       if not arch_open(u,yy,2,base+2,base+1):put(xx,yy,zz,stone(xx,yy,zz))
    for j in range(scale):
     x=cx-scale;z=cz+j;pillar(x,z,int(h[z,x])+1,base+max(1,5-j//3),stone)
 # Sparse groves and wind-sheared tree skeletons. Keep approaches, walls and water clear.
 treecounts={'spruce':0,'bare':0,'edge_mixed':0}
 def tree(tx,tz,mode,th,rad):
    by=int(h[tz,tx]); trunk=22 if mode=='spruce' else 30 if mode=='bare' else 54
    if mode=='spruce':
     for dy in range(3,th+2):
      rel=(dy-3)/(th-2);rr=max(0,int((1-rel)*rad+1.0-(dy%3)*.52))
      for dz in range(-rr,rr+1):
       for dx in range(-rr,rr+1):
        if dx*dx+dz*dz<=(rr+.18)**2 and by+dy>int(h[tz+dz,tx+dx]):put(tx+dx,by+dy,tz+dz,23)
     pillar(tx,tz,by+1,by+th,22);put(tx,by+th+2,tz,21)
    else:
     pillar(tx,tz,by+1,by+th-2,trunk)
     for j in range(4):
      axis=rng.randrange(4);dx,dz=((1,0),(-1,0),(0,1),(0,-1))[axis];length=rng.randrange(2,5);yy=by+th-3-j
      for s in range(1,length+1):
       xx=tx+dx*s;zz=tz+dz*s;put(xx,yy,zz,41 if dx else 42)
       if s%2:yy+=1;put(xx,yy,zz,24)
      if mode=='edge_mixed':
       for dz1 in range(-2,3):
        for dx1 in range(-2,3):
         for dy1 in range(-1,2):
          if dx1**2+dz1**2+dy1**2<6:put(xx+dx1,yy+dy1,zz+dz1,55)
    treecounts[mode]+=1
 for _ in range(6100):
    x=rng.randrange(7,W-7);z=rng.randrange(7,H-7)
    if road[z-6:z+7,x-6:x+7].any() or ice[z-5:z+6,x-5:x+6].any() or slope[z,x]>.61 or h[z,x]>181 or abs(x-CX)<130 and abs(z-CZ)<85 or abs(x-397)<83 and abs(z-596)<21:continue
    if any(abs(x-p)<30 and abs(z-q)<13 for p,q in [(625,685),(1008,575),(556,773),(744,713),(1032,442)]):continue
    grove=max(0.,math.sin(x/43+math.sin(z/81))*math.cos(z/57)+.33)
    chance=.017+.35*grove**2+(.35 if x<500 and z>830 else 0)
    if rng.random()>chance:continue
    if (x,int(h[z,x])+5,z) in out:continue
    mode='edge_mixed' if z>880 and x<450 and rng.random()<.4 else ('bare' if rng.random()<.16 else 'spruce')
    tree(x,z,mode,rng.randint(7,15) if mode=='spruce' else rng.randint(5,10),rng.randint(3,5))
 # Glacial erratic trains, clustered near low ridges, half-buried with snow on their lee shoulders.
 boulders=0
 for j in range(370):
    cx=rng.randint(12,W-13);cz=rng.randint(12,H-13)
    for q in range(rng.randint(2,6)):
     x=cx+rng.randint(-9,9);z=cz+rng.randint(-5,5)
     if not (6<x<W-6 and 6<z<H-6) or road[z-6:z+7,x-6:x+7].any() or ice[z-4:z+5,x-4:x+5].any() or slope[z,x]>.78 or abs(x-CX)<118 and abs(z-CZ)<68 or abs(x-397)<76 and abs(z-596)<19:continue
     rx=rng.uniform(1.3,4.5);rz=rng.uniform(1.2,3.3);ht=rng.uniform(1,3.9);base=int(h[z,x])-1
     for xx in range(x-int(rx),x+int(rx)+1):
      for zz in range(z-int(rz),z+int(rz)+1):
       disk=((xx-x)/rx)**2+((zz-z)/rz)**2
       if disk>1:continue
       top=base+int(ht*(1-disk)**.53);sy=int(h[zz,xx])
       if top<=sy:continue
       pillar(xx,zz,sy+1,top,2 if (j%4) else 8)
       if (xx-x)*.7+(zz-z)*.5<.4 and t[zz,xx]==0:put(xx,top+1,zz,21)
     boulders+=1
 # Compact explicit overlay is editor data as well as single source for serialization.
 arr=np.asarray([(x,y,z,k) for (x,y,z),k in out.items()],dtype='int16')
 np.savez_compressed(WP/'objects.npz',blocks=arr);(QA/'landmarks.json').write_text(json.dumps({'features':features,'trees':treecounts,'erratic_placements':boulders,'overlay_cells':len(arr)},indent=2))
 print('objects',len(arr),treecounts,flush=True)
if __name__=='__main__':build()

