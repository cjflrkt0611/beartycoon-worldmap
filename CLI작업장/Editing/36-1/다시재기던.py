"""정본에 쓴 뒤: python 다시재기던.py 던N — 정본을 다시 읽어 걸음·뜬 것·물·사라진 블록 엔티티를 재고 정본 그림 한 장(_정_던N.jpg)"""
import sys,ast; _n=sys.argv[1]; _s=open(_n+'.py',encoding='utf8').read(); _h=_s.split("if __name__=='__main__'")[0]; _src=_s; exec(_h); _s=_src
POTS={'던1':(3411,75,3146)}; pot=POTS.get(_n) or POT; N0=A; V=A.copy(); l.V=V                         # A = 지금 정본
bk=Path(f'../../백업/15-1/36-1_{_n}_전/region'); b=(O[0],O[0]+A.shape[2],O[2],O[2]+A.shape[1],O[1],O[1]+A.shape[0]); B=CC.C.load_box(bk,*b)[:A.shape[0],:A.shape[1],:A.shape[2]] if _n!='던2' else None
if B is None:
    import tempfile,shutil,os; t=Path(tempfile.mkdtemp(dir='.')); [shutil.copy2(f,t) for f in (Path(CC.C.AR) if hasattr(CC.C,'AR') else bk).glob('r.1.5.mca')] ; [shutil.copy2(f,t) for f in bk.glob('*.mca')]; B=CC.C.load_box(t,*b)[:A.shape[0],:A.shape[1],:A.shape[2]]; shutil.rmtree(t)
z=np.load(f'합_{_n}.npz'); d=A!=B; print('==',_n,'정본과 백업이 다른 칸',int(d.sum()),'목록',len(z['c']),'뜬 것',len(뜬것(A,B,O)))
_,D=걷기(A,O,pot,{}); _,D0=걷기(B,O,max(D,key=D.get) and (lambda k:(k[2]+O[0],k[0]+O[1],k[1]+O[2]))(max(D,key=D.get)),{}); E=lambda D:sum(k[1]<=1 or k[2]<=1 or k[1]>=A.shape[1]-2 or k[2]>=A.shape[2]-2 for k in D); print('문 자리',pot,'에서 이어지는 칸',len(D),'상자 끝 칸',E(D),'| 짓기 전 같은 바깥에서 이어지던 칸',len(D0),'못 가게 된 칸(새 블록 자리 빼고)',sum(1 for k in D0 if k not in D and not d[max(0,k[0]-3):k[0]+3,max(0,k[1]-1):k[1]+2,max(0,k[2]-1):k[2]+2].any()))
G_=__import__('ast'); C_=[c for c in ast.walk(ast.parse(_s)) if isinstance(c,ast.Call) and getattr(c.func,'id','')=='던마무리']
if _n=='던1': VW=[('홀 가운데에서',눈(l,3,1.7,-19),눈(l,0,6,0),74),('정면',눈(l,0,1.7,-13),눈(l,0,6,0),84)]; cv=True
elif _n=='던7': VW=[('다리에서 본 조개 문',(2894,-5.6,4566.5),(2908,-.5,4568),84),('바닷가 조개 문',(2915.,1.,4566.),(2908.,-.5,4568.),84)]; cv=False
else: VW=[q for c in C_ for q in eval(compile(ast.Expression(c.args[6]),'v','eval'))]; cv=eval(compile(ast.Expression(C_[0].args[7]),'v','eval')); VW=VW[:2]
찍기(A,O,[(_n+' '+q[0].replace('시안 · ','정본 · '),)+tuple(q[1:]) for q in VW],f'_정_{_n}.jpg',None,2,(720,450),cv,1)
