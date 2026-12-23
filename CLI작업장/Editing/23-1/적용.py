"""10채 가안 목록 + 전후 두 방향 그림. 적용.py 번호 → QA/23-1/<번호>.json, Preview/23-1/가_<번호>.png, 검사 줄"""
import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parent)); import 시안그림 as S, 단장 as T; import lib; lib.BK=lib.WS/'백업/15-1/23-1_로비단장_전/region'; from lib import *; import f_상태 as FS; from PIL import Image,ImageDraw
SP={2:('벽돌','spruce'),6:('벽돌','dark_oak'),4:('청록','spruce'),5:('청록','dark_oak'),9:('녹청','spruce'),10:('녹청','dark_oak'),11:('너와','dark_oak'),20:('너와','spruce'),8:('진흙','spruce'),3:('석판','spruce')}
def main(no):
    roof,shut=SP[no]; w=World(no,'전',m=5); b=E[no]['box']; V=T.dress(w,b,'가',roof,shut); ch=np.argwhere(V!=w.V); m=T.Mem(w,V); w2=World(no,'전',m=5); w2.V=V; w2.sh=V.shape
    # 이음 값: 바뀐 칸과 옆 칸
    st={(int(x)+w.o[0],int(y)+w.o[1],int(z)+w.o[2]) for y,z,x in ch}; fix=0
    for x,y,z in sorted({(x+a,y,z+c) for x,y,z in st for a,c in((0,0),(1,0),(-1,0),(0,1),(0,-1))}):
        i=w2.i(x,y,z)
        if i is None: continue
        n=io.REG.names[i]; q=dict(io.REG.props[i])
        if n.endswith(('_fence','_pane','bars')) and 'north' in q:
            v=dict(q)
            for d,(dx,dz) in DV.items():
                if (x,y,z) in st or (x+dx,y,z+dz) in st: v[d]='true' if FS.conn(w2,x,y,z,d) else 'false'
            if v!=q: V[y-w.o[1],z-w.o[2],x-w.o[0]]=io.REG.get(n,**v); fix+=1
    ch=np.argwhere(V!=w.V); L=[dict(x=int(x)+w.o[0],y=int(y)+w.o[1],z=int(z)+w.o[2],전=io.REG.keys[w.V[y,z,x]],후=io.REG.keys[V[y,z,x]]) for y,z,x in ch]
    (WS/'QA/23-1').mkdir(exist_ok=True); json.dump(L,open(WS/f'QA/23-1/{no}.json','w',encoding='utf8'),ensure_ascii=False)
    # 고칠 칸 = 지난 판(백업+지난 목록)과 새 판이 다른 칸만. 그 사이 게임에서 바뀐 칸은 건드리지 않음
    now=World(no,'후',m=5).V; old=w.V.copy()
    for q in json.load(open(WS/'Editing/23-1/단장_목록.json',encoding='utf8')):
        t=(q['y']-w.o[1],q['z']-w.o[2],q['x']-w.o[0])
        if b['x1']-5<=q['x']<=b['x2']+5 and b['z1']-5<=q['z']<=b['z2']+5 and b['y1']-2<=q['y']<b['y2']+4: old[t]=io.REG.get(q['후'].split('[')[0][10:],**(dict(e.split('=') for e in q['후'][:-1].split('[')[1].split(',')) if '[' in q['후'] else {}))
    pl=np.argwhere(now!=old); print(no,'게임에서 바뀐 칸',len(pl),collections.Counter((io.REG.names[old[tuple(t)]],io.REG.names[now[tuple(t)]]) for t in pl).most_common(6),'겹침',int(((now!=old)&(old!=V)).sum()))
    D=[dict(x=int(x)+w.o[0],y=int(y)+w.o[1],z=int(z)+w.o[2],전=io.REG.keys[old[y,z,x]],후=io.REG.keys[V[y,z,x]]) for y,z,x in np.argwhere(old!=V)]; json.dump(D,open(WS/f'QA/23-1/{no}_고침2.json','w',encoding='utf8'),ensure_ascii=False)
    import c_걷기 as cw; a0=cw.run(no,World(no,'전')); wv=World(no,'전'); o2=wv.o; wv.V=V[:wv.sh[0],1:1+wv.sh[1],1:1+wv.sh[2]]; a1=cw.run(no,wv); print(no,'고칠 칸',len(D),'걷기 전',cw.lv(a0[1],b),'후',cw.lv(a1[1],b))
    nm=lambda k:k.split('[')[0][10:]; c=collections.Counter((nm(d['전']),nm(d['후'])) for d in L); lost=[k for k in c if any(t in k[0] for t in('chest','barrel','door','bed','furnace','sign','lantern','campfire','glass'))and k[0]!=k[1]]
    # 뜬 덧붙임: 덧창·창턱 뒤가 빈 것
    fl=0
    for d in L:
        if nm(d['후']).endswith('_trapdoor'):
            f=d['후'].split('facing=')[1].split(',')[0]; dx,dz=DV[f]; fl+=w2.n(d['x']-dx,d['y'],d['z']-dz).endswith('air')
    print(no,E[no]['label'],roof,len(L),'이음',fix,'뒤 빈 덧창',fl,'잃은 것',lost,'벽 남은 짙은 판자',int(((np.array(io.REG.names)[V]=='dark_oak_planks')).sum()),c.most_common(9),flush=True)
    I=[]; cx,cz=(b['x1']+b['x2'])/2,(b['z1']+b['z2'])/2; Wd=max(b['x2']-b['x1'],b['z2']-b['z1']); H=b['y2']-b['y1']; r=max(Wd*1.05,H*.95)+6
    for t,VV,a in(('지금',w.V,(-1,1)),('가안',V,(-1,1)),('가안 뒤쪽',V,(1,-1))):
        e=(cx+a[0]*r*.72,b['y1']+H*.62+4,cz+a[1]*r*.72); im=S.render(T.Mem(w,VV),e,(cx,b['y1']+H*.45,cz),size=(600,560),fov=58,maxd=r*2.3); ImageDraw.Draw(im).text((8,5),f"{E[no]['label']} {t}",font=S.F,fill=(255,255,0),stroke_width=2,stroke_fill=(0,0,0)); I.append(im)
    k=Image.new('RGB',(1808,560),'white'); [k.paste(i,(604*j,0)) for j,i in enumerate(I)]; k.save(WS/f'Preview/23-1/가_{no}.png')
if __name__=='__main__': main(int(sys.argv[1]))
