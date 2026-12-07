"""삼각설치 뒤 바뀐 열의 뜬 블록을 블록 이름·건물 상자 안팎으로 나눔(읽기만)."""
import sys, json, gzip, collections
from pathlib import Path
import numpy as np
WS=Path(__file__).resolve().parents[2]; sys.path.insert(0,str(WS/'Source'))
import b31_io as io, b94_lib as L
BK=WS/'백업/15-0/삼각_전/region'
_,root=io.parse(gzip.decompress((L.AW/'data/bt_place/command_storage.dat').read_bytes()))
BOX=[{k:io.gint(e['box'][1],k) for k in ('x1','y1','z1','x2','y2','z2')} for e in root['data'][1]['contents'][1]['s'][1]['log'][1][1] if 'box' in e]
S=json.load(open(WS/'Editing/15-0/삼각_설치자리.json',encoding='utf8')); TOP={d['번호']:d['꼭대기'] for d in json.load(open(WS/'QA/15-0/삼각설치.json',encoding='utf8'))['자리별']}; R={'대':110,'중':75,'소':42}
out={}
for s in S:
    r0=int(R[s['size']]*1.6); x0,z0=s['cx']-r0,s['cz']-r0; x1,z1=x0+2*r0-1,z0+2*r0-1
    # 봉화탑은 기록 없음 → 자리 상자 근사 ±8
    extra=[{'x1':TOP[s['no']][0]-10,'x2':TOP[s['no']][0]+10,'z1':TOP[s['no']][2]-10,'z2':TOP[s['no']][2]+10}] if s['no']==7 else []
    V,(X0,Z0)=L.read_box(x0,z0,x1,z1); B,_=L.read_box(x0,z0,x1,z1,base=BK); N=io.REG.names
    D=V!=B; col=D.any(0)
    air=np.array([n in('air','cave_air') for n in N])[V]; wat=np.array([n=='water' for n in N])[V]
    plant=np.array([n in('short_grass','tall_grass','fern','large_fern','bush','lily_pad','seagrass','tall_seagrass','leaf_litter','wildflowers','sugar_cane','kelp','kelp_plant') or n.endswith(('_leaves','_log','tulip','flower','orchid')) for n in N])[V]
    solid=~air&~wat&~plant
    fl=solid&np.roll(air,1,0)&np.roll(air,-1,0)&col[None]; fl[:124]=False
    c=collections.Counter(); pts=[]
    for y,z,x in zip(*np.nonzero(fl)):
        X,Y,Z=int(X0+x),int(y-64),int(Z0+z)
        inb=any(b['x1']<=X<=b['x2'] and b['z1']<=Z<=b['z2'] for b in BOX+extra)
        c[('안' if inb else '밖')+':'+N[V[y,z,x]]]+=1
        if not inb and len(pts)<4: pts.append((X,Y,Z,N[V[y,z,x]], N[B[y,z,x]]))
    out[s['no']]={'분류':dict(c.most_common(8)),'밖_예':pts}
    print(s['no'],dict(c.most_common(6)),pts[:3],flush=True)
json.dump(out,open(WS/'QA/15-0/삼각_뜬분류.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
