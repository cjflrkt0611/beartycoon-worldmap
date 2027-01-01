"""곳마다 위에서 본 좌표 지도(정본 읽기만) + 눈에 띄는 블록. python 위지도.py <저장> 번호…"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../40-1',H+'/../37-1']; out=os.path.abspath(sys.argv[1]); os.chdir(H+'/../37-1')
from 읽기 import *; from 곳 import 곳,비움; import 그림도구 as GD; from multiprocessing import Pool; from PIL import Image,ImageDraw,ImageFont
흔=('stone','dirt','grass_block','coarse_dirt','podzol','sand','gravel','rooted_dirt','andesite','snow_block','mud','basalt','blackstone','tuff','deepslate','sandstone','terracotta')
def one(n):
    nm_,cx,cz=곳[n][:3]; R=48; V=rdw(cx-R,cx+R,cz-R,cz+R,-64,200); nm=np.append(np.array(io.REG.names).astype(str),'?'); air=np.isin(nm,('air','cave_air','light'))[V]; pl=TT['plant'][np.minimum(V,len(TT['plant'])-1)]; lf=np.array([k.endswith(('_leaves','vine')) for k in nm])[V]
    so=~air&~pl&~lf; t=so.shape[0]-1-np.argmax(so[::-1],0); I=np.indices(t.shape); top=V[t,I[0],I[1]]; C=np.zeros((*t.shape,3)); 
    for b in np.unique(top):
        try: c=np.asarray(GD.alb(nm[b],True),float).reshape(-1,np.asarray(GD.alb(nm[b],True)).shape[-1])[:,:3].mean(0)
        except Exception: c=(200,0,200)
        C[top==b]=(70,110,220) if nm[b]=='water' else (255,110,20) if nm[b]=='lava' else (105,150,70) if nm[b]=='grass_block' else c
    s=np.clip(1+(t-np.roll(t,1,0))*.16,.45,1.5); C=C*s[...,None]; 나=lf.any(0); C[나]=C[나]*.62+np.array((30,80,30))*.3
    im=Image.fromarray(C.clip(0,255).astype(np.uint8)).resize((640,640),0); d=ImageDraw.Draw(im); F=ImageFont.truetype('malgunbd.ttf',13); k=640/97
    for v in range(cx-R,cx+R+1):
        if v%10==0: x=(v-cx+R)*k; d.line((x,0,x,640),fill=(255,255,255) if v%20==0 else (190,190,190)); v%20==0 and d.text((x+2,18),str(v),font=F,fill=(255,255,0),stroke_width=2,stroke_fill=(0,0,0))
    for v in range(cz-R,cz+R+1):
        if v%10==0: y=(v-cz+R)*k; d.line((0,y,640,y),fill=(255,255,255) if v%20==0 else (190,190,190)); v%20==0 and d.text((2,y+1),str(v),font=F,fill=(255,255,0),stroke_width=2,stroke_fill=(0,0,0))
    d.text((4,1),f'{n}. {nm_}',font=ImageFont.truetype('malgunbd.ttf',16),fill=(255,255,255),stroke_width=3,stroke_fill=(0,0,0)); L=[]
    hi=np.indices(V.shape)[0]>=(t.min()-3)
    for b in np.unique(V[hi]):
        q=nm[b]
        if q in 흔 or air.flat[0]&0 or q in('air','cave_air','light') or (b<len(TT['plant']) and TT['plant'][b]) or q.endswith(('_leaves',)) : continue
        P=np.argwhere((V==b)&hi)
        if len(P)>900: continue
        L.append((q,len(P),[int(v) for v in P.min(0)[[2,0,1]]+(cx-R,-64,cz-R)],[int(v) for v in P.max(0)[[2,0,1]]+(cx-R,-64,cz-R)]))
    A={}
    for q,c,a,b in L: o=A.get(q); A[q]=(c,a,b) if not o else (o[0]+c,[min(u,v) for u,v in zip(o[1],a)],[max(u,v) for u,v in zip(o[2],b)])
    return n,im,A
if __name__=='__main__':
    ks=[int(a) for a in sys.argv[2:]] or list(곳)
    with Pool(6) as p: R=p.map(one,ks,chunksize=1)
    for j in range(0,len(R),6):
        I=Image.new('RGB',(1930,1290))
        for i,(n,im,_) in enumerate(R[j:j+6]): I.paste(im,(i%3*645,i//3*645))
        I.save(out.replace('.jpg',f'_{j//6}.jpg'),quality=86)
    for n,_,A in R: print(n,곳[n][0],'|',' '.join(f"{q}:{c}@{a[0]},{a[1]},{a[2]}~{b[0]},{b[1]},{b[2]}" for q,(c,a,b) in sorted(A.items(),key=lambda t:t[1][0])[:16]))
