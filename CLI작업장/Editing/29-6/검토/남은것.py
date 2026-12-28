"""엔티티 묻힘, 데이터팩 좌표가 바뀐 칸에 걸리는지, 명령블록·문·상자 전후 수, 진입로 폭 다시"""
from 공검 import *; import re,struct
c,b,a,d=diffs(); S={(int(x),int(y),int(z)):i for i,(x,y,z) in enumerate(c)}; SV=AR.parents[3]; ER=AR.parent/'entities'
col=lambda n: n not in('air','cave_air','water','short_grass','tall_grass','fern','large_fern','leaf_litter','short_dry_grass','dead_bush','dandelion','allium','azure_bluet','cornflower','oxeye_daisy','ladder','wheat','carrots','potatoes','beetroots') and not n.endswith('_carpet')
bad=[];tot=0
for f in ER.glob('r.*.mca'):
    raw=f.read_bytes()
    if len(raw)<8192: continue
    for i in range(1024):
        p=io.payload(raw,i)
        if p is None: continue
        r=io.parse(p)[1]; L_=r.get('Entities'); 
        for e in (L_[1][1] if L_ else []):
            q=e.get('Pos'); 
            if not q: continue
            v=q[1][1]; v=[struct.unpack('>d',t)[0] if isinstance(t,(bytes,bytearray)) else float(t) for t in v]; tot+=1; k=tuple(int(np.floor(t)) for t in v)
            for dy in(0,1):
                j=S.get((k[0],k[1]+dy,k[2]))
                if j is not None and col(a[j]) and not col(b[j]): bad.append((str(e['id'][1]),k,str(a[j]))); break
print('엔티티',tot,'새 블록에 묻힘',len(bad),collections.Counter(q[0] for q in bad),bad[:12])
hit=collections.defaultdict(list); rx=re.compile(r'(?<![\d.~^-])(-?\d+(?:\.\d+)?) (-?\d+(?:\.\d+)?) (-?\d+(?:\.\d+)?)(?![\d.])')
for f in list(SV.glob('datapacks/**/*.mcfunction')):
    for ln in open(f,encoding='utf8',errors='ignore'):
        for m in rx.finditer(ln):
            k=tuple(int(np.floor(float(t))) for t in m.groups())
            for dy in(0,1):
                j=S.get((k[0],k[1]+dy,k[2]))
                if j is not None and col(a[j])!=col(b[j]): hit[f.relative_to(SV/'datapacks').as_posix()].append((k,str(b[j]),str(a[j]),ln.strip()[:90])); break
print('데이터팩 좌표가 바뀐 칸',{k:(len(v),v[:2]) for k,v in list(hit.items())[:20]},len(hit))
for n in('command_block','chain_command_block','repeating_command_block'): print(n,'바뀐 칸',int(((a==n)|(b==n)).sum()))
print('사람 손 블록이 없어진 칸(전 이름)',collections.Counter(x for x in b.tolist() if any(t in x for t in('planks','bricks','slab','stairs','door','glass','wool','concrete','carpet','quartz','copper','lantern','chest','barrel','smooth_','cut_','chiseled')))) 
