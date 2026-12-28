"""위에서 본 지도(바이옴 잎·풀 색 반영) + 수치. 위지도.py <곳> x0 x1 z0 z1 배율 이름"""
import sys; sys.path.insert(0,'../26-0'); from 공통 import *; import json,glob
TINT={'minecraft:badlands':((144,129,77),(158,129,77)),'minecraft:wooded_badlands':((144,129,77),(158,129,77)),'minecraft:eroded_badlands':((144,129,77),(158,129,77)),'minecraft:desert':((191,183,85),(174,164,42)),'minecraft:savanna':((191,183,85),(174,164,42)),'minecraft:meadow':((131,187,109),(99,169,72)),'minecraft:plains':((145,189,89),(119,171,47)),'minecraft:forest':((121,192,90),(89,174,48)),'minecraft:snowy_plains':((128,180,151),(96,161,123))}
for f in glob.glob(str(Path(L.AW)/'datapacks/**/worldgen/biome/*.json'),recursive=True):
    j=json.load(open(f,encoding='utf8')); e=j.get('effects',{}); q=lambda v,d:(tuple(int(v[i:i+2],16) for i in(1,3,5)) if isinstance(v,str) else (v>>16&255,v>>8&255,v&255) if v is not None else d); TINT['beartycoon:'+Path(f).stem]=(q(e.get('grass_color'),(145,189,89)),q(e.get('foliage_color'),(119,171,47)))
_c=C.color_of
def cof(n):
    if n=='leaf_litter': return (150,108,62)
    if n.startswith('smooth_quartz'): return _c('quartz_block')
    if n.startswith('smooth_red_sandstone'): return _c('red_sandstone')
    if n.startswith('smooth_sandstone'): return _c('sandstone')
    c=tuple(int(v) for v in _c(n))
    if c==(170,80,170): return {'red_carpet':(160,40,35),'yellow_carpet':(240,190,50),'orange_carpet':(235,120,30),'potted_cactus':(70,120,40)}.get(n,(150,112,72))
    return c
def load(n): d=np.load(Path(__file__).resolve().parent/f'지도_{n}.npz'); return {k:d[k] for k in d.files}
def image(M,x0,x1,z0,z1,s=1):
    o=M['o']; w=np.s_[z0-o[1]:z1-o[1],x0-o[0]:x1-o[0]]; nm=M['names']; col=np.array([cof(n) for n in nm],np.float32); sf=M['sf'][w]; im=col[sf].copy(); b=M['bio'][w]; bn=M['bn']; gt=np.array([TINT.get(k,((145,189,89),(119,171,47)))[0] for k in bn],np.float32); ft=np.array([TINT.get(k,((145,189,89),(119,171,47)))[1] for k in bn],np.float32)
    isg=np.isin(nm,['grass_block','short_grass','tall_grass','fern','large_fern','bush']); isl=np.isin(nm,['oak_leaves','dark_oak_leaves','jungle_leaves','acacia_leaves','mangrove_leaves','vine']); g=isg[sf]; l=isl[sf]; im[g]=gt[b][g]*.86; im[l]=ft[b][l]*.72; wt=nm[sf]=='water'; im[wt]=(58,105,190)
    h=M['hs'][w].astype(float); gy,gx=np.gradient(h); sh=np.clip(.92-(gx+gy)*.055,.35,1.4); im=im*np.where(l,.75+.25*sh,sh)[...,None]; I=Image.fromarray(np.clip(im,0,255).astype(np.uint8)); return I.resize((int(I.width*s),int(I.height*s)),Image.LANCZOS)
if __name__=='__main__':
    n,x0,x1,z0,z1,s,nmf=sys.argv[1:]; x0,x1,z0,z1=map(int,(x0,x1,z0,z1)); s=float(s); M=load(n); I=image(M,x0,x1,z0,z1,s); D=ImageDraw.Draw(I)
    st=100 if (x1-x0)<900 else 200
    for x in range((x0//st+1)*st,x1,st): D.text(((x-x0)*s,2),str(x),font=F(13),fill='white',stroke_width=2,stroke_fill='black',anchor='ma')
    for z in range((z0//st+1)*st,z1,st): D.text((2,(z-z0)*s),str(z),font=F(13),fill='white',stroke_width=2,stroke_fill='black',anchor='lm')
    I.save(WS/f'Preview/30-0/{nmf}.png'); print(I.size)
