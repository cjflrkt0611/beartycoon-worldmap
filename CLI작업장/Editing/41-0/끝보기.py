from 공 import *
V=np.load('_언덕상자.npy'); [io.REG.get(k.split('[')[0].split(':')[-1],**(dict(q.split('=') for q in k[:-1].split('[')[1].split(',')) if '[' in k else {})) for k in json.load(open('_언덕상자_이름.json'))]
O=(3040,40,3080); a=V[:,100:190,80:150]; topmap(V[:,95:175,90:170],(3130,40,3175),'서쪽끝.png',14,10); topmap(V[:,60:125,220:320],(3260,40,3140),'동쪽끝.png',12,10)
n=names(V)
# 분수 동쪽 가장자리 단면 z 3212..3226, y 86..92
for z in (3214,3219,3224): 
    print('z',z); [print(y,' '.join(q[:8].ljust(8) for q in n[y-40,z-3080,3136-3040:3152-3040])) for y in range(92,85,-1)]
print('호수 서쪽 z3171'); [print(y,' '.join(q[:8].ljust(8) for q in n[y-40,3171-3080,3304-3040:3322-3040])) for y in range(94,83,-1)]
