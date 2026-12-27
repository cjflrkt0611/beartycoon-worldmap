"""27-0 피라미드 내부 조감도: 지붕을 걷고 남동쪽 위에서 비스듬히 내려다봄(정본 블록 그대로). 조감.py <그림번호>"""
import sys; sys.path.insert(0,'../26-0'); from 공통 import *
ED2=Path(__file__).resolve().parent; PV2=WS/'Preview/27-0'; X0=Z0=-170; Y0=-64
import os; SRC=sys.argv[2] if len(sys.argv)>2 else '지금_피라미드'; d=np.load(ED2/f'{SRC}.npz'); V=ids(d['keys'])[d['v']]; T=C.tables(); NM=np.array(io.REG.names+['?'])
COL=np.array([C.color_of(n) for n in io.REG.names]+[(0,0,0)],np.float32)
SPEC={'chest':(255,150,0),'soul_lantern':(90,240,255),'soul_campfire':(90,240,255),'ladder':(60,190,70),'water':(50,120,235),'cobweb':(245,245,245),'skeleton_skull':(235,232,215),'gold_block':(255,225,40)}
for i,n in enumerate(io.REG.names):
    if n in SPEC: COL[i]=SPEC[n]
    elif n.startswith('smooth_sandstone'): COL[i]=(232,216,164)
    elif n=='cut_sandstone': COL[i]=(206,186,130)
    elif n=='sandstone' or n.startswith('sandstone_'): COL[i]=(219,201,148)
    elif n=='chiseled_sandstone': COL[i]=(190,166,108)
