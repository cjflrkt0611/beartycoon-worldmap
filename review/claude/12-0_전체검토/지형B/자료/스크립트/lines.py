import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from scipy import ndimage as nd
g=load('ground',False).astype(np.int32); cls=load('cls',False); f=load('fluid',False); b4=load('biome4',False); gn=load('gname',False)
B=json.load(open(r'C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장\QA\09-2\건물상자.json',encoding='utf8'))
excl=np.zeros(g.shape,bool)
for b in B:
    x0,y0,z0,x1,y1,z1=b['boxm']; excl[max(z0-16,0):z1+17,max(x0-16,0):x1+17]=True
art=(cls==8)
path=np.isin(gn,[i for i,n in enumerate(BL) if n in ('dirt_path',) or 'planks' in n or 'slab' in n or 'stairs' in n or 'brick' in n])
excl|=nd.binary_dilation(art|path,iterations=3)
wet=f>g
bio=np.repeat(np.repeat(b4,4,0),4,1)
def edges(kind):
    # 반환 Eh[z,x]: (z,x)-(z+1,x) 경계 / Ev[z,x]: (z,x)-(z,x+1) 경계
    if kind=='단2+':
        Eh=np.abs(g[1:]-g[:-1])>=2; Ev=np.abs(g[:,1:]-g[:,:-1])>=2
        Eh&=~wet[1:]&~wet[:-1]; Ev&=~wet[:,1:]&~wet[:,:-1]
    elif kind=='재질':
        c=cls.astype(np.int16); c[wet]=99
        Eh=(c[1:]!=c[:-1])&(c[1:]!=99)&(c[:-1]!=99); Ev=(c[:,1:]!=c[:,:-1])&(c[:,1:]!=99)&(c[:,:-1]!=99)
    elif kind=='물가':
        Eh=wet[1:]!=wet[:-1]; Ev=wet[:,1:]!=wet[:,:-1]
    elif kind=='바이옴':
        Eh=bio[1:]!=bio[:-1]; Ev=bio[:,1:]!=bio[:,:-1]
    Eh=Eh&~excl[1:]&~excl[:-1]; Ev=Ev&~excl[:,1:]&~excl[:,:-1]
    return Eh, Ev
def runs(E, minlen, tol, iso=True):
    """E[r,c] 줄(r)마다 c 방향 연속. tol=1이면 r-1..r+1 묶음. 반환 (r, c0, c1)"""
    if tol:
        Ed=E.copy(); Ed[1:]|=E[:-1]; Ed[:-1]|=E[1:]
    else: Ed=E
    out=[]
    # 주변(±2..3줄) 경계 밀도
    if iso:
        side=np.zeros_like(E,dtype=np.uint8)
        for d in (2,3):
            side[d:]+=E[:-d]; side[:-d]+=E[d:]
    for r in range(E.shape[0]):
        row=Ed[r]
        if row.sum()<minlen: continue
        d=np.diff(np.r_[0,row.astype(np.int8),0]); st=np.nonzero(d==1)[0]; en=np.nonzero(d==-1)[0]
        for a,b in zip(st,en):
            if b-a<minlen: continue
            if iso and (side[r,a:b]>0).mean()>0.35: continue
            if tol and E[r,a:b].sum()<0.6*(b-a): continue   # 가운데 줄이 주로
            out.append((r,int(a),int(b)))
    return out
res={}
for kind in ('단2+','재질','물가','바이옴'):
    Eh,Ev=edges(kind)
    L=[]
    for tol,mn in ((0,16),(1,32)) if kind!='바이옴' else ((0,32),):
        for (r,a,b) in runs(Eh,mn,tol): L.append(dict(축='가로(z일정)',z=r+1,x=[a,b],길이=b-a,허용=tol))
        for (r,a,b) in runs(Ev.T,mn,tol): L.append(dict(축='세로(x일정)',x=r+1,z=[a,b],길이=b-a,허용=tol))
    # 같은 자리 중복 줄이기
    seen=set(); U=[]
    for l in sorted(L,key=lambda l:-l['길이']):
        if l['축'].startswith('가로'): key=('h',l['z']//4,l['x'][0]//32)
        else: key=('v',l['x']//4,l['z'][0]//32)
        if key in seen: continue
        seen.add(key); U.append(l)
    for l in U:
        k=l['z'] if l['축'].startswith('가로') else l['x']
        l['청크경계']=(k%16==0); l['리전경계']=(k%512==0)
        cx=(l['x'][0]+l['x'][1])//2 if isinstance(l['x'],list) else l['x']; cz=(l['z'][0]+l['z'][1])//2 if isinstance(l['z'],list) else l['z']
        l['중심']=[int(cx),int(cz)]
        r='기타'
        for kk,(x0,z0,x1,z1) in REG.items():
            if x0<=cx<x1 and z0<=cz<z1: r=kk;break
        l['지역']=r
    res[kind]=U
    import collections
    print(kind,'후보',len(U),'청크경계',sum(l['청크경계'] for l in U),'리전경계',sum(l['리전경계'] for l in U), collections.Counter(l['지역'] for l in U).most_common(8))
    for l in U[:12]: print('  ',l['축'],l['중심'],l['길이'],'허용',l['허용'],'청크' if l['청크경계'] else '', l['지역'])
json.dump(res,open(A/'lines.json','w',encoding='utf8'),ensure_ascii=False,indent=0)
