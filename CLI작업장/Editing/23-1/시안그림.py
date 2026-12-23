"""지금 | 가 | 나 비교. 시안그림.py 번호 지붕 덧창 → Preview/23-1/시안_번호.png"""
import sys,re; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parent)); import 단장 as T, lib, inspect; from lib import *; from PIL import Image,ImageDraw,ImageFont
s=inspect.getsource(lib.render).replace('(1.0,.62,.8)','(1.12,.78,.95)').replace('max(.55,1-s/60)','1.0'); ns=dict(vars(lib)); _t=lib.tex
G=np.array([120,190,80],np.float32)/255
def tex(n,top):
    a=_t(n,top)
    if n=='grass_block' and top or 'leaves' in n and 'azalea' not in n or n in('short_grass','tall_grass','vine','fern','large_fern','bush'): return a*G*1.25
    if n=='grass_block': return np.array(a)*.0+np.array([125,95,65],np.float32)
    if n in('campfire',): return a*0+np.array([110,85,60],np.float32)
    return a
ns['tex']=tex; exec(s,ns); render=ns['render']; F=ImageFont.truetype('malgun.ttf',20)
def main(no,roof,shut,ang=(-1,1)):
    w=World(no,'후',m=5); b=E[no]['box']; I=[]; cx,cz=(b['x1']+b['x2'])/2,(b['z1']+b['z2'])/2; Wd=max(b['x2']-b['x1'],b['z2']-b['z1']); H=b['y2']-b['y1']; r=max(Wd*1.05,H*.95)+6
    for t,V in(('지금',w.V),('가: 밝은 회벽 + '+roof+' 지붕',T.dress(w,b,'가',roof,shut)),('나: 짙은 나무 유지',T.dress(w,b,'나',roof,shut))):
        m=T.Mem(w,V); e=(cx+ang[0]*r*.72,b['y1']+H*.62+4,cz+ang[1]*r*.72); im=render(m,e,(cx,b['y1']+H*.45,cz),size=(600,600),fov=58,maxd=r*2.3); ImageDraw.Draw(im).text((8,5),t,font=F,fill=(255,255,0),stroke_width=2,stroke_fill=(0,0,0)); I.append(im); print(no,t,int((V!=w.V).sum()),flush=True)
    c=Image.new('RGB',(1808,600),'white'); [c.paste(i,(604*k,0)) for k,i in enumerate(I)]; c.save(WS/f'Preview/23-1/시안_{no}.png')
if __name__=='__main__': main(int(sys.argv[1]),sys.argv[2],sys.argv[3],tuple(int(t) for t in sys.argv[4].split(',')) if len(sys.argv)>4 else (-1,1))
