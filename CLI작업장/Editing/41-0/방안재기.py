"""방안별로 물을 넣었을 때 낚시 자리까지 거리가 얼마나 줄어드는지 어림(4칸 간격). 읽기만"""
import numpy as np, json
from scipy import ndimage as ND
from PIL import Image, ImageDraw, ImageFont
S=4; f=np.load('_흐름.npz'); dep,par,g,F=f['dep'],f['par'],f['g'],f['F']; q=np.load('_물전체.npz'); d=q['d'][:6000,:6000]; w=q['w'][:6000,:6000]
fish=(w>-999)&(ND.minimum_filter(w,5)==ND.maximum_filter(w,5))&(ND.minimum_filter(d,5)>=2); fs=fish[::S,::S]|(ND.uniform_filter(fish.astype(np.float32),S)[::S,::S]>.4); wet=(w>-999)[::S,::S]
nm=np.load('_물전체_n.npy',mmap_mode='r')[:6000:S,:6000:S]; NAT={'stone','andesite','diorite','granite','tuff','deepslate','dirt','grass_block','coarse_dirt','gravel','moss_block','rooted_dirt','podzol','mud','clay','sand','red_sand','sandstone','red_sandstone','terracotta','snow_block','ice','packed_ice','blue_ice','calcite','cobblestone','mossy_cobblestone','basalt','smooth_basalt','blackstone','magma_block','netherrack','dripstone_block','powder_snow','snow','packed_mud','dead_bush','farmland','dirt_path','water','lava','obsidian','bedrock',''}
u,iv=np.unique(np.asarray(nm),return_inverse=True); ok=np.array([(a in NAT) or a.endswith(('terracotta','_ore','_leaves','_log','_wood','_coral','_coral_block')) for a in u]); built=~ok[iv.reshape(nm.shape)]
def pool(x,z,area,lim=400):
    l,_=ND.label(dep>=1); i=l[z//S,x//S]
    if i==0: zz,xx=np.argwhere((l>0)[max(0,z//S-20):z//S+20,max(0,x//S-20):x//S+20])[0]; i=l[max(0,z//S-20)+zz,max(0,x//S-20)+xx]
    m=l==i; m[:]=m&(np.hypot(*np.ogrid[-(z//S):1500-z//S,-(x//S):1500-x//S])<lim/S) if False else m
    zz,xx=np.nonzero(m); k=np.hypot(zz-z//S,xx-x//S)*.5-dep[zz,xx]*2; o=np.argsort(k)[:area//(S*S)]; r=np.zeros_like(m); r[zz[o],xx[o]]=1; return ND.binary_opening(ND.binary_closing(r,iterations=2),iterations=1)
def stream(x,z,step=160):
    p=[]; c=(z//S)*1500+x//S
    while c>=0 and not(wet[c//1500,c%1500] and len(p)>6): p.append((c//1500,c%1500)); c=par[c//1500,c%1500]
    line=np.zeros(dep.shape,bool); cv=np.zeros_like(line)
    for a,b in p: line[a,b]=1
    for a,b in p[step//S//2::step//S]: cv[max(0,a-2):a+3,max(0,b-3):b+4]=1
    return line,cv,len(p)*S
P={'언1 북쪽 들 못':[('p',3088,2928,6000)],'언2 서쪽 못':[('p',2864,3076,3600)],'언3 마구간 곁 못':[('p',2700,3460,3600)],'언4 남쪽 못':[('p',3148,3496,3200)],'언5 동쪽 풍차 못':[('p',3664,3232,2600)],
'우1 북벼랑 폭포와 들판 개울':[('s',3330,2640)],'우2 언덕 서쪽 개울과 들판 호수':[('s',2435,3223),('p',2184,3012,14000)],'우3 사막 작은 오아시스 셋':[('p',4668,3324,3500),('p',4996,3780,3500),('p',4628,3036,2600)],'우4 설원 얼음 못 셋':[('p',4624,516,5000),('p',4228,720,3200),('p',4520,1256,5000)],'우5 화산 둘레 온천 못 셋':[('p',1796,712,4500),('p',1476,764,3000),('p',1860,1172,3000)],'우6 바람 고원 아래 못 둘':[('p',4720,2344,6000),('p',5504,1740,4500)],'우7 들판 못 둘':[('p',2056,2432,5000),('p',2756,2112,6000)]}
land=~wet&(g>-40); hill=np.zeros_like(land); hill[2690//S:3700//S,2450//S:3820//S]=1; main=land.copy(); main[4150//S:,2700//S:4200//S]=0
new=np.zeros_like(land); r_=json.load(open('_자리.json',encoding='utf8'))
pn=np.load('_판.npz'); c_=np.zeros((6000,6000),bool); c_[3080:3340,3040:3420]=pn['water']&~pn['tun']&(pn['cx']>3160); cave=c_[::S,::S]
def stat(extra,m): D=ND.distance_transform_edt(~(fs|extra))*S; return round(float(np.median(D[m]))),round(100*float((D[m]>200).mean()))
print('지금  맵',stat(new,main),'언덕',stat(new,hill&land)); base=cave; print('동굴 뒤 맵',stat(base,main),'언덕',stat(base,hill&land)); M={}
for t,L in P.items():
    m=np.zeros_like(land); fsh=np.zeros_like(land); ln=0
    for k in L:
        if k[0]=='p': r=pool(*k[1:]); m|=r; fsh|=ND.binary_erosion(r)
        else: a,b,l=stream(*k[1:]); m|=a|b; fsh|=b; ln+=l
    M[t]=(m,fsh); reg=(hill if t[0]=='언' else None); near=ND.binary_dilation(m,iterations=2)
    zz,xx=np.nonzero(m); print(t,'넓이',int(m.sum())*16,'길이',ln,'| 지은 것(4칸 간격)',int((built&near).sum()),sorted(collections_)[:0] if 0 else '','| 혼자 넣을 때 맵',stat(base|fsh,main),'언덕' if reg is not None else '',stat(base|fsh,hill&land) if reg is not None else '')
A=base.copy(); [A.__ior__(M[t][1]) for t in M if t[0]=='언']; print('언덕 못 다섯까지: 언덕',stat(A,hill&land),'맵',stat(A,main)); [A.__ior__(M[t][1]) for t in M]; print('모두: 맵',stat(A,main),'언덕',stat(A,hill&land))
np.savez_compressed('_방안.npz',**{t.split()[0]:np.stack(v) for t,v in M.items()},cave=cave,fs=fs,wet=wet,built=built)
