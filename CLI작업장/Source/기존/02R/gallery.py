import sys,json,pathlib; sys.path.insert(0,'/home/claude/r2/scripts')
from oblique import *
import boxvol
from rio import names as RN
O=pathlib.Path('/home/claude/r2/orig')
A={p:(np.load(f'/home/claude/r2/{p}h.npy',mmap_mode='r'),np.load(f'/home/claude/r2/{p}top.npy',mmap_mode='r'),np.load(f'/home/claude/r2/{p}names.npy')) for p in ('','n')}
F=font(20); f2=font(15)
def lut():
    t=np.zeros((len(RN),3))
    for i,n in enumerate(RN):
        c=COL.get(n)
        if c is None: c=(205,220,228) if n in ('air','cave_air') else (60,110,50) if n.endswith('leaves') else (100,80,50) if n.endswith('log') else (125,125,120)
        t[i]=c
    return t
def section(axis,fixed,a0,a1,y0,y1,world=None,s=2):
    if axis=='x': b=(a0,fixed,a1,fixed)
    else: b=(fixed,a0,fixed,a1)
    V=boxvol.load(b,y0,y1,world) if world else boxvol.load(b,y0,y1)
    sl=V[:,0,:] if axis=='x' else V[:,:,0]
    L=lut(); img=L[sl][::-1]
    return Image.fromarray(np.uint8(img)).resize((sl.shape[1]*s,sl.shape[0]*s),Image.NEAREST)
def aerial(p,box,s): h,t,n=A[p]; return hill(h,t,n,box,s)
def obl(p,box,rot,s=1,clip=None,ymin=50):
    h,t,n=A[p]
    if clip is not None:
        hh=np.minimum(np.array(h[box[1]:box[3]+1,box[0]:box[2]+1]),clip); H=np.zeros(h.shape,np.int16) if False else None
        full=np.array(h).copy() if False else None
        tmp=np.zeros((box[3]+1,box[2]+1),np.int16); tmp[box[1]:,box[0]:]=hh
        return render(tmp,t,n,box,rot=rot,s=s,ymin=ymin)
    return render(h,t,n,box,rot=rot,s=s,ymin=ymin)
def sheet(title,rows,out,note=''):
    W=max(sum(im.width for _,im in r)+20*(len(r)+1) for r in rows); Hh=60+sum(max(im.height for _,im in r)+40 for r in rows)+30
    c=Image.new('RGB',(W,Hh),(24,32,34)); d=ImageDraw.Draw(c); d.text((16,14),title,font=F,fill='white'); y=60
    for r in rows:
        x=20
        for lab,im in r:
            d.text((x,y),lab,font=f2,fill=(220,220,220)); c.paste(im,(x,y+24)); x+=im.width+20
        y+=max(im.height for _,im in r)+40
    if note: d.text((16,Hh-26),note,font=f2,fill=(190,190,190))
    c.save(out); print(out,c.size)
P='/home/claude/r2/out/preview/'
def boss():
    box=(1690,3760,1860,3950)
    rows=[[('ChatGPT W07 (재작업 전) 조감',aerial('',box,3)),('재작업 후 조감',aerial('n',box,3))],
          [('서→동 단면 Z3852 (전)',section('x',3852,1690,1860,55,250,O)),('서→동 단면 Z3852 (후)',section('x',3852,1690,1860,55,250))],
          [('북→남 단면 X1770 (전)',section('z',1770,3760,3950,55,200,O)),('북→남 단면 X1770 (후)',section('z',1770,3760,3950,55,200))],
          [('후: 비스듬한 조감(Y150에서 잘라 분지 노출, 남서→북동)',obl('n',(1690,3770,1860,3940),3,2,150,55))]]
    sheet('① 보스 제단 분지 — 중심 (1770,3852), 바닥 Y67·해자 수면 Y66',rows,P+'02R_보스분지_전후.png','단면: 1칸=1블록(2px), 색은 블록 판독값. 서봉 정상(1749,3775)·동봉 정상(1838,3787)은 단면 밖에서 보존.')
def ridge():
    box=(4100,1250,4500,1960)
    rows=[[('전 조감',aerial('',box,1)),('후 조감 (연결 고원 + W 다리)',aerial('n',box,1))],
          [('고원 가로 단면 Z1600 (후)',section('x',1600,4120,4330,60,250)),('다리 축 단면 Z1854 (후)',section('x',1854,4220,4380,60,240))],
          [('북쪽 지그재그 오름 면 단면 X4214 (후)',section('z',4214,1270,1400,60,250))],
          [('후: 비스듬한 조감 (남동→북서)',obl('n',(4110,1260,4380,1900),0,1,None,60))]]
    sheet('③ 툰드라→바람 연결 고원 + ② W 고원 축 정렬 다리',rows,P+'02R_연결고원_W다리_전후.png','능선 Y238(툰드라 쪽) → Y217(다리), 다리 X축 X4277–4327·Z1851–1857·상판 Y217.')
def wplat():
    box=(4270,1760,4730,2150)
    sheet('② W 고원 — ChatGPT 나선 선반 철거(W05 암반 복원)',[[('전',aerial('',box,1)),('후',aerial('n',box,1))]],P+'02R_W고원_나선철거_전후.png')
def splat():
    box=(4880,2180,5200,2400)
    rows=[[('전',aerial('',box,2)),('후 (남벽 지그재그 4꺾임)',aerial('n',box,2))],
          [('남벽 단면 X5020 (전)',section('z',5020,2240,2390,60,230,O)),('남벽 단면 X5020 (후)',section('z',5020,2240,2390,60,230))],
          [('후: 비스듬한 조감 (남→북)',obl('n',(4900,2240,5160,2390),3,2,None,60))]]
    sheet('② S 고원 — 나선 폐기, 남쪽 절벽면 지그재그(다리 4꺾임·쉼터 4)',rows,P+'02R_S고원_지그재그_전후.png')
def poni():
    box=(4280,4450,4870,4940)
    rows=[[('전',aerial('',box,1)),('후',aerial('n',box,1))],
          [('동서 단면 Z4691 (숲길 다리, 후)',section('x',4691,4300,4840,55,115)),],
          [('관문 협곡 단면 X4503 (아치, 후)',section('z',4503,4560,4900,55,115))],
          [('후: 비스듬한 조감 (남동→북서)',obl('n',(4290,4460,4860,4930),0,1,None,55))]]
    sheet('④ 포니섬 — 섬 전체 협곡 + 잔디 고원 윗면',rows,P+'02R_포니_전후.png')
if __name__=='__main__':
    for f in sys.argv[1:]: globals()[f]()
