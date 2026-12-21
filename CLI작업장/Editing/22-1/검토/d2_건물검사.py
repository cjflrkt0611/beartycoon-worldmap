"""22-1 독립검토 2~7(읽기만): 건물 상자 안 남은 가루·자갈, 받침, 문·통로, 레아루카리아, 블록 이름, 재료 비율·띠."""
import sys, json, pickle, collections, zipfile, math
from pathlib import Path
HERE = Path(__file__).parent; WS = HERE.parents[2]
sys.path.insert(0, str(WS/'Source')); sys.path.insert(0, str(WS/'Editing/22-0'))
import numpy as np, b31_io as io, b94_lib as L
import 건물대조 as G
BK = WS/'백업/15-1/22-1_화산재_전/region'
diff = pickle.load(open(HERE/'diff.pkl', 'rb'))
summ = json.load(open(WS/'QA/22-1/재바꿈_요약_씀.json', encoding='utf8'))
E = G.log_entries()
keys = io.REG.keys
def nm(s): return s.split('[')[0].split(':')[-1]
EMPTY = lambda s: nm(s) in ('air','cave_air','void_air','water','lava','bubble_column') or nm(s).endswith(('_carpet','torch')) or nm(s) in ('short_grass','fern','dead_bush','snow','light')
def box(d):
    b = d['box']; return min(b['x1'],b['x2']), max(b['x1'],b['x2']), min(b['z1'],b['z2']), max(b['z1'],b['z2']), b['y1'], b['y2']
R = {}
# 5. 레아루카리아
raya = [(i, d) for i, d in enumerate(E) if d.get('label') == '레아루카리아' and d.get('box')]
rr = []
for i, d in raya:
    x1,x2,z1,z2,y1,y2 = box(d)
    n = sum(1 for (x,y,z) in diff if x1-2<=x<=x2+2 and z1-2<=z<=z2+2)
    rr.append(dict(기록=i, 상자=[x1,y1,z1,x2,y2,z2], 변경=n))
