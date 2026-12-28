"""32-0 공용: 정본 상자 읽기(읽기만), 눈높이 그림, 목록 저장"""
import sys; sys.path[:0]=['../28-0','../26-0','../../Source']
from 짓기 import *; from 마무리도구 import *; from pathlib import Path; import 공통 as CC, json, collections, time
AR=Path(CC.L.AR); PV=Path('../../Preview/32-0'); nx=lambda i:io.REG.names[int(i)]; 
class _T:
    n=0
    def __getitem__(s,k):
        if s.n!=len(io.REG.names): s.t=CC.C.tables(); s.n=len(io.REG.names)
        return s.t[k]
TT=_T()
def names(V): return np.array(io.REG.names+['?']).astype(str)[V]
def rdw(x0,x1,z0,z1,y0,y1): return CC.C.load_box(AR,x0,x1,z0,z1,y0,y1)[:y1-y0,:z1-z0,:x1-x0]
def eyes(V,O,L,f,cols=2,size=(720,450),**k):
    """L: [(이름,눈,볼곳,화각)]"""
    s=Sc(V,O); I=[pic(s,e,l,fv,size=size,ss=1,title=t,**k) for t,e,l,fv in L]; w,h=size; W_=Image.new('RGB',(w*cols,h*((len(I)+cols-1)//cols))); [W_.paste(i,((q%cols)*w,(q//cols)*h)) for q,i in enumerate(I)]; W_.save(PV/f); return W_
def lst(tag,A,V,O):
    y,z,x=np.nonzero(V!=A); u,i=np.unique(np.r_[A[y,z,x],V[y,z,x]],return_inverse=True); k=len(y); np.savez_compressed(f'{tag}.npz',c=np.c_[x+O[0],y+O[1],z+O[2]].astype(np.int32),b=i[:k].astype(np.int32),a=i[k:].astype(np.int32),keys=np.array([io.REG.keys[j] for j in u])); print(tag,'칸',k)
def hmap(V,O,tree=True):
    N=(TT['air']|TT['plant']|TT['fluid']|(TT['tree'] if tree else False))[V]; s=~N; return np.where(s.any(0),V.shape[0]-1-np.argmax(s[::-1],0),0)+O[1]
def topmap(V,O,f,scale=2,grid=0,y1=None):
    """위에서 본 색 지도"""
    W_=V if y1 is None else V[:y1-O[1]]; s=~(TT['air'])[W_]; g=np.where(s.any(0),W_.shape[0]-1-np.argmax(s[::-1],0),0); t=np.take_along_axis(W_,g[None],0)[0]; c=np.array([CC.C.color_of(n) for n in io.REG.names]+[(0,0,0)],np.float32)[t]; h=g.astype(float); gy,gx=np.gradient(h); c=c*np.clip(1-.08*(gx+gy),.45,1.4)[...,None]
    I=Image.fromarray(np.clip(c,0,255).astype(np.uint8)).resize((W_.shape[2]*scale,W_.shape[1]*scale),0); d=ImageDraw.Draw(I)
    if grid:
        for x in range((O[0]//grid+1)*grid,O[0]+W_.shape[2],grid): d.line([((x-O[0])*scale,0),((x-O[0])*scale,I.height)],fill=(255,255,255),width=1); d.text(((x-O[0])*scale+2,2),str(x),fill=(255,255,0))
        for z in range((O[2]//grid+1)*grid,O[2]+W_.shape[1],grid): d.line([(0,(z-O[2])*scale),(I.width,(z-O[2])*scale)],fill=(255,255,255),width=1); d.text((2,(z-O[2])*scale+2),str(z),fill=(255,255,0))
    I.save(PV/f); return I
def treefix(N,V,ch,O,y0=None):
    """바뀐 자리 둘레 나무: 잘린 잎은 되살리고, 땅에서 끊긴 줄기 덩이와 줄기에서 먼 잎은 걷음. ch=바뀐 열"""
    near=ND.binary_dilation(ch,iterations=10); w=np.argwhere(near); a,b=w.min(0),w.max(0)+1; bx=np.s_[:,a[0]:b[0],a[1]:b[1]]; n=N[bx].copy(); v=V[bx]; nr=near[a[0]:b[0],a[1]:b[1]][None]
    tv=TT['tree'][v]; q=tv&TT['air'][n]; n[q]=v[q]; nm=np.array(io.REG.names+['?']).astype(str); lg=np.array([k.endswith(('_log','_wood','_stem','_roots')) for k in nm]); L=lg[n]; t=TT['tree'][n]
    so=~TT['air'][n]&~TT['plant'][n]&~TT['fluid'][n]&~t; l,k=ND.label(L,np.ones((3,3,3))); on=np.zeros_like(L); on[1:]=L[1:]&so[:-1]; ok=np.zeros(k+1,bool); ok[np.unique(l[on])]=1; ok[0]=1; edge=np.zeros_like(L); edge[:,[0,-1]]=1; edge[:,:,[0,-1]]=1; ok[np.unique(l[edge&L])]=1; bad=~ok[l]&nr; n[bad]=AIR
    l0,k0=ND.label(lg[v]); L=lg[n]; t=TT['tree'][n]&~L; d=ND.distance_transform_cdt(~L,'taxicab'); d0=ND.distance_transform_cdt(~lg[v],'taxicab'); far=t&(d>7)&(d>d0)&nr; n[far]=AIR; N=N.copy(); N[bx]=n; print('나무 손질: 끊긴 줄기',int(bad.sum()),'먼 잎',int(far.sum())); return N
def orphan(N,V):
    """밑 빈 풀·반쪽 두 칸 풀을 걷음(바뀐 칸 둘레만)"""
    ch=ND.binary_dilation(N!=V,iterations=1); N=N.copy()
    for _ in range(3):
        p=TT['plant'][N]; b=p.copy(); b[1:]&=TT['air'][N[:-1]]; b[0]=0; k=np.array(io.REG.keys); lo=np.array(['half=lower' in q for q in k]+[False])[N]&p; up=np.array(['half=upper' in q for q in k]+[False])[N]&p; h1=lo.copy(); h1[:-1]&=~up[1:]; h2=up.copy(); h2[1:]&=~lo[:-1]; q=(b|h1|h2)&ch; q&=~np.char.endswith(names(N),'vine') if q.any() else q
        if not q.any(): break
        N[q]=AIR
    return N
