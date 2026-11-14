from atlas import *
from quality import actual
from scipy.ndimage import uniform_filter
import csv
def csv_file(path,header,rows):
    with path.open('w',encoding='utf-8-sig',newline='') as out:
        tab=csv.writer(out);tab.writerow(header);tab.writerows(rows)
def maps():
    zmask=mmap(EDIT/'zone.npy');own=field_owner();g=actual('ground');f=actual('fluid')
    ids=actual('topid');canopy=np.array(['leaves' in n for n in names])[ids]
    fraction=uniform_filter(canopy.astype('f4'),size=41)
    inside=(zmask>0);waterarea=(f==62)&(g<62)
    classes=np.zeros(g.shape,'u1');classes[inside]=3
    classes[inside&(fraction<.075)&(g>=62)&np.isin(zmask,[5,6,9,10,11,12])]=5
    altered_wet=((before('fluid')==62)!=(f==62))
    classes[inside&altered_wet]=4;classes[waterarea]=6
    classes[(inside)&waterarea&(altered_wet)]=4
    classes[own>0]=1
    rd=field('road');classes[rd>-32000]=2
    obj=np.load(E/'objects.npy');classes[obj[:,2],obj[:,0]]=2
    classes[mmap(EDIT/'trail.npy')>0]=7
    np.save(EDIT/'management.npy',classes)
    key=['기존 외곽 경관','원본 핵심 보호구역','기존 시설·주 이동로','수정한 외곽·접경','수면 범위가 달라진 열','열린 경관','열린 수역','탐험 곁길']
    colors=np.array([(117,129,110),(81,106,94),(239,197,119),(158,155,104),(72,177,176),(193,192,139),(51,99,126),(221,153,105)],'u1')
    im=Image.new('RGB',(1950,1780),BG);d=header(im,'보호구역과 연결지대','W02 실측 관리도   ·   1화소 = 4블록   ·   북쪽 −Z',size=39)
    tile=Image.fromarray(colors[classes[::4,::4]]);im.paste(tile,(50,190))
    for s,x,z in MARKS:stamp(d,50+x/4,190+z/4,s,16)
    for i,s in enumerate(key):
        y=253+i*61;d.rectangle((1590,y,1613,y+21),fill=tuple(map(int,colors[i])));label(d,(1628,y-5),s,21)
    north(d,100,210);scale(d,92,1640,125,500)
    label(d,(54,1715),'관리 우선순위에 따라 한 열을 한 색으로 표시했다. 우각호·강·해안의 전후 수면 범위 변화는 청록색이다.',20,MUT)
    im.save(PREVIEW/'W02_보호구역_연결지대.png')
    save(EDIT/'management_legend.json',{i:k for i,k in enumerate(key)})
