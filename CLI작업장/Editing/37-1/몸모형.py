"""Body(몸.py) → 게임 모형(item_model 한 개) + 그림 한 장. python 몸모형.py <새 폴더>  → 견본 전부와 대조용 모서리 좌표"""
import json,sys,pathlib,numpy as np; from PIL import Image
FC=dict(front='south',back='north',right='west',left='east',top='up',bot='down')
def euler(R):   # R = Rz·Ry·Rx (게임의 rotationZYX)
    y=np.arcsin(np.clip(-R[2,0],-1,1))
    if abs(R[2,0])<.99999: x,z=np.arctan2(R[2,1],R[2,2]),np.arctan2(R[1,0],R[0,0])
    else: x,z=np.arctan2(-R[1,2],R[1,1]),0.
    return np.degrees([x,y,z])
def pack(F):   # 키 순서로 줄 채우기, 1칸 여백으로 번짐 막기
    L=sorted(F,key=lambda k:(-F[k].shape[0],-F[k].shape[1])); area=sum((F[k].shape[0]+2)*(F[k].shape[1]+2) for k in L); S=32
    while 1:
        x=y=h=0; P={}
        if S*S>=area:
            for k in L:
                a,b=F[k].shape[0]+2,F[k].shape[1]+2
                if x+b>S: x,y,h=0,y+h,0
                if y+a>S or b>S: P=None; break
                P[k]=(x+1,y+1); x+=b; h=max(h,a)
            if P: return S,P
        S*=2
def convert(b,name):
    D=np.diag([-1.,1,-1]); B=[(D@q['R'],D@q['t'],q['h'],q['F']) for q in b.L]; lo=min((t-h).min() if 0 else (t[1]-h[1]) for _,t,h,_ in B); r=max(max(abs(t[0])+h[0],abs(t[2])+h[2]) for _,t,h,_ in B); hi=max(t[1]+h[1] for _,t,h,_ in B)
    k=min(1.,23.9/r,47.8/(hi-lo)); y0=lo; F={(i,f):q[3][f] for i,q in enumerate(B) for f in q[3]}; S,P=pack(F); A=np.zeros((S,S,4),np.uint8); E=[]
    for (i,f),(x,y) in P.items():
        T=F[i,f][::-1] if f=='bot' else F[i,f]; a,c=T.shape[:2]; A[y-1:y+a+1,x-1:x+c+1]=np.pad(T,((1,1),(1,1),(0,0)),'edge')
    for i,(R,t,h,_) in enumerate(B):
        c=np.array([8+k*t[0],-15.9+k*(t[1]-y0),8+k*t[2]]); hh=k*h; a=euler(R); e=dict(**{'from':[round(float(v),4) for v in c-hh],'to':[round(float(v),4) for v in c+hh]})
        if abs(a).max()>.01: e['rotation']=dict(origin=[round(float(v),4) for v in c],x=round(float(a[0]),4),y=round(float(a[1]),4),z=round(float(a[2]),4))
        e['faces']={FC[f]:dict(uv=[round(v*16/S,5) for v in (P[i,f][0],P[i,f][1],P[i,f][0]+F[i,f].shape[1],P[i,f][1]+F[i,f].shape[0])],texture='#0') for f in FC}; E.append(e)
    M=dict(textures={'0':f'bt_npc:item/{name}','particle':f'bt_npc:item/{name}'},elements=E); return M,A,dict(k=k,배율=.9375/k,올림=(23.9/16)*.9375/k+y0*.9375/16)   # 놓을 때: scale=배율*키, translation y=올림*키
if __name__=='__main__':
    from 새종족그림 import R
    if '사람' in sys.argv:
        from 새인물 import C,human; R={u:(0,[(v[1],lambda s,a:human(s,**a),dict(s=v[2][0],a=v[2][1]),v[3]) for v in C.values() if v[0]==u]) for u in dict.fromkeys(v[0] for v in C.values())}
    O=pathlib.Path(sys.argv[1]); O.mkdir(parents=True,exist_ok=True); X={}; n=0; big=0
    for g,(sp,(_,L)) in enumerate(R.items()):
        for i,(nm,f,kw,s) in enumerate(L):
            b=f(**kw); M,A,q=convert(b,f'm{g}_{i}'); (O/f'm{g}_{i}.json').write_text(json.dumps(M)); Image.fromarray(A,'RGBA').save(O/f'm{g}_{i}.png'); big=max(big,A.shape[0]); n+=1
            C=[(q['올림']*s*np.array([0,1,0]) if 0 else 0)+ (z['R']@(np.array([[a,c,d] for a in(-1,1) for c in(-1,1) for d in(-1,1)])*z['h']).T).T+z['t'] for z in b.L]; X[f'm{g}_{i}']=dict(이름=f'{sp} {nm}',상자=len(b.L),그림=A.shape[0],키=s,**q); np.savetxt(O/f'm{g}_{i}.txt',np.concatenate(C)*.9375/16*s,'%.5f')
            (O/f'm{g}_{i}.cfg').write_text(f"{q['배율']*s} {q['올림']*s}")
    (O/'목록.json').write_text(json.dumps(X,ensure_ascii=False,indent=1),encoding='utf8'); print(n,'개, 가장 큰 그림',big,'상자',sorted(v['상자'] for v in X.values()))
