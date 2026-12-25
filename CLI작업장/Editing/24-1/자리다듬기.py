"""자리 다듬기(읽기만, 놓기 전 땅에서): 앞이 트이고 평평하고 지은 것·흙길·나무·물이 안 걸리는 곳. 인자: R 번호 [물|눈]"""
import sys; RR,k=map(int,sys.argv[1:3]); OPT=sys.argv[3:]; sys.argv=['x']; from 입구쓰기 import *; from scipy import ndimage as ND; from 원본모음 import D as SRC
ART=('planks','brick','stairs','slab','_wall','lantern','door','polished','chiseled','campfire','torch','banner','barrel','chest','carpet','concrete','wool','cut_','pillar','rail','bell','sign','ladder','cobblestone','fence','hay_block')
sx,sy,sz,p=SITE[k]; B=RR+64; y0=max(sy-60,-64); a=C.load_box(SRC,sx-B,sx+B+1,sz-B,sz+B+1,y0,sy+60); nm=np.array([q.split(':')[-1] for q in io.REG.names]); isn=lambda F:np.array([F(n) for n in nm]); 
art=isn(lambda n:any(q in n for q in ART) and 'moss_carpet' not in n)[a].any(0); wat=isn(lambda n:n in('water','lava','ice'))[a]; G=isn(lambda n:n in('grass_block','dirt','coarse_dirt','podzol','stone','andesite','gravel','moss_block','rooted_dirt','tuff','sand','red_sand','snow_block','mud','packed_mud','mycelium','deepslate','sandstone','red_sandstone','granite','diorite','cobbled_deepslate','smooth_basalt','basalt','blackstone','calcite','magma_block','clay','dirt_path','packed_ice','blue_ice') or n.endswith('terracotta'))[a]; TR=isn(lambda n:n.endswith(('_log','_wood')) or 'mushroom_block' in n or n=='mushroom_stem')[a]
top=np.where(G.any(0),len(a)-1-np.argmax(G[::-1],0),-400)+y0; tn=nm[np.take_along_axis(a,np.maximum(top-y0,0)[None],0)[0]]; trail=np.isin(tn,('coarse_dirt','dirt_path','gravel','packed_mud','rooted_dirt','sand') if p not in('사막',) else ()); snow=(isn(lambda n:n=='snow')[a].any(0))|(tn=='snow_block'); yy=np.arange(len(a))[:,None,None]+y0; wet=(wat&(yy>top[None])).any(0); tr=(TR&(yy>top[None])).any(0); wd=ND.distance_transform_edt(~wet); ad=ND.distance_transform_edt(~art); best=[]; q=np.hypot(*np.mgrid[-28:29,-28:29]); pq=lambda x_,z_:min(np.hypot(x_-v[0],z_-v[2]) for u,v in SITE.items() if u!=k)
for j in range(-RR,RR+1,3):
    for i in range(-RR,RR+1,3):
        s=lambda A:A[B+j-28:B+j+29,B+i-28:B+i+29]; y=top[B+j,B+i]; T=s(top)-y
        if y<sy-40 or np.abs(T[q<=17]).max()>4 or T[q<=27].min()<-14 or wd[B+j,B+i]<27 or ad[B+j,B+i]<30: continue
        ps=pq(sx+i,sz+j)
        if ps<470: continue
        t=int(s(tr)[q<=21].sum()); tl=int(s(trail)[q<=22].sum()); sn=float(s(snow)[q<=28].mean()); w_=wd[B+j,B+i]
        for f_ in(1,-1):
            f=(top[B+j+18:B+j+49,B+i-5:B+i+6] if f_>0 else top[B+j-48:B+j-17,B+i-5:B+i+6])-y; ft=int((tr[B+j+18:B+j+44,B+i-6:B+i+7] if f_>0 else tr[B+j-43:B+j-17,B+i-6:B+i+7]).sum()); up,dn=int(f.max()),int(-f.min())
            sc=np.abs(T[q<=17]).mean()*4+np.abs(T[q<=27]).max()*1.2+max(up-2,0)*3+max(dn-5,0)*1.0+t*2+ft*.8+tl*.12+max(45-ad[B+j,B+i],0)*.3+np.hypot(i,j)*.05+(f_<0)*2+('물' in OPT)*max(w_-40,0)*.3+('눈' in OPT)*(1-sn)*60+max(510-ps,0)*.1
            best.append((round(float(sc),1),sx+i,int(y)+1,sz+j,'남' if f_>0 else '북',f'둘레 {T[q<=27].min()}~{T[q<=27].max()} 앞 {-dn}~{up} 나무 {t}/{ft} 흙길 {tl} 지은것 {ad[B+j,B+i]:.0f} 물 {w_:.0f} 눈 {sn:.0%} 옮김 {np.hypot(i,j):.0f} 옆사당 {ps:.0f}'))
print(k,SITE[k][:3],len(best)); near=[]
for e in sorted(best):
    if all(np.hypot(e[1]-n[1],e[3]-n[3])>15 for n in near): near.append(e); print('  ',*e)
    if len(near)>=5: break
