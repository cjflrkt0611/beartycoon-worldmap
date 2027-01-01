"""독립 검토에서 나온 고침(본/고침_*.json: {이름:[[x,y,z,상태],…]})을 얹음. 이름 → 함수(본)"""
import glob,json,collections
_=collections.defaultdict(list)
for f in sorted(glob.glob('본/고침_*.json')):
    for k,v in json.load(open(f,encoding='utf8')).items(): _[k]+=v
def _얹(L): return lambda b:[b.p(int(x),int(y),int(z),t.replace('minecraft:','')) for x,y,z,t in L]
고침={k:_얹(v) for k,v in _.items()}
