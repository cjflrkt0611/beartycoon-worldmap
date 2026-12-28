"""32-0 고대 기계 9곳 철거: 설치 직전 백업(80칸 위)에서 그 자리 열만 되살림"""
from 도구 import *; from 기계목록 import M
BK=Path('../../백업/15-0/가운데들_전/region'); RR=[34,42,42,42,46,42,40,42,42]; C_=[];B_=[];A_=[]; I=[]
for k,(x,z) in enumerate(M):
    x0,z0=x-60,z-60; V=rdw(x0,x0+120,z0,z0+120,-50,190); A=CC.C.load_box(BK,x0,x0+120,z0,z0+120,30,270)[:240,:120,:120]; O=(x0,-50,z0); h=hmap(V,O); a=hmap(A,O); lo=np.minimum(h,a); AA=A; Y=np.arange(240)[:,None,None]-50; zz,xx=np.mgrid[z0:z0+120,x0:x0+120]; r=np.hypot(xx-x,zz-z)
    nm=names(V); na=names(A); d=(V!=A)&(Y>=lo-24)&~((nm=='cave_air')&(na=='air')); cop=(np.char.find(nm,'copper')>=0)&(np.char.find(nm,'_ore')<0)&(r<40); ca=(np.char.find(na,'copper')>=0)&(np.char.find(na,'_ore')<0)&(r<40); A=A.copy()
    for y,j,i in np.argwhere(ca): A[y,j,i]=A[y-1,j,i] if y else A[y,j,i]
    d=(V!=A)&(Y>=lo-24)&~((nm=='cave_air')&(na=='air')); d|=cop&(V!=A); sh=np.abs(Y-h)<=(3 if k==1 else 99); col=(d&(sh|cop)).any(0)&(r<=RR[k]); l,n=ND.label(ND.binary_dilation(col,iterations=2)); ker=np.unique(l[(r<14)&col]); m=np.isin(l,ker[ker>0])&col
    out=d.any(0)&~m&(r<=RR[k]); N=V.copy(); q=d&m[None]; N[q]=A[q]; h2=hmap(N,O)
    # 테두리 턱
    st=0
    for ax in(0,1):
        e=np.abs(np.diff(h2,axis=ax)); e0=np.abs(np.diff(a,axis=ax)); w=np.diff(m.astype(int),axis=ax)!=0; st+=int(((e>=3)&w&(e0<3)).sum())
    nn=names(N); left=int((np.char.find(nn,'copper')>=0).sum()); art=np.array([bool(CC.C.ART(q_)) for q_ in io.REG.names]+[False]); 
    y,j,i=np.nonzero(N!=V); print(k+1,'열',int(m.sum()),'칸',len(y),'남은 구리',left,'테두리 새 턱',st,'둘레 딴 곳',int(out.sum()),'되살아난 나무',int((TT['tree'][N]&~TT['tree'][V]).sum()),'인공 남음',collections.Counter(nn[art[N]&(r<32)[None]].tolist()).most_common(4),'되살린 인공',collections.Counter(nn[(N!=V)&art[N]].tolist()).most_common(4))
    C_.append(np.c_[i+x0,y-50,j+z0]); B_.append(V[y,j,i]); A_.append(N[y,j,i]); topmap(N,O,f'_철{k+1}.png',3); I.append(Image.open(PV/f'_철{k+1}.png')); np.savez_compressed(f'_기계판{k+1}.npz',m=m)
c=np.concatenate(C_).astype(np.int32); b=np.concatenate(B_); a=np.concatenate(A_); u,i=np.unique(np.r_[b,a],return_inverse=True); np.savez_compressed('합_기계철거.npz',c=c,b=i[:len(b)].astype(np.int32),a=i[len(b):].astype(np.int32),keys=np.array([io.REG.keys[j] for j in u])); print('모두',len(c))
W=Image.new('RGB',(1096,1096)); [W.paste(im,((q%3)*368,(q//3)*368)) for q,im in enumerate(I)]; W.save(PV/'_철거후.png')
