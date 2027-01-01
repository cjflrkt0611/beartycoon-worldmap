"""쓴 뒤 정본 상자를 새로 읽어 설계(_N)와 글자로 견줌"""
from 공 import *
B=(3040,3420,3080,3340,40,175); M=rdw(*B); a=names(M); k=np.array(json.load(open('_N_이름.json',encoding='utf8')),dtype=object); N=np.load('_N.npy')
full=np.array(list(io.REG.keys)+['?'],dtype=object)[M]; w=np.array([x for x in k]+['?'],dtype=object)[N]
d=full!=w; print('정본≠설계',int(d.sum()),[(x+3040,y+40,z+3080,full[y,z,x],w[y,z,x]) for y,z,x in np.argwhere(d)][:5])
print(collections.Counter((str(p).split('[')[0],str(q).split('[')[0]) for p,q in zip(w[d],full[d])).most_common(20))
V=np.load('_V.npy'); print('설계가 바꾼 칸 가운데 다름',int((d&(V!=N)).sum()))
