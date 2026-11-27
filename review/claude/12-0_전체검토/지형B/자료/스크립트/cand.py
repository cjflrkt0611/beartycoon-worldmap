import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render import *
G=load('ground',False); GN=load('gname',False); F=load('fluid',False); LV=load('lava',False); WK=load('walk',False)
lut=blockcol()
D=FIG/'후보'; D.mkdir(parents=True,exist_ok=True)
C=json.loads(open(A/'cands.json',encoding='utf8').read())
only=sys.argv[1:] 
for c in C:
    if only and c['id'] not in only: continue
    cx,cz,w=c['c'][0],c['c'][1],c['w']
    x0,z0=max(cx-w//2,0),max(cz-w//2,0); x1,z1=min(x0+w,6000),min(z0+w,6000)
    s=(slice(z0,z1),slice(x0,x1))
    tim=top_img(G[s],GN[s],F[s],LV[s],lut,x0,z0,1,ticks=64 if w<=600 else 128,marks=[tuple(m) for m in c.get('marks',[])])
    sc=600/max(tim.size); tim=tim.resize((int(tim.width*sc),int(tim.height*sc)),Image.LANCZOS)
    ims=[tim]
    for cam in c.get('eye',[]):
        ex,ez,tx,tz=cam[:4]; up=cam[4] if len(cam)>4 else 0
        ey=float(max(G[ez,ex],F[ez,ex]))+1+1.62+up
        yaw=np.degrees(np.arctan2(-(tx-ex),(tz-ez)))
        th=float(max(G[tz,tx],0)); dist=np.hypot(tx-ex,tz-ez)
        pitch=np.degrees(np.arctan2(th-ey, dist))*0.8
        bx0,bz0=max(min(ex,tx)-500,0),max(min(ez,tz)-500,0); bx1,bz1=min(max(ex,tx)+500,6000),min(max(ez,tz)+500,6000)
        ss=(slice(bz0,bz1),slice(bx0,bx1))
        im=eye(G[ss],GN[ss],F[ss],lut,bx0,bz0,(ex+.5,ey,ez+.5),yaw,pitch,W=800,H=380,maxd=700)
        d=ImageDraw.Draw(im); d.rectangle([0,0,800,20],fill=(0,0,0)); d.text((4,2),(f'눈높이(지면만, 나무 없음) ' if up==0 else f'지면+{up}칸 높이에서 ')+f'({ex},{int(ey-1.62-up)},{ez}) → ({tx},{tz}) 쪽',fill=(255,255,255),font=FN(13))
        ims.append(im)
    Wt=max(i.width for i in ims[1:]) if len(ims)>1 else 0
    H=max(ims[0].height, sum(i.height for i in ims[1:]))
    canvas=Image.new('RGB',(ims[0].width+Wt,H+30),(20,20,20))
    canvas.paste(ims[0],(0,30)); y=30
    for i in ims[1:]: canvas.paste(i,(ims[0].width,y)); y+=i.height
    d=ImageDraw.Draw(canvas); d.text((6,5),f"{c['id']} {c['name']}  (중심 {cx},{cz}, 폭 {w}블록, 위에서 본 지면 음영)",fill=(255,255,255),font=FN(16))
    canvas.save(D/f"{c['id']}.png"); print(c['id'],'ok')