n_fixed = sum(1 for (x,y,z) in diff if 1549<=x<=1868 and 4524<=z<=4914)
R['5_레아'] = dict(기록=rr, 지시상자변경=n_fixed)
print('5', R['5_레아'])
# 건물별
ASH = ('gray_concrete_powder','light_gray_concrete_powder','gravel')
NEW = ('smooth_basalt','gray_concrete','tuff','andesite','dead_tube_coral_block','light_gray_concrete')
names_all = set(); per = []; float_=[]; lone=[]; air2solid=[]; doorrep=[]; leftover=[]
for s in summ:
    i = s['기록']; d = E[i]; x1,x2,z1,z2,y1,y2 = box(d); M = 4
    A, (ox,oz) = L.read_box(x1-M, z1-M, x2+M, z2+M)
    B, _ = L.read_box(x1-M, z1-M, x2+M, z2+M, base=BK)
    ya, yb = max(-64, y1-15), min(319, y2+3)
    def at(V,x,y,z): return keys[V[y+64, z-oz, x-ox]]
    # 이름 모으기
    for u in np.unique(A[ya+64:yb+65, z1-oz-M:z2-oz+M+1, x1-ox-M:x2-ox+M+1]): names_all.add(keys[u])
    # 2. 남은 가루·자갈
    left = collections.Counter(); lp = []
    for y in range(ya, yb+1):
        sl = A[y+64]
        for u in np.unique(sl):
            if nm(keys[u]) in ASH:
                zz, xx = np.nonzero(sl == u)
                for z_, x_ in zip(zz, xx):
                    x, z = int(x_)+ox, int(z_)+oz
                    inb = x1<=x<=x2 and z1<=z<=z2 and y1<=y<=y2
                    left[(nm(keys[u]), '상자안' if inb else '둘레')] += 1
                    if len(lp) < 400: lp.append([x,y,z,nm(keys[u]), inb, nm(at(A,x,y-1,z)), nm(at(A,x,y+1,z))])
    leftover.append(dict(기록=i, 이름=s['이름'], 남음={f'{a}/{b}':c for (a,b),c in left.items()}, 예=lp))
    # 바뀐 칸
    cells = {p:v for p,v in diff.items() if x1<=p[0]<=x2 and z1<=p[2]<=z2 and ya<=p[1]<=yb}
    mat = collections.Counter(nm(v[1]) for v in cells.values())
    grp = collections.defaultdict(collections.Counter)
    for p,(a,b) in cells.items(): grp[nm(a) if nm(a) in ASH else '기타:'+nm(a)][nm(b)] += 1
    # 3. 받침
    for (x,y,z),(a,b) in cells.items():
        if EMPTY(b): continue
        if EMPTY(at(A,x,y-1,z)):
            float_.append([x,y,z,s['이름'],nm(b),nm(at(A,x,y-1,z)), nm(at(B,x,y-1,z))])
            if all(EMPTY(at(A,x+dx,y+dy,z+dz)) for dx,dy,dz in ((1,0,0),(-1,0,0),(0,0,1),(0,0,-1),(0,1,0))):
                lone.append([x,y,z,s['이름'],nm(b)])
    # 4. 공기→블록 칸, 그 칸이 서 있을 자리(밑 단단, 위 비었음)인지
    for (x,y,z),(a,b) in cells.items():
        if G.passable(a) and not G.passable(b):
            ctx = dict(밑=nm(at(A,x,y-1,z)), 위=nm(at(A,x,y+1,z)), 위위=nm(at(A,x,y+2,z)))
            near = []
            for dx in range(-2,3):
                for dz in range(-2,3):
                    for dy in (-1,0,1):
                        q = at(A,x+dx,y+dy,z+dz)
                        if nm(q).endswith(('_door','ladder','_trapdoor','_stairs','glass_pane')) or nm(q)=='glass': near.append(nm(q))
            walk = (not G.passable(at(A,x,y-1,z))) and G.passable(at(B,x,y+1,z))
            inside = x1<=x<=x2 and z1<=z<=z2
            air2solid.append([x,y,z,s['이름'],nm(a),nm(b),ctx,'발밑단단+위빔' if walk else '', sorted(set(near))])
    # 문
    dn = 0
    for y in range(ya, yb+1):
        for z in range(z1, z2+1):
            for x in range(x1, x2+1):
                w = at(A,x,y,z)
                if not (nm(w).endswith('_door') and 'half=lower' in w): continue
                dn += 1
                f = dict(kv.split('=') for kv in w.split('[')[1][:-1].split(',')).get('facing','north')
                ddx, ddz = {'north':(0,-1),'south':(0,1),'east':(1,0),'west':(-1,0)}[f]
                res = []
                for V_ in (B, A):
                    sides = []
                    for sg in (1,-1):
                        px, pz = x+ddx*sg, z+ddz*sg
                        ok = G.passable(at(V_,px,y,pz)) and G.passable(at(V_,px,y+1,pz))
                        sides.append('좋음' if ok else '막힘:'+nm(at(V_,px,y,pz))+'/'+nm(at(V_,px,y+1,pz)))
                    res.append(sides)
                ch = any((x+ddx*sg, y+dy, z+ddz*sg) in diff for sg in (1,-1) for dy in (-1,0,1))
                if res[0] != res[1] or ch or any(t!='좋음' for t in res[1]):
                    doorrep.append([x,y,z,s['이름'],f,'전',res[0],'후',res[1],'옆칸바뀜' if ch else ''])
    # 7. 위에서 본 재료 지도 + 이웃 같은재료 비율
    same = tot = 0; exp_num = 0
    for g, cnt in grp.items():
        n_ = sum(cnt.values()); exp = sum((c/n_)**2 for c in cnt.values())
        ps = {p for p,(a,b) in cells.items() if (nm(a) if nm(a) in ASH else '기타:'+nm(a))==g}
        for (x,y,z) in ps:
            for dx,dy,dz in ((1,0,0),(0,1,0),(0,0,1)):
                q = (x+dx,y+dy,z+dz)
                if q in ps:
                    tot += 1; same += nm(cells[(x,y,z)][1]) == nm(cells[q][1]); exp_num += exp
    # 줄 쏠림: x줄·z줄마다(같은 묶음, 칸≥8) 한 재료 몫 최대 vs 기대
    worst = []
    for g, cnt in grp.items():
        n_ = sum(cnt.values())
        if n_ < 30: continue
        ps = [(p, nm(v[1])) for p,v in cells.items() if (nm(v[0]) if nm(v[0]) in ASH else '기타:'+nm(v[0]))==g]
        for axis, an in ((0,'x'),(2,'z'),(1,'y')):
            lines = collections.defaultdict(collections.Counter)
            for p,m in ps: lines[p[axis]][m] += 1
            for k_, c in lines.items():
                t_ = sum(c.values())
                if t_ < 10: continue
                m, v = c.most_common(1)[0]; pexp = cnt[m]/n_
                z_ = (v - t_*pexp)/math.sqrt(t_*pexp*(1-pexp)+1e-9)
                if z_ > 3: worst.append([g, an, k_, m, v, t_, round(pexp,2), round(z_,1)])
    per.append(dict(기록=i, 이름=s['이름'], 상자=[x1,y1,z1,x2,y2,z2], 바뀐칸=len(cells), 요약바꿈=s['바꿈'], 재료=dict(mat), 묶음별=dict((k,dict(v)) for k,v in grp.items()),
                    이웃같음=round(same/max(tot,1),3), 기대=round(exp_num/max(tot,1),3), 이웃쌍=tot, 줄쏠림=worst, 문수=dn))
    print(i, s['이름'], len(cells), s['바꿈'], dict(mat), '이웃', round(same/max(tot,1),3), round(exp_num/max(tot,1),3), '줄쏠림', len(worst), '남음', dict(left), flush=True)
    # 그림용 저장
    np.save(HERE/f'_top_{i}.npy', np.array([[x,y,z,NEW.index(nm(b)) if nm(b) in NEW else -1] for (x,y,z),(a,b) in cells.items()], dtype=np.int32))
R['2_남은가루자갈'] = leftover; R['3_뜬칸'] = float_; R['3_외톨이'] = lone; R['4_공기에서블록'] = air2solid; R['4_문'] = doorrep; R['7_건물별'] = per
# 6. 이름 확인(26.2 jar 블록상태 목록)
jar = zipfile.ZipFile(Path.home()/'AppData/Roaming/.minecraft/versions/26.2/26.2.jar')
bs = {Path(n).stem for n in jar.namelist() if n.startswith('assets/minecraft/blockstates/') and n.endswith('.json')}
afters = {nm(v[1]) for v in diff.values()}
names = {nm(k) for k in names_all} | afters
R['6_이름'] = dict(검사이름수=len(names), 없음=sorted(n for n in names if n not in bs and n not in ('air','cave_air','void_air')), 새재료=sorted(afters), 새재료없음=sorted(a for a in afters if a not in bs))
print('6', R['6_이름']['없음'], R['6_이름']['새재료'], R['6_이름']['새재료없음'])
print('3 밑빈', len(float_), float_[:10]); print('3 외톨이', lone)
print('4 공기→블록', len(air2solid)); print('4 문 보고', len(doorrep))
json.dump(R, open(HERE/'d2_결과.json','w',encoding='utf8'), ensure_ascii=False, indent=0, default=str)