def tables():
    h=mmap(EDIT/'bed.npy');g=actual('ground');zone=mmap(EDIT/'zone.npy')
    records=[]
    def add(kind,name,x,y,z,box,ylo,yhi,n,how,why):
        records.append([kind,name,int(x),int(y),int(z),','.join(map(str,box)),int(ylo),int(yhi),int(n),how,why])
    for obj in js(EDIT/'zones.json'):
        i=obj['id'];x,z,_,_=obj['envelope'];zz,xx=np.where(zone==i)
        j=np.argmin((xx-x)**2+(zz-z)**2);x,z=int(xx[j]),int(zz[j]);floors=h[zz,xx]
        add('연결 경관',obj['name'],x,h[z,x],z,[xx.min(),zz.min(),xx.max(),zz.max()],floors.min(),floors.max(),len(xx),'W01 외곽 지형 재사용·재조형',obj['reason'])
    for f in js(QA/'input_survey.json')['existing_sites']:
        x,y,z=f['center'];w,d,ht=f['size'];bounds=[x-(w+1)//2,z-(d+1)//2,x+w//2,z+d//2]
        add('유적',f['name'],x,y,z,bounds,y,y+ht,(bounds[2]-bounds[0]+1)*(bounds[3]-bounds[1]+1),'같은 자리 재사용·문턱 보정','기존 유적의 공터를 열고 북쪽 출입구를 곁길에 맞춰 정비')
    for r in js(EDIT/'trails.json'):
        p=np.array(r['centerline_xz']);x,z=p[len(p)//2];xz=[*p.min(axis=0),*p.max(axis=0)]
        add('곁길 중심선',r['site']+' 곁길',x,h[z,x],z,xz,min(r['floor_y']),max(r['floor_y']),len(p),'신규','기존 주 이동로와 유적 문턱을 연결. 범위는 중심선, 통행 폭 3–5블록')
    add('상륙로','대륙 잔교와 승선 계단',3450,63,4360,[3446,4270,3454,4360],63,75,91*9,'기존 Z축 잔교 재사용·높이 보정','육지 길 Y75에서 기존 잔교 Y67로 내려가고 바다 쪽 머리를 Y63까지 낮춘다.')
    for title,x,z,bbox,why in [
         ('저지강 굽이와 하안단구',3960,3415,[3660,1665,4439,4390],'기존 석교 통과, 바깥 둑과 안쪽 퇴적지 형성'),
         ('남서 본류와 제분소 하안',1192,4280,[870,3535,2170,5970],'제분소 가까이 굽어 바다로 흐르는 본류'),
         ('우각호와 옛 물길',755,4522,[490,4165,1028,4654],'기존 위치의 옛 물길을 독립된 얕은 수면으로 재조형'),
         ('감조 하구의 두 물길',1680,5450,[1100,4800,2380,5800],'직선 분기 수로가 있던 낮은 지대를 둔덕 양쪽으로 재편'),
         ('남부 만과 짧은 암반 곶',3175,4460,[2800,3910,3960,4780],'잔교와 군도 조망을 유지하며 대륙붕 경사를 변화')]:
        x0,z0,x1,z1=bbox;region=np.s_[z0:z1+1,x0:x1+1]
        sel=h[region][(zone[region]!=0)&(field_owner()[region]==0)]
        add('수계·해안 설계 범위',title,x,62,z,bbox,sel.min(),sel.max(),sel.size,'W01 수계·해안 재조형',why+' / Y62 수면 기준. 범위는 설계 창, Y 통계는 창 안의 수정 가능 열')
    csv_file(OUT/'W02_접경_여백_배치표.csv',['구분','요소','전역 X','기준 Y','전역 Z','범위 Xmin,Zmin,Xmax,Zmax','Y최소','Y최대','열 또는 중심선 표본수','재사용·이동·신규','선택 이유'],records)
    with (BASE/'W01_지역별_변환표.csv').open(encoding='utf-8-sig') as src:trs=list(csv.DictReader(src))
    csv_file(OUT/'W02_지역별_변환표.csv',['지역','원본','원본 캔버스 XZ','로컬 기준 XZ','W01 전역 대응 XZ','W02 전역 대응 XZ','원본→W01 수평','원본→W01 수직','원본→W01 시계 회전°','W01→W02 수평/수직','W01→W02 회전·이동','높이 기준 Y','W02 보호 bbox','검토 상태'],
        [[t['name'],t['source_code'],t['source_canvas_xz'],t['local_anchor_xz'],t['global_anchor_xz'],t['global_anchor_xz'],t['horizontal_scale'],t['vertical_scale'],t['clockwise_degrees'],'1 / 1','0° / (0,0)',62,t['global_core_bbox_xz'],t['approval_status']] for t in trs])
def sections():
    spec=[('화산–엘프 산록',(780,1690),(1370,2500)),('황혼–툰드라',(3070,1490),(4030,750)),('설산–바람 고개',(3740,1090),(4690,1730)),('로비 서문 진입',(1535,2780),(2830,3250)),('본류 양안과 사막 외벽',(3740,3405),(4420,3405)),('우각호와 제분소',(550,4405),(1385,4290)),('내해 방향 남부 곶',(3130,4070),(3200,4760)),('감조 하구',(1370,5380),(1940,5425))]
    im=Image.new('RGB',(1800,1390),BG);d=header(im,'여덟 방향 지형 단면','실제 저장 블록   ·   공통 세로축 Y 25–260   ·   가로축은 각 측선의 이동 거리',size=39)
    rows=[]
    for i,(title,a,b) in enumerate(spec):
        x,z=np.rint(np.linspace(a,b,round(math.dist(a,b))+1)).astype(int).T
        old=before('ground')[z,x];g=actual('ground')[z,x];top=actual('height')[z,x];f=actual('fluid')[z,x]
        left=68+(i%2)*888;y0=243+(i//2)*271;hei=160;w=796
        label(d,(left,y0-30),title,21,INK,True); label(d,(left,y0+hei+9),f'{a} → {b}   ·   {len(x)-1} 블록',17,MUT)
        px=np.linspace(left,left+w,len(x));py=lambda y:y0+hei-(y-25)*hei/235
        for Y in [62,120,200]:
            d.line((left,py(Y),left+w,py(Y)),fill=(57,74,68));label(d,(left-5,py(Y)),str(Y),13,MUT,anchor='rm')
        def line(arr,color,width):
            d.line(list(zip(px,py(arr))),fill=color,width=width)
        line(top,(94,132,99),2);line(old,(213,171,113),2);line(g,(183,210,149),2)
        for j in np.flatnonzero(f>=25):
            if j+1<len(f) and f[j+1]>=25:d.line((px[j],py(f[j]),px[j+1],py(f[j+1])),fill=(87,193,203),width=2)
        rows+=list(zip([title]*len(x),x,z,old,g,top,f))
    label(d,(68,1336),'황갈색  W01 지반      연두  W02 지반      녹색  W02 수목·구조물 상면      청록  W02 유체 상면',20,MUT)
    im.save(PREVIEW/'W02_실측_다방향단면.png')
    csv_file(QA/'단면_실측.csv',['측선','X','Z','W01 지반 Y','W02 지반 Y','W02 상면 Y','W02 유체 상면 Y (-64 없음)'],rows)
def main():maps();tables();sections()
if __name__=='__main__':main()
