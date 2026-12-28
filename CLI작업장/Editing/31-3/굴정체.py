"""찾은 빈 곳마다 둘레 블록·안의 물건·우물 동굴과 이어짐·건물 상자 안인지"""
import sys,json,time; sys.path[:0]=['../28-0','../26-0']; from 짓기 import *; import collections; t=time.time(); V=np.load('_언덕.npy',mmap_mode='r'); K=json.load(open('_언덕_이름.json')); T_=ids(K); nm=NM[T_]; X0,Z0,Y0=2560,2540,-64
TT=C.tables(); op=(TT['air'][T_]|TT['plant'][T_]|TT['fluid'][T_]|TT['tree'][T_]); HS=[]
for e in json.load(open('../../QA/22-8/건물재기.json',encoding='utf8')):
    x,y,z=e['자리']; w,h,l=e['크기']; HS.append((x-w//2-1,x+w//2+1,z-l//2-1,z+l//2+1,y-2,y+h,e.get('이름') or e.get('id') or str(e)[:40]))
R=json.load(open('_언덕_굴.json')); y0,y1=60,130; sub=np.array(V[y0-Y0:y1-Y0]); pas=op[sub]; roof=np.unpackbits(np.load('_언덕_지붕.npy'))[:V.size].reshape(V.shape)[y0-Y0:y1-Y0].astype(bool)
und=pas&roof; lab,n=ND.label(ND.binary_dilation(und,iterations=3)&pas); w=lab[83-y0,3170-Z0,3375-X0]; print('우물 동굴 덩이',w,round(time.time()-t,1))
for r in R[:120]:
    (a,b),(c,d),(e,f)=r['x'],r['y'],r['z']
    if c<y0 or d>=y1: s=None
    s=V[max(c-Y0-1,0):d-Y0+2,e-Z0-1:f-Z0+2,a-X0-1:b-X0+2]; cn=collections.Counter(nm[s[~op[s]]].tolist()).most_common(5); ins=[q[6] for q in HS if a>=q[0]-2 and b<=q[1]+2 and e>=q[2]-2 and f<=q[3]+2]; q=r['속']; jo=y0<=q[1]<y1 and lab[q[1]-y0,q[2]-Z0,q[0]-X0]==w
    if ins and r['n']<700: continue
    print(r['n'],r['x'],r['y'],r['z'],'속',q,'우물굴과 3칸 안 이어짐' if jo else '','건물' if ins else '',ins[:2],[(k,v) for k,v in cn])
print(round(time.time()-t,1))
