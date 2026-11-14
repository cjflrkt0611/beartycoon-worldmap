from revision import *
from fieldqa05 import grid
def build():
 y=mmap(WORK/'final_y.npy');t=mmap(WORK/'final_top.npy');basecams=js(WORK/'cameras.json')[:9]
 # Locate the actual overhead span in the original Poni geology.
 bb=[3800,4130,4360,4610];v=grid(OUT,bb,61,165);clay=np.array(['terracotta' in n for n in names])[v];air=v==0
 on=np.zeros(clay.shape,bool);on[8:]=clay[8:]&air[7:-1]&air[1:-7]
 lab,k=nd.label(on.any(0));idx=np.bincount(lab.ravel())[1:].argmax()+1;zs,xs=np.where(lab==idx);ii=np.argmin((zs-zs.mean())**2+(xs-xs.mean())**2);tz=int(zs[ii]+bb[1]);tx=int(xs[ii]+bb[0]);ty=int(np.where(on[:,zs[ii],xs[ii]])[0][0])+61
 def best(name,tx,tz,ty,r0,r1,above,prefer=None):
  candidates=[]
  for dx in range(-r1,r1+1,2):
   for dz in range(-r1,r1+1,2):
    dist=math.hypot(dx,dz)
    if not r0<=dist<=r1:continue
    x,z=tx+dx,tz+dz;n=names[t[z,x]]
    if n not in ('grass_block','sand','dirt_path','gravel','terracotta','brown_terracotta','light_gray_terracotta','stone','andesite','sandstone','polished_andesite','tuff_bricks','coarse_dirt','stone_bricks'):continue
    eye=float(y[z,x])+2.62
    line=np.linspace(.02,.98,55);xx=np.rint(x-dx*line).astype(int);zz=np.rint(z-dz*line).astype(int);ray=eye+(ty-eye)*line
    occ=np.maximum(0,y[zz,xx]+1-ray);score=occ.max()*4+occ.mean()*5+abs(eye-ty-above)*.6+abs(dist-(r1+r0)/2)*.05
    if prefer:score+=max(0,-(prefer[0]*dx+prefer[1]*dz)/dist)*9
    candidates.append((score,x,z,eye))
  _,x,z,eye=min(candidates);return [name,x,z,eye-1.62,math.degrees(math.atan2(tx-x,tz-z)),math.degrees(math.atan2(ty-eye,math.hypot(tx-x,tz-z)))]
 # For the arch, target the near lip rather than looking through terrain behind it.
 basecams[0]=best('포니 협곡',tx,tz,ty+1,22,56,-7)
 basecams[2]=best('엘프숲 분류',1390,3234,66.8,12,40,6,(-1,1))
 basecams[3]=best('아칼라 상단',3438,4996,81.4,10,30,3,(1,-1))
 basecams[6]=best('엘프숲 호반',1400,3215,67.7,13,40,4,(1,0))
 basecams.extend([best('아칼라 중단',3435,4929,73.2,10,30,3,(-1,-1)),best('아칼라 하단',3385,4884,66.3,10,28,3,(-1,-1))])
 save(WORK/'cameras.json',basecams);print(basecams[:4])
if __name__=='__main__':build()