print('색 없는 블록',sorted({NM[k] for k in np.unique(V) if tuple(COL[k].astype(int))==tuple(np.array(C.color_of('없는블록')).astype(int))}))
def iso(S,rgb,s,cut=None,dark=None):
    """S: 찬 칸 [y,z,x], rgb: 칸별 번호→색(번호 배열), s: 한 칸 픽셀. 반환 그림과 (x,y,z)→픽셀 함수. dark: 어둡게 칠할 윗면(잘린 벽 속)"""
    ny,nz,nx=S.shape; W=(nx+nz)*s+20; H=(nx+nz)*s//2+ny*s+20; ox=nz*s+10; oy=ny*s+10
    im=np.zeros((H*W,3),np.uint8)+np.array((24,26,34),np.uint8); zb=np.full(H*W,-1,np.int32)
    pad=lambda a,ax:np.concatenate([np.take(a,range(1,a.shape[ax]),ax),np.zeros_like(np.take(a,[0],ax))],ax)
    for face,ax,k in (('top',0,1.),('south',1,.80),('east',2,.60)):
        E=S&~pad(S,ax); y,z,x=np.nonzero(E); dep=x+y+z; od=np.argsort(dep,kind='stable'); y,z,x,dep=y[od],z[od],x[od],dep[od]; c=COL[rgb[y,z,x]]*k*(.94+.06*((x+z+y)%2))[:,None]
        if face=='top' and dark is not None: q=dark[y,z,x]; c[q]=(62,46,38)
        elif dark is not None: q=dark[y,z,x]; c[q]*=.92
        c=np.clip(c,0,255).astype(np.uint8); px=ox+(x-z)*s; py=oy+(x+z)*s//2-y*s
        if face=='top': off=[(a,b) for a in range(-s,s) for b in range(0,s) if abs(a+.5)/s+abs(b+.5-s/2)/(s/2)<=1.01]; dy=-s
        elif face=='south': off=[(a,b+(a+s)//2+s//2) for a in range(-s,0) for b in range(s)]; dy=-s
        else: off=[(a,b+s-(a//2+1) if False else b+s-(a+1)//2) for a in range(0,s) for b in range(s)]; dy=-s
        for a,b in off:
            i=(py+dy+b)*W+px+a; ok=(i>=0)&(i<H*W); j=i[ok]; dd=dep[ok]; t=np.full(H*W,-1,np.int32); t[j]=np.arange(len(j)); u=np.nonzero(t>=0)[0]; e=t[u]; m=dd[e]>=zb[u]; u,e=u[m],e[m]; zb[u]=dd[e]; im[u]=c[ok][e]
    return Image.fromarray(im.reshape(H,W,3)),lambda x,y,z:(ox+(x-z)*s,oy+(x+z)*s/2-y*s)
def tag(D,p,t,f,c=(255,255,255),bg=(20,22,30)):
    w=D.textlength(t,font=f); h=f.size; x,y=p; D.rounded_rectangle((x-w/2-7,y-h/2-5,x+w/2+7,y+h/2+6),6,fill=bg,outline=c); D.text((x-w/2,y-h/2-2),t,font=f,fill=c)
air=T['air'][V]|np.isin(NM[V],['iron_chain'])
def floor(xr,zr,y0,y1,s,marks,title,keep=None,pad=5,box=None):
    """바닥 y0-1 부터 y1 까지만 남김. 실내에서 먼 꽉 찬 돌은 잘린 면으로 어둡게"""
    sl=np.s_[y0-1-Y0:y1+1-Y0,zr[0]-Z0:zr[1]+1-Z0,xr[0]-X0:xr[1]+1-X0]; S=~air[sl]; rgb=V[sl]
    room=ndi.binary_dilation((air[sl]).any(0),iterations=pad); gx,gz=np.meshgrid(np.arange(xr[0],xr[1]+1),np.arange(zr[0],zr[1]+1)); room=room if box is None else ((abs(gx)<=box[0])&(gz>=box[1])&(gz<=box[2])|(abs(gx)<=9)&(gz>=box[1])); S&=room[None]; dk=np.zeros_like(S); dk[-1]=True; dk[-1]&=~np.isin(NM[rgb[-1]],list(SPEC))
    im,pj=iso(S,rgb,s,dark=dk); D=ImageDraw.Draw(im)
    for t,(x,y,z) in marks.items(): tag(D,pj(x-xr[0],y-(y0-1),z-zr[0]),t,F(20))
    a=np.asarray(im); m=(a!=np.array((24,26,34))).any(2); r=np.nonzero(m.any(1))[0]; c=np.nonzero(m.any(0))[0]; im=im.crop((max(0,c[0]-14),max(0,r[0]-14),min(im.width,c[-1]+14),min(im.height,r[-1]+14)))
    O=Image.new('RGB',(im.width,im.height+52),(24,26,34)); O.paste(im,(0,52)); ImageDraw.Draw(O).text((14,12),title,font=F(26),fill='white'); return O
def g1(): return floor((-94,94),(-92,112),4,7,4,{'남문 굴':(0,8,100),'수호자의 전당':(0,8,60),'둘레 회랑':(42,8,30),'무너진 다리 전당':(66,8,0),'보물 감실(상자)':(88,12,0),'미로':(-66,8,-6),'미로 끝 상자':(-50,9,-26),'열주 성소(상자 2)':(0,8,-66),'대회랑 오르막':(0,8,24),'지하로 내려가는 굴':(-36,8,22)},'1층 (바닥 Y4) · 지붕을 걷고 남동쪽 위에서 내려다봄',box=(94,-92,94))
def g2(): return floor((-20,20),(-36,44),46,50,8,{'왕의 방':(6,50,-10),'석관':(0,50,-21),'대회랑에서 올라옴':(0,47,4),'숨은 방 사다리':(13,52,-30),'지하에서 오는 사다리':(-13,52,-25)},'왕의 방 (바닥 Y46)')
def g3(): return floor((-20,20),(-36,-6),64,67,8,{'숨은 방(상자)':(2,68,-22)},'왕의 방 위 숨은 방 (바닥 Y64)')
def g4(): return floor((-64,64),(-64,64),-32,-29,6,{'내려가는 굴 도착':(-36,-28,4),'가운데 구덩이':(0,-28,0),'북서 묘실(상자)':(-54,-26,-54),'북동 묘실(상자)':(54,-26,-54),'남서 묘실(상자)':(-54,-26,54),'남동 묘실(상자)':(54,-26,54)},'지하 1층 묘실 거리 (바닥 Y-32)',box=(64,-64,64))
def g5(): return floor((-29,29),(-31,29),-56,-49,8,{'보물 단(상자 3)':(0,-49,-20),'물웅덩이(구덩이 착지)':(0,-55,2),'왕의 방으로 가는 사다리':(-13,-47,-25)},'지하 2층 보물방 (바닥 Y-56)')
def g0():
    """동쪽 절반을 걷어낸 단면: 가운데 줄에서 자름"""
    s=3; xr=(-165,3); zr=(-140,150); y0,y1=-62,130; sl=np.s_[y0-Y0:y1+1-Y0,zr[0]-Z0:zr[1]+1-Z0,xr[0]-X0:xr[1]+1-X0]; S=~air[sl]; rgb=V[sl].copy()
    # 가운데 x>0 은 걷되 x<=0 만 남김
    xs=np.arange(xr[0],xr[1]+1); S[:,:,xs>0]=False; dk=None
    im=np.zeros(1); ny,nz,nx=S.shape
    # 정면(동쪽)에서 본 원근 없는 단면: 깊이에 따라 어둡게
    idx=np.where(S.any(2),nx-1-np.argmax(S[:,:,::-1],2),-1); yy,zz=np.mgrid[0:ny,0:nz]; c=COL[rgb[yy,zz,idx]]; dep=(xs==0).argmax()-idx; k=np.where(dep==0,.42,np.clip(1.1-dep*.012,.5,1.1)); c=c*k[...,None]; c[dep==0]=(96,74,54); c[idx<0]=(150,190,232); dep_=np.broadcast_to(np.arange(ny)[:,None]+y0<4,idx.shape); c[(idx<0)&dep_]=(110,96,70)
    a=np.clip(c,0,255).astype(np.uint8)[::-1][:, ::-1]; im=Image.fromarray(a).resize((nz*5,ny*5),0); O=Image.new('RGB',(im.width,im.height+52),(24,26,34)); O.paste(im,(0,52)); D=ImageDraw.Draw(O); D.text((14,12),'반으로 자른 모습 · 동쪽에서 봄 (왼쪽이 남쪽 정문, 오른쪽이 북쪽)',font=F(26),fill='white'); pj=lambda z,y:((zr[1]-z+.5)*5,52+(y1-y+.5)*5)
    if SRC!='지금_피라미드':
        LB={'① 남문 Y4':(100,20),'② 수호자의 전당':(60,22),'③ 빛의 우물':(0,12),'열주 성소':(-67,22),'⑤ 발코니 Y24':(-44,32),'⑦ 왕의 방 Y64':(-34,70),'숨은 별의 방 Y84':(-28,87)}
        D.text((14,12),'',font=F(26)); D.rectangle((0,0,O.width,52),fill=(24,26,34)); D.text((14,12),'새 구조안 · 반으로 자른 모습 (왼쪽이 남쪽 정문)',font=F(26),fill='white')
        pt=lambda L:[pj(z,y) for z,y in L]
        for x_ in range(-2,3): D.line(pt([(x_*.9,62),(x_*.9,6)]),fill=(255,240,150),width=3)
        for L,c in (([(125,6),(12,6)],(230,60,50)),([(-22,26),(21,66),(12,66)],(230,60,50)),([(0,64),(0,8)],(60,130,240))):
            D.line(pt(L),fill=c,width=7); (a0,b0),(a1,b1)=pt(L)[-2:]; k=np.array([a1-a0,b1-b0])/max(1,np.hypot(a1-a0,b1-b0)); n=np.array([-k[1],k[0]]); e=np.array([a1,b1]); D.polygon([tuple(e+k*16),tuple(e-k*8+n*13),tuple(e-k*8-n*13)],fill=c)
        for q,(z,y) in LB.items(): tag(D,pj(z,y),q,F(20))
        tag(D,pj(46,54),'⑥ 대회랑 (벽 뒤로 오름)',F(20)); tag(D,pj(4,43),'⑧ 물로 뛰어내려 돌아옴',F(20),(170,210,255)); return O
    for t,(z,y) in {'남문 굴 Y4':(100,20),'수호자의 전당':(60,22),'대회랑 오르막':(20,34),'왕의 방 Y46':(-16,64),'숨은 방 Y64':(-21,75),'열주 성소':(-67,22),'지하 1층 Y-32':(32,-24),'구덩이':(0,-38),'지하 2층 보물방 Y-56':(0,-49)}.items(): tag(D,pj(z,y),t,F(20))
    return O
def n1(): return floor((-94,94),(-92,112),4,7,4,{'① 남문':(0,8,104),'② 수호자의 전당':(0,8,60),'③ 빛의 우물':(0,10,0),'서쪽: 미로':(-66,8,0),'북쪽: 열주 성소':(0,8,-66),'동쪽: 무너진 다리':(66,8,-2),'④ 오름 계단 (서)':(-72,8,24),'④ 오름 계단 (북)':(30,8,-74),'④ 오름 계단 (동)':(74,8,20)},'새 구조안 · 1층 (바닥 Y4)',box=(94,-92,94))
def n2(): return floor((-64,64),(-64,48),24,28,6,{'⑤ 발코니 (우물을 내려다봄)':(0,28,24),'서쪽 날개에서 옴':(-52,29,22),'북쪽 날개에서 옴':(24,29,-54),'동쪽 날개에서 옴':(52,29,16),'⑥ 대회랑 (서)':(-35,28,-20),'⑥ 대회랑 (동)':(35,28,-20),'부장품 방':(-36,29,36),'부장품 방 ':(36,29,36),'부장품 방  ':(-36,29,-37),'부장품 방   ':(36,29,-37)},'새 구조안 · 2층 (바닥 Y24)',box=(64,-64,48))
def n3(): return floor((-44,44),(-24,32),64,68,8,{'⑦ 왕의 방':(9,68,8),'석관·증표 제단':(0,69,-13),'우물 구멍 (물로 뛰어내림)':(0,65,0),'대회랑에서 올라옴 (서)':(-35,68,23),'대회랑에서 올라옴 (동)':(35,68,23),'별의 방 사다리':(15,69,-15)},'새 구조안 · 3층 (바닥 Y64)',box=(44,-24,32))
if __name__=='__main__': n=sys.argv[1]; (globals()['g'+n] if n[0]!='n' else globals()[n])().save(PV2/f'피라미드_{n}.png')
