import sys; sys.path.insert(0,'/home/claude/scripts')
from common import *
from scipy import ndimage as nd
g=np.load('rb_ground.npy').astype(np.float32);water=np.load('m/water.npy');own=np.load('m/owner05.npy');wz=np.load('m/wzones.npy')
pas=np.load(U/'접경_공백지대/mask.npy',mmap_mode='r')
S=4; G=g[::S,::S];Wt=water[::S,::S];O=own[::S,::S];Z=wz[::S,::S];P=np.asarray(pas[::S,::S])
pairs={1:(1,2),2:(3,4),3:(4,5),4:(6,2),5:(6,5),6:(6,7),7:(2,12),8:(5,7)}
NAMES={1:'W1 화산–엘프',2:'W2 황혼–툰드라',3:'W3 툰드라–바람',4:'W4 로비–엘프',5:'W5 로비–바람(강 상류)',6:'W6 로비–사막',7:'W7 엘프–늪',8:'W8 바람–사막',9:'W9 본토–네 섬',10:'W10 늪 남쪽 해안',11:'W11 나머지 연결지대'}
SET_SCORE={1:4,2:5,3:6,4:2,5:3,6:4,7:2,8:4,9:3,10:3,11:None}
SET_W={1:'180–220',2:'280–340',3:'320–380',4:'120–160',5:'노드형 약 580×600',6:'200–240',7:'120–160',8:'200–240',9:'육지측 80–140 + 해역',10:'160–220',11:'100–160 기본'}
SET_BOX={1:[1450,1700,2229,2419],2:[3020,1130,3789,1709],3:[3900,1290,4499,2209],4:[1630,2390,2299,3369],5:[3740,1920,4320,2520],6:[4160,2470,4729,2879],7:[1090,3260,1569,3979],8:[4160,1720,5880,3320],9:[2424,3851,5398,5747],10:[700,4200,2740,5520]}
def hscore(d): d=abs(d); return 0 if d<25 else (1 if d<75 else 2)
rows=[]
for j in range(1,12):
    m=Z==j
    if not m.any(): continue
    zz,xx=np.nonzero(m); area=int((wz==j).sum())
    landm=m&~Wt
    r=dict(id=j,name=NAMES[j],area=area,bbox_xz=[int(xx.min())*S,int(zz.min())*S,int(xx.max())*S+3,int(zz.max())*S+3],centroid_xz=[int(xx.mean())*S,int(zz.mean())*S],
           land_frac=round(float(landm.sum()/m.sum()),3),zone_ground_mean=round(float(G[landm].mean()),1) if landm.any() else None,
           zone_ground_p5_p95=[int(np.percentile(G[landm],5)),int(np.percentile(G[landm],95))] if landm.any() else None,
           settings_bbox=SET_BOX.get(j),settings_score=SET_SCORE[j],settings_width=SET_W[j])
    # thickness: 2*max inscribed distance
    dist=nd.distance_transform_edt(m)*S; r['max_thickness']=int(2*dist.max())
    if j in pairs:
        a,b=pairs[j]; near=nd.distance_transform_edt(~m)*S
        for side,k in (('a',a),('b',b)):
            q=(O==k)&(near<=250)&~Wt
            r[f'side_{side}']=IDS[k]; r[f'side_{side}_mean']=round(float(G[q].mean()),1); r[f'side_{side}_p50']=int(np.median(G[q]))
        r['dh_mean']=round(r['side_b_mean']-r['side_a_mean'],1); r['height_subscore']=hscore(r['dh_mean'])
    elif j==9:
        near=nd.distance_transform_edt(~m)*S
        qa=(O==0)&(near<=250)&~Wt&(G>=63)&~np.isin(O,[8,9,10,11]); qb=np.isin(O,[8,9,10,11])&~Wt&(G>=63)
        r['side_a']='본토 해안';r['side_a_mean']=round(float(G[qa&(Z!=9)].mean()),1);r['side_b']='네 섬';r['side_b_mean']=round(float(G[qb].mean()),1)
        r['dh_mean']=round(r['side_b_mean']-r['side_a_mean'],1);r['height_subscore']=hscore(r['dh_mean'])
    elif j==10:
        near=nd.distance_transform_edt(~m)*S
        q=(O==12)&(near<=250)&~Wt; r['side_a']='늪';r['side_a_mean']=round(float(G[q].mean()),1);r['side_b']='바다(수면 Y62)';r['side_b_mean']=62.0
        r['dh_mean']=round(62-r['side_a_mean'],1);r['height_subscore']=hscore(r['dh_mean'])
    # agreement with Passages
    if j<=10:
        a=wz==j; b=np.asarray(pas)==j; inter=int((a&b).sum()); r['passages_area']=int(b.sum()); r['iou_with_passages']=round(inter/max(1,int((a|b).sum())),3)
    rows.append(r); print(json.dumps(r,ensure_ascii=False))
# W5 node as defined by user decision (X3740-4320, Z1920-2520), excluding region cores
node=np.zeros_like(own,bool); node[1920:2521,3740:4321]=True; node&=own==0
nw=water&node
print('W5 node box non-region area',int(node.sum()),'water cols',int(nw.sum()),'ground mean',round(float(g[node&~water].mean()),1))
json.dump(dict(zones=rows,w5_node=dict(box=[3740,1920,4320,2520],non_region_area=int(node.sum()),water_columns=int(nw.sum()),ground_mean=round(float(g[node&~water].mean()),1))),open('m/zones.json','w'),ensure_ascii=False,indent=1)
