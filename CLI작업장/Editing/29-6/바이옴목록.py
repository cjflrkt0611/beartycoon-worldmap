import numpy as np,json
d=np.load('../29-2/바이옴_새.npz'); a,b,o=d['old'],d['new'],d['o']; bn=d['bn'].astype(str); m=np.argwhere(a!=b); L=[dict(x=int(j)*4+int(o[0]),z=int(i)*4+int(o[1]),전=bn[a[i,j]],후=bn[b[i,j]]) for i,j in m]; print('칸',len(L),'원점',o,{(q['전'],q['후']) for q in L if 'beartycoon' not in q['전']}); json.dump({'칸':L},open('바이옴목록.json','w',encoding='utf8'),ensure_ascii=False)
