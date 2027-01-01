"""꾸밈.json → 42-0/시험.py 가 읽는 목록 npz. python 시험목록.py <저장> [이름…]"""
import json,sys,numpy as np
F=sum([json.load(open(f'본/{n}.json',encoding='utf8')) for n in sys.argv[2:] or ['꾸밈']],[]); k=sorted({q['후'] for q in F}|{q['전'] for q in F}); i={a:b for b,a in enumerate(k)}; np.savez_compressed(sys.argv[1],c=np.array([[q['x'],q['y'],q['z']] for q in F]),b=np.array([i[q['전']] for q in F]),a=np.array([i[q['후']] for q in F]),keys=np.array(k)); print(len(F),len(k))
