from lib import *
from scipy import ndimage as nd
cl = cells('엘프고리길'); nm = lambda s: s.split('[')[0].split(':')[-1]
print('전', collections.Counter(nm(c['전']) for c in cl).most_common()); print('후', collections.Counter(nm(c['후']) for c in cl).most_common())
j = json.load(open(JOBS['엘프고리길'], encoding='utf8')); print({k: (v if not isinstance(v, list) or len(v) < 5 else len(v)) for k, v in j.items() if k != '칸'}, cl[0])
xs = [c['x'] for c in cl]; zs = [c['z'] for c in cl]; ys = [c['y'] for c in cl]; print(min(xs), max(xs), min(zs), max(zs), min(ys), max(ys))
