"""정본의 필요한 리전만 복사한 시험 서버에서 가짜 사람이 자리마다 직접 풀어 봄. python 시험.py <새 폴더> <묶음/모두> [자리…]"""
import sys,os,glob,pathlib,subprocess,re,time,json,shutil,math; H=pathlib.Path(__file__).resolve().parent; os.chdir(H/'../37-1'); sys.path.insert(0,str(H)); from 팩 import 자리읽기,무늬
B=pathlib.Path(sys.argv[1]).resolve(); LOAD=sys.argv[2]=='부하'; part,of=(5,1) if LOAD else map(int,sys.argv[2].split('/')); PK=pathlib.Path(os.environ['BT_PACK']) if 'BT_PACK' in os.environ else H/'팩/bt_hide' if not LOAD or sys.argv[3]=='24' else pathlib.Path(sys.argv[3]); 자=자리읽기(); 고름=[int(a) for a in sys.argv[3:]] if not LOAD else []; 자들=[i for i in 자 if i>int(os.environ['BT_NEW'])] if os.environ.get('BT_NEW') else list(자)
only=list(자) if LOAD else 고름 or [i for k,i in enumerate(sorted(자들,key=lambda i:(자[i]['곰자리'][0]//512,자[i]['곰자리'][2]//512))) if k*of//len(자들)==part]
W=pathlib.Path(os.path.expandvars(r'%APPDATA%\.minecraft\saves\BearTycoon_W07_건축배치')); D='dimensions/minecraft/overworld'; (B/'w').mkdir(parents=True); shutil.copy2(W/'level.dat',B/'w'); shutil.copytree(W/'data',B/'w/data',ignore=shutil.ignore_patterns('bt_place'))
RG={((int(자[i]['곰자리'][0])+a)>>9,(int(자[i]['곰자리'][2])+b)>>9) for i in only for a in(-90,90) for b in(-90,90)}|{(4,5)}
for s in os.listdir(W/D):
    p=W/D/s
    if s in('region','entities','poi'): (B/'w'/D/s).mkdir(parents=True); [shutil.copy2(p/f'r.{a}.{b}.mca',B/'w'/D/s) for a,b in RG if (p/f'r.{a}.{b}.mca').exists()]
    elif p.is_dir(): shutil.copytree(p,B/'w'/D/s)
(B/'w/datapacks').mkdir(); shutil.copytree(PK,B/'w/datapacks/bt_hide'); shutil.copytree(W/'datapacks/bt_npc',B/'w/datapacks/bt_npc')
J=glob.glob(os.path.expandvars(r'%LOCALAPPDATA%\Packages\Microsoft.4297127D64EC6_*\LocalCache\Local\runtime\java-runtime-epsilon\windows-x64\java-runtime-epsilon\bin'))[0]; SRC=pathlib.Path('../09-4b/srv').resolve(); CP=(SRC/'cp.txt').read_text().strip()
C=[]; c=lambda *a:C.append('\t'.join(map(str,a)))
far=(2400,120,2950); c('join','aa'); c('join','dd')
def go(n,p,dy=0,yaw=None): c('tp',n,p[0],p[1]+dy,p[2],*( [yaw] if yaw is not None else []))
def fresh(i,s): go('aa',s['보기']); go('dd',s['보기']); c('wait',70)
def bearclick(i,s,t):   # 나온 곰 누르기: 처음/또/다른 사람
    c('eq',f'{i} {t}: 풀면 곰이 나옴',f'#s{i}',1); c('wait',6); c('n0','aa'); c('n0','dd'); c('hit','aa',i,0); c('dn',f'{i} {t}: 곰을 누르면 +1','aa',1); c('bub',f'{i} {t}: 처음 만난 말이 남아 있음',i,s['첫']); c('hit','aa',i,0); c('dn',f'{i} {t}: 또 눌러도 그대로','aa',1); c('hit','dd',i,0); c('dn',f'{i} {t}: 다른 사람도 따로 +1','dd',1)
    되돌림(i,s,t)
def 되돌림(i,s,t):
    if t!='톡': go('aa',(s['보기'][0],s['보기'][1]+30,s['보기'][2])); go('dd',(s['보기'][0],s['보기'][1]+30,s['보기'][2])); c('until',f'#s{i}',0,560); c('eq',f'{i} {t}: 처음으로 되돌아감',f'#s{i}',0); c('count',f'{i} {t}: 되돌아간 뒤 소품 수가 처음과 같음',i)
def 바로찾음(i,s,t):   # 누른 사람은 그 자리에서 찾은 것이 되는 퍼즐
    c('eq',f'{i} {t}: 누르면 곰이 나옴',f'#s{i}',1); c('dn',f'{i} {t}: 누른 사람 바로 +1','aa',1); c('bub',f'{i} {t}: 처음 만난 말',i,s['첫']); c('wait',45); c('hit','aa',i,0); c('dn',f'{i} {t}: 또 눌러도 그대로','aa',1); c('hit','dd',i,0); c('dn',f'{i} {t}: 다른 사람도 따로 +1','dd',1); 되돌림(i,s,t)
if LOAD:
    C.clear(); [(c('join',f'p{i}'),go(f'p{i}',자[i]['보기'])) for i in only]; c('wait',300); [(c('cmd',f'function bt_hide:{k}'),c('wait',150),c('mspt',k,400)) for _ in range(3) for k in('remove','on')]; only=[]
찾음=set()
def 울림(p): return max([0]+[3 if d<14 else 2 if d<32 else 1 if d<56 else 0 for k,v in 자.items() if k not in 찾음 for d in[math.dist(p,v['곰자리'][:3])]])
def 방울(i,hs,끝=''):
    for h in hs: x,y,z=자[i]['곰자리'][:3]; p=(x,y+h,z); go('aa',p); go('dd',p); c('wait',24); c('bell',f'{i} 방울{끝}: {h}칸 떨어져 울림 {울림(p)}단계','aa',울림(p))
    c('tag',f'{i} 방울{끝}: 안 지닌 사람은 안 울림','dd',0)
for i in only:
    s=자[i]; t=s['퍼즐']
    if 'finder' in {q.stem for q in (PK/'data/bt_hide/function').glob('*')}: c('cmd','execute as aa run function bt_hide:finder'); c('wait',12); 방울(i,(75,50,25,9)); c('cmd','clear aa'); c('wait',22); c('tag',f'{i} 방울: 내려놓으면 멈춤','aa',0)
    fresh(i,s); c('mark',i)
    자리들=[m for m in re.findall(r'^summon \S+ (\S+) (\S+) (\S+) ',(PK/f'data/bt_hide/function/s{i}/on2.mcfunction').read_text('utf8'),re.M)]
    if 자리들 and t not in('졸졸',): c('pos',f'{i} {t}: 적은 자리 그대로 놓임({len(자리들)}개)',i,';'.join(','.join(m) for m in 자리들))
    if t=='무늬': c('gap',f'{i} 무늬: 카펫 조각이 서로 안 겹침',i)
    if t=='톡': c('eq',f'{i} 톡: 처음부터 나와 있음',f'#s{i}',1); c('n0','aa'); c('n0','dd'); c('hit','aa',i,0); c('dn',f'{i} 톡: 누르면 +1','aa',1); c('hit','aa',i,0); c('dn',f'{i} 톡: 또 눌러도 그대로','aa',1); c('hit','dd',i,0); c('dn',f'{i} 톡: 다른 사람도 +1','dd',1)
    if t=='졸졸': c('chase','aa',i,1); go('aa',s['보기'],20); c('wait',290); c('eq',f'{i} 졸졸: 안 따라가면 처음으로',f'#k{i}',0); c('chase','aa',i,3); c('wait',20); bearclick(i,s,t)
    if t=='살금':
        x,y,z=s['곰자리'][:3]; P=s['보기']; d=math.dist((x,z),(P[0],P[2])); u=((P[0]-x)/d,(P[2]-z)/d); Y=s.get('땅',[y]*3); far_=(x+u[0]*8,Y[0],z+u[1]*8); near=(x+u[0]*3.5,Y[1],z+u[1]*3.5); cl=(x+u[0]*1.8,Y[2],z+u[1]*1.8); go('dd',far_)
        go('aa',near); c('wait',4); c('ge',f'{i} 살금: 서서 가면 숨음',f'#w{i}',1); go('aa',far_); c('wait',130); c('count',f'{i} 살금: 물러나면 다시 나와 잠',i); go('dd',near); c('wait',150); c('eq',f'{i} 살금: 누가 계속 서 있어도 다시 나와 있음',f'#w{i}',0); c('count',f'{i} 살금: 서 있는 사람 곁 소품 수',i); c('sneak','aa',1); go('aa',cl); c('wait',4); bearclick(i,s,t); c('sneak','aa',0)
    if t=='돌':
        T=s['가운데']; T=(T[0]+2.35*math.cos(s['빈칸']*math.pi/4),T[1],T[2]+2.35*math.sin(s['빈칸']*math.pi/4)) if s.get('꼴')!='탑' else T; p=s['돌']
        c('hit','aa',i,1); c('eq',f'{i} {t}: 들면 진행',f'#k{i}',1); c('wait',3); go('aa',p,2); c('wait',5); go('dd',T); c('wait',4); c('eq',f'{i} {t}: 안 든 사람이 가도 안 풀림',f'#s{i}',0); c('quit','aa'); c('wait',5); c('eq',f'{i} {t}: 든 채 나가면 제자리로',f'#k{i}',0); c('join','aa'); go('aa',s['보기']); c('wait',10); c('hit','aa',i,1); go('aa',T); c('wait',4); bearclick(i,s,t)
    if t=='짚단':
        cx=s['가운데'][0]; c('hit','aa',i,1); c('eq',f'{i} 짚단: 누르면 시작',f'#k{i}',1); c('until',f'#k{i}',3,200); c('wait',10); c('bale','aa',i,1,cx); c('eq',f'{i} 짚단: 틀리면 안 풀림',f'#s{i}',0); c('wait',70); c('eq',f'{i} 짚단: 틀리면 처음으로',f'#k{i}',0); c('count',f'{i} 짚단: 처음으로 돌아간 몸 수',i)
        c('hit','dd',i,1); c('until',f'#k{i}',3,200); c('wait',620); c('eq',f'{i} 짚단: 안 고르고 떠나면 처음으로',f'#k{i}',0); c('hit','aa',i,1); c('until',f'#k{i}',3,200); c('wait',10); c('bale','aa',i,0,cx); bearclick(i,s,t)
    if t=='도토리': c('golf','aa',i,*s['구멍'],s['밭'][4],1,90 if i==50 else s.get('헛',180)); c('golf','aa',i,*s['구멍'],s['밭'][4],0,0); bearclick(i,s,t)
    if t=='고리':
        go('aa',s['그루터기']); c('wait',3); c('eq',f'{i} 고리: 밟으면 시작',f'#k{i}',1); go('aa',s['보기'],6); c('wait',s.get('시간',200)+15); c('eq',f'{i} 고리: 시간이 지나면 끝',f'#k{i}',0); c('wait',45); go('aa',s['그루터기']); c('wait',3)
        go('aa',s['고리'][1]); c('wait',2); c('eq',f'{i} 고리: 순서를 건너뛸 수 없음',f'#k{i}',1)
        for p in s['고리']: go('aa',p); c('wait',3)
        bearclick(i,s,t)
    if t=='등불':
        c('hit','aa',i,1); c('hit','aa',i,1); c('eq',f'{i} 등불: 같은 등불은 한 번만',f'#k{i}',1); c('wait',s.get('시간',300)+10); c('eq',f'{i} 등불: 시간이 지나면 꺼짐',f'#k{i}',0); [c('hit','aa' if j<3 else 'dd',i,j) for j in(1,2,3,4)]; bearclick(i,s,t)
    if t=='풍덩': x,y,z=s['고리']; go('aa',(x,y-.6,z)); c('wait',30); c('eq',f'{i} 풍덩: 헤엄쳐 들어가면 안 풀림',f'#s{i}',0); go('aa',(x+.3,y+1.4,z)); c('wait',3); go('aa',(x+.3,y-.5,z)); c('wait',3); bearclick(i,s,t)
    if t=='꽃':
        if len(s['꽃'])>1: go('aa',s['꽃'][1]); c('wait',3); c('eq',f'{i} 꽃: 순서를 건너뛸 수 없음',f'#k{i}',0); go('aa',s['꽃'][0]); c('wait',3); c('eq',f'{i} 꽃: 건드리면 다음으로',f'#k{i}',1); go('aa',s['보기'],20); c('wait',410); c('eq',f'{i} 꽃: 그만두면 처음으로',f'#k{i}',0); c('count',f'{i} 꽃: 소품 수',i)
        for p in s['꽃']: go('aa',p); c('wait',3)
        bearclick(i,s,t)
    if t=='변장': c('eq',f'{i} 변장: 처음에는 숨어 있음',f'#s{i}',0); c('n0','aa'); c('n0','dd'); c('hit','aa',i,1); 바로찾음(i,s,t)
    if t=='찌':
        c('untilk',f'#k{i}',0,60); c('hit','aa',i,1); c('eq',f'{i} 찌: 아무 때나 누르면 안 됨',f'#s{i}',0); c('untilk',f'#k{i}',1,400); c('eq',f'{i} 찌: 기다리면 쑥 들어감',f'#k{i}',1); c('low',f'{i} 찌: 들어간 것이 보임',i); c('wait',26); c('eq',f'{i} 찌: 놓치면 다시 떠오름',f'#k{i}',0); c('eq',f'{i} 찌: 놓치면 안 풀림',f'#s{i}',0); c('hit','aa',i,1); c('untilk',f'#k{i}',1,400); c('hit','aa',i,1); bearclick(i,s,t)
    if t=='다른하나':
        c('breath',f'{i} 다른하나: 한 개만 숨을 쉼',i); c('n0','aa'); c('n0','dd'); c('pick','aa',i,1); c('eq',f'{i} 다른하나: 틀리면 안 풀림',f'#s{i}',0); c('moved',f'{i} 다른하나: 틀리면 다른 것으로 옮겨 감',i); c('wait',40); c('count',f'{i} 다른하나: 틀린 뒤 몸 수',i); c('breath',f'{i} 다른하나: 옮긴 뒤에도 한 개만',i); c('pick','aa',i,0); c('atpile',f'{i} 다른하나: 누른 자리에서 나옴',i); 바로찾음(i,s,t)
    if t=='맞춤':
        a=s['서는자리']; g=s['조각'][1]; d=(g[0]-a[0],g[1]-a[1]-1.62,g[2]-a[2]); yw=math.degrees(math.atan2(-d[0],d[2])); pt=-math.degrees(math.atan2(d[1],math.hypot(d[0],d[2]))); L=math.hypot(d[0],d[2]); 옆=(a[0]-d[2]/L*1.5,a[1],a[2]+d[0]/L*1.5); 봄=lambda p,y_=0:c('tp','aa',*p[:3],yw+y_,pt)
        go('dd',s['보기'],20); 봄(a,70); c('wait',40); c('eq',f'{i} 맞춤: 딴 데를 보면 안 풀림',f'#s{i}',0); 봄(옆); c('wait',40); c('eq',f'{i} 맞춤: 한 칸 반 옆에서는 안 풀림',f'#s{i}',0); 봄(a); c('wait',8); c('eq',f'{i} 맞춤: 스쳐 지나가면 안 풀림',f'#s{i}',0); c('wait',20); c('eq',f'{i} 맞춤: 바라보면 풀림',f'#s{i}',1); c('until',f'#s{i}',0,560); c('wait',60); c('eq',f'{i} 맞춤: 계속 서 있어도 저절로 또 풀리지 않음',f'#s{i}',0); 봄((a[0],a[1]+8,a[2])); c('wait',5); 봄(a); c('wait',30); bearclick(i,s,t)
    if t=='따라':
        M=[sum(p[k] for p in s['북'])/4 for k in range(3)]; go('aa',M,1); c('wait',60); c('ge',f'{i} 따라: 가까이 가면 들려줌',f'#e{i}',20); c('song','aa',i,2); c('eq',f'{i} 따라: 틀리면 안 풀림',f'#s{i}',0); c('wait',45); c('eq',f'{i} 따라: 틀리면 다시 들려줌',f'#k{i}',0); c('song','aa',i,1); c('eq',f'{i} 따라: 누르는 중',f'#k{i}',1); c('wait',215); c('eq',f'{i} 따라: 그만두면 다시 들려줌',f'#k{i}',0); c('count',f'{i} 따라: 몸 수',i); c('song','aa',i,0); bearclick(i,s,t)
    if t=='무늬': c('look',f'{i} 무늬: 본은 무늬, 판은 민무늬로 보임',i,'빈'); c('hit','aa',i,5); c('eq',f'{i} 무늬: 누르고 있어도 한 번만 뒤집힘',f'#b4_{i}',1); c('hit','aa',i,5); c('eq',f'{i} 무늬: 다시 누르면 되돌아감',f'#b4_{i}',0); c('tiles','aa',i,1); c('eq',f'{i} 무늬: 하나 틀리면 안 풀림',f'#s{i}',0); c('tiles','aa',i,0); c('look',f'{i} 무늬: 맞춘 색이 눈에도 같음',i,'답'); bearclick(i,s,t)
    if i==20: c('tiles','aa',20,1); c('tiles','aa',20,0); c('eq','20 다시 풀림','#s20',1); go('dd',자[11]['보기']); c('wait',80); c('eq','20번 곰이 나온 동안 11번 자리가 켜짐','#on11',1); c('eq','20번 곰은 아직 나와 있음','#s20',1); c('tp','dd',*far)
    찾음.add(i)
    if 'finder' in {q.stem for q in (PK/'data/bt_hide/function').glob('*')}: c('cmd','execute as aa run function bt_hide:finder'); c('wait',12); 방울(i,(9,),' 찾은 뒤'); c('cmd','clear aa')
    c('tp','aa',*far); c('tp','dd',*far); c('wait',45); c('eq',f'{i} 아무도 없으면 꺼짐',f'#on{i}',0); c('none',f'{i} 아무도 없으면 몸이 치워짐',i)
[(go('aa',자[i]['보기']),c('wait',110),c('once',f'{i} 떠났다 다시 와도 몸이 한 벌',i)) for i in only]; c('tp','aa',*far); c('wait',60); c('ents','남은 것'); (B/'할일.txt').write_text('\n'.join(C),encoding='utf8'); (B/'무늬.txt').write_text('\n'.join(무늬)); (B/'더미.txt').write_text('\n'.join(f'{i} {j} {p[0]} {p[2]}' for i,s in 자.items() for j,p in enumerate(s.get('더미',[]))),encoding='utf8')
L=open('말풍선시험.java',encoding='utf8').read().split('\n'); k=next(k for k,l in enumerate(L) if 'static ServerPlayer join' in l); h='\n'.join(L[:k+2]+[l for l in L[k+2:] if 'static double[] mspt' in l]).replace('public class 말풍선시험','public class 곰시험'); m0=next(k for k,l in enumerate(L) if 'public static void main' in l); m='\n'.join(L[m0:m0+5])
body=r'''
  try{ Map<String,ServerPlayer> M=new HashMap<>(); Map<Integer,Integer> CNT=new HashMap<>(); Map<String,Integer> N0=new HashMap<>(); List<String> PT=Files.readAllLines(Path.of("무늬.txt")); run(()->S.getCommands().performPrefixedCommand(S.createCommandSourceStack(),"tick rate 100"));
   for(String l:Files.readAllLines(Path.of("할일.txt"))){ String[] q=l.split("\t"); try{ switch(q[0]){
    case "join": M.put(q[1],join(q[1])); P=M.get(q[1]); ticks(10); break;
    case "bub": { String[] g={""}; run(()->g[0]=nbt("bt_hide_t"+q[2])); chk(q[1],g[0].contains(q[3]),g[0].replaceAll(".*text:","text:")); break; }
    case "pos": { int i=Integer.parseInt(q[2]); List<Vec3> ps=new ArrayList<>(); run(()->{ for(Entity e:S.overworld().getAllEntities()) if(e.entityTags().contains("bt_hide_"+i)&&!e.isRemoved()) ps.add(e.position()); }); int bad=0; String f=""; for(String o:q[3].split(";")){ String[] w=o.split(","); Vec3 v=new Vec3(D(w[0]),D(w[1]),D(w[2])); double b=1e9; for(Vec3 x:ps) b=Math.min(b,Math.hypot(x.x-v.x,x.z-v.z)); if(b>.01){ bad++; f+=o+"("+String.format("%.2f",b)+") "; } } chk(q[1],bad==0,bad+"개 어긋남 "+f); break; }
    case "gap": { int i=Integer.parseInt(q[2]); List<Vec3> ps=new ArrayList<>(); run(()->{ for(Entity e:S.overworld().getAllEntities()) if(e.entityTags().contains("bt_hide_"+i)&&!e.isRemoved()&&e instanceof Display.BlockDisplay) ps.add(e.position()); }); int bad=0; for(int x=0;x<ps.size();x++) for(int y=0;y<x;y++) if(Math.abs(ps.get(x).x-ps.get(y).x)<.56&&Math.abs(ps.get(x).z-ps.get(y).z)<.56) bad++; chk(q[1],ps.size()==18&&bad==0,ps.size()+"조각, 겹친 쌍 "+bad); break; }
    case "look": { int i=Integer.parseInt(q[2]); String t=PT.get(sc("#r"+i)); StringBuilder u=new StringBuilder(),v=new StringBuilder(); run(()->{ for(int j=0;j<9;j++){ u.append(nbt("bt_hide_q"+i+"_"+j).contains("orange_wool")?1:0); v.append(nbt("bt_hide_y"+i+"_"+j).contains("orange_wool")?1:0); } }); chk(q[1],u.toString().equals(t)&&v.toString().equals(q[3].equals("답")?t:"000000000"),u+" "+v+" "+t); break; }
    case "bale": { int i=Integer.parseInt(q[2]); ServerPlayer p=M.get(q[1]); int r=sc("#r"+i),sl=sc("#p"+r+"_"+i); double[] e=pos("bt_hide_o"+i+"_"+r); double cx=D(q[4]); chk(i+" 짚단: 보이는 자리와 셈이 같음",Math.abs(e[0]-(cx+2*(sl-1)))<.01,e[0]+" "+sl); hit(p,i,2+(q[3].equals("1")?(sl+1)%3:sl),null); break; }
    case "untilk": { for(int t=0;t<Integer.parseInt(q[3])&&sc(q[1])!=Integer.parseInt(q[2]);t++) ticks(1); break; }
    case "low": { ticks(5); double[] e=pos("bt_hide_o"+q[2]); double b=0; double[] u=new double[3]; run(()->{ for(Entity x:S.overworld().getAllEntities()) if(x instanceof Interaction&&x.entityTags().contains("bt_hide_"+q[2])&&!x.isRemoved()) u[1]=x.getY(); }); chk(q[1],e[1]<u[1]+.3-.4,e[1]+" "+u[1]); break; }
    case "breath": { int i=Integer.parseInt(q[2]),r=sc("#r"+i); boolean[] z=new boolean[5]; for(int t=0;t<60;t++){ run(()->{ for(int j=0;j<5;j++){ Entity e=find("bt_hide_o"+i+"_"+j); if(e!=null){ var m=java.util.regex.Pattern.compile("scale:\\[([-0-9.]+)f?,([-0-9.]+)").matcher(nbt("bt_hide_o"+i+"_"+j)); if(m.find()&&Math.abs(D(m.group(1))-D(m.group(2)))>.02) z[j]=true; } } }); ticks(1); } int n=0; for(boolean x:z) if(x) n++; chk(q[1],n==1&&z[r],java.util.Arrays.toString(z)+" "+r); break; }
    case "pick": { int i=Integer.parseInt(q[2]),r=sc("#r"+i); RR=r; hit(M.get(q[1]),i,1+(q[3].equals("1")?(r+1)%5:r),null); break; }
    case "moved": { int r=sc("#r"+q[2]); chk(q[1],r!=RR,RR+" "+r); break; }
    case "atpile": { int i=Integer.parseInt(q[2]); double[] b=pos("bt_hide_B"+i); String[] L=Files.readString(Path.of("더미.txt")).split("\n"); String[] w=null; for(String o:L) if(o.startsWith(i+" "+RR+" ")) w=o.split(" "); chk(q[1],Math.hypot(b[0]-D(w[2]),b[2]-D(w[3]))<.01,b[0]+","+b[2]+" "+RR); break; }
    case "song": { int i=Integer.parseInt(q[2]); ServerPlayer p=M.get(q[1]); if(q[3].equals("2")){ hit(p,i,1+sc("#q0_"+i),null); hit(p,i,1+(sc("#q1_"+i)+1)%4,null); chk(i+" 따라: 둘째를 틀림",sc("#k"+i)==2,""+sc("#k"+i)); } else for(int m0=0;m0<(q[3].equals("1")?2:4);m0++) hit(p,i,1+sc("#q"+m0+"_"+i),null); break; }
    case "bell": { ServerPlayer p=M.get(q[2]); int g=ps(p,"bt_hide_g"),h=ps(p,"bt_hide_h"),e=Integer.parseInt(q[3]); chk(q[1],g==e&&(e==0||h>=1)&&p.entityTags().contains("bt_hide_fd"),g+" "+h+" "+p.entityTags()); break; }
    case "tag": { ServerPlayer p=M.get(q[2]); chk(q[1],p.entityTags().contains("bt_hide_fd")==q[3].equals("1"),""+p.entityTags()); break; }
    case "cmd": run(()->S.getCommands().performPrefixedCommand(S.createCommandSourceStack(),q[1])); break;
    case "mspt": { double[] r=mspt(Integer.parseInt(q[2])); OUT.add(String.format("   %s 평균 %.2f 가운데 %.2f 95%% %.2f ms",q[1],r[0],r[1],r[2])); break; }
    case "quit": { ServerPlayer p=M.get(q[1]); run(()->S.getPlayerList().remove(p)); break; }
    case "tp": { ServerPlayer p=M.get(q[1]); run(()->{ goP(p,D(q[2]),D(q[3]),D(q[4])); p.getAbilities().flying=true; if(q.length>5){ p.setYRot((float)D(q[5])); } if(q.length>6) p.setXRot((float)D(q[6])); }); ticks(2); break; }
    case "wait": ticks(Integer.parseInt(q[1])); break;
    case "until": { for(int t=0;t<Integer.parseInt(q[3])&&sc(q[1])!=Integer.parseInt(q[2]);t+=10) ticks(10); break; }
    case "eq": { int v=sc(q[2]); chk(q[1],v==Integer.parseInt(q[3]),""+v); break; }
    case "ge": { int v=sc(q[2]); chk(q[1],v>=Integer.parseInt(q[3]),""+v); break; }
    case "n0": N0.put(q[1],n(M.get(q[1]))); break;
    case "dn": { int v=n(M.get(q[2]))-N0.get(q[2]); chk(q[1],v==Integer.parseInt(q[3]),""+v); break; }
    case "mark": { int i=Integer.parseInt(q[1]); for(int t=0;t<60&&(sc("#on"+i)!=1||cnt(i)==0);t++) ticks(10); ticks(25); CNT.put(i,cnt(i)); OUT.add("   "+i+" 몸 "+cnt(i)+"개"); break; }
    case "count": { int i=Integer.parseInt(q[2]); chk(q[1],cnt(i)==CNT.get(i),cnt(i)+"/"+CNT.get(i)); break; }
    case "once": { int i=Integer.parseInt(q[2]); for(int t=0;t<60&&(sc("#on"+i)!=1||cnt(i)==0);t++) ticks(10); ticks(45); chk(q[1],cnt(i)==CNT.get(i),cnt(i)+"/"+CNT.get(i)); break; }
    case "none": { int i=Integer.parseInt(q[2]); chk(q[1],cnt(i)==0,""+cnt(i)); break; }
    case "ents": { int[] c={0}; run(()->{ for(Entity e:S.overworld().getAllEntities()) if(e.entityTags().contains("bt_hide")&&!e.isRemoved()) c[0]++; }); chk("끝난 뒤 남은 몸 없음",c[0]==0,""+c[0]); break; }
    case "hit": hit(M.get(q[1]),Integer.parseInt(q[2]),Integer.parseInt(q[3]),null); break;
    case "sneak": { ServerPlayer p=M.get(q[1]); boolean b=q[2].equals("1"); run(()->{ p.getAbilities().flying=false; p.connection.handlePlayerInput(new ServerboundPlayerInputPacket(new net.minecraft.world.entity.player.Input(false,false,false,false,false,b,false))); p.doTick(); if(p.isCrouching()!=b) OUT.add("참고: 자세 "+p.getPose()); }); ticks(2); break; }
    case "chase": { int i=Integer.parseInt(q[2]); for(int r=0;r<Integer.parseInt(q[3]);r++){ double[] e=pos("bt_hide_r"+i); ServerPlayer p=M.get(q[1]); run(()->goP(p,e[0]+1.2,e[1]+1,e[2])); ticks(3); OUT.add("   따라감 k="+sc("#k"+i)); ticks(20); } break; }
    case "golf": { int i=Integer.parseInt(q[2]); ServerPlayer p=M.get(q[1]); double hx=D(q[3]),hz=D(q[4]),y=D(q[5]); if(q[6].equals("1")){ double[] e0=pos("bt_hide_o"+i); hit(p,i,1,Float.parseFloat(q[7])); ticks(60); double[] e=pos("bt_hide_o"+i); chk(i+" 도토리: 밭 밖으로 구르면 처음 자리로",Math.abs(e[0]-e0[0])<.1&&Math.abs(e[2]-e0[2])<.1&&sc("#s"+i)==0,e[0]+","+e[2]); break; }
      int r=0; for(;r<8&&sc("#s"+i)==0;r++){ double[] e=pos("bt_hide_o"+i); float yaw=(float)Math.toDegrees(Math.atan2(-(hx-e[0]),hz-e[2])); hit(p,i,1,yaw); for(int w=0;w<9;w++){ ticks(5); } double[] g=pos("bt_hide_o"+i); OUT.add(String.format("   도토리 %d번째: %.1f,%.1f → %.1f,%.1f",r+1,e[0],e[2],g[0],g[2])); } chk(i+" 도토리: 구멍에 들어감",r<=4&&sc("#s"+i)==1,r+"번"); break; }
    case "tiles": { int i=Integer.parseInt(q[2]); String t=PT.get(sc("#r"+i)); ServerPlayer p=M.get(q[1]); if(q[3].equals("1")){ int f=t.indexOf('0'); hit(p,i,f+1,null); for(int j=0;j<9;j++) if(t.charAt(j)=='1') hit(p,i,j+1,null); } else hit(p,i,t.indexOf('0')+1,null); break; }
   } }catch(Throwable t){ OUT.add("틀림 (시험 오류) "+l+" "+t); } }
   OUT.add("   이어 누르기 사이 가장 긴 틱 "+MAXG); OUT.add("끝"); }catch(Throwable t){ java.io.StringWriter w=new java.io.StringWriter(); t.printStackTrace(new java.io.PrintWriter(w)); OUT.add("오류 "+w); }
  Files.write(Path.of(a[1]),OUT); S.halt(false); Runtime.getRuntime().halt(0); }
 static ServerPlayer P2(){ return S.getPlayerList().getPlayerByName("dd"); }
 static String nbt(String t){ Entity e=find(t); if(e==null) return ""; try{ return net.minecraft.advancements.predicates.NbtPredicate.getEntityTagToCompare(e).toString(); }catch(Throwable x){ return "X"+x; } }
 static double D(String s){ return Double.parseDouble(s); }
 static void chk(String s,boolean b,String v){ OUT.add((b?"맞음 ":"틀림 ")+s+(b?"":" ["+v+"]")); }
 static int sc(String k) throws Exception { int[] r={-999}; run(()->{ var sb=S.getScoreboard(); var o=sb.getObjective("bt_hide"); var s=sb.getPlayerScoreInfo(net.minecraft.world.scores.ScoreHolder.forNameOnly(k),o); r[0]=s==null?-999:s.value(); }); return r[0]; }
 static int n(ServerPlayer p) throws Exception { int[] r={0}; run(()->{ var sb=S.getScoreboard(); var o=sb.getObjective("bt_hide_n"); var s=sb.getPlayerScoreInfo(p,o); r[0]=s==null?0:s.value(); }); return r[0]; }
 static int ps(ServerPlayer p,String k) throws Exception { int[] r={-999}; run(()->{ var sb=S.getScoreboard(); var s=sb.getPlayerScoreInfo(p,sb.getObjective(k)); r[0]=s==null?-999:s.value(); }); return r[0]; }
 static int cnt(int i) throws Exception { int[] c={0}; run(()->{ for(Entity e:S.overworld().getAllEntities()) if(e.entityTags().contains("bt_hide_"+i)&&!e.isRemoved()) c[0]++; }); return c[0]; }
 static double[] pos(String t) throws Exception { double[] r=new double[3]; run(()->{ Entity e=find(t); if(e!=null){ r[0]=e.getX(); r[1]=e.getY(); r[2]=e.getZ(); } }); return r; }
 static void hit(ServerPlayer p,int i,int j,Float yaw) throws Exception { boolean[] ok={false}; LAST=null; run(()->{ var sb=S.getScoreboard(); var oj=sb.getObjective("bt_hide_j"); for(Entity e:S.overworld().getAllEntities()) if(e instanceof Interaction&&e.entityTags().contains("bt_hide_"+i)&&!e.isRemoved()&&!ok[0]){ var s=sb.getPlayerScoreInfo(e,oj); if(s==null||s.value()!=j) continue; ok[0]=true; LAST=e; } if(ok[0]){ Entity e=LAST; Vec3 v=e.position(); goP(p,v.x+(j==0?1.3:0),v.y+(j==0?.2:.9),v.z+(j==0?.8:1.4)); if(yaw!=null) p.setYRot(yaw); if(p==P2()&&j==0) p.attack(e); else p.connection.handleInteract(new ServerboundInteractPacket(e.getId(),InteractionHand.MAIN_HAND,new Vec3(0,1,0),false)); } T0=S.getTickCount(); }); if(!ok[0]) OUT.add("   누를 것이 없음 "+i+"/"+j); if(p!=P2()) run(()->S.tickRateManager().setTickRate(40)); for(int r=0;r<3&&p!=P2();r++){ until(4+GAP); run(()->{ int g=S.getTickCount()-T0; T0=S.getTickCount(); MAXG=Math.max(MAXG,g); if(LAST!=null&&!LAST.isRemoved()) p.connection.handleInteract(new ServerboundInteractPacket(LAST.getId(),InteractionHand.MAIN_HAND,new Vec3(0,1,0),false)); }); } run(()->S.tickRateManager().setTickRate(100)); ticks(13); }
 static int RR; static Entity LAST; static int T0,MAXG,GAP=Integer.getInteger("gap",0); static void until(int n) throws Exception { int[] c={0}; do{ Thread.sleep(2); run(()->c[0]=S.getTickCount()); }while(c[0]-T0<n); }
}
'''
(B/'src').mkdir(); (B/'src/곰시험.java').write_text(h+'\n'+m+body,encoding='utf8'); r=subprocess.run([J+r'\javac.exe','-encoding','UTF-8','-cp',CP,'-d',str(B/'src'),str(B/'src/곰시험.java')],capture_output=True,text=True,encoding='utf8',errors='replace'); r.returncode and sys.exit(r.stderr[-3000:])
(B/'eula.txt').write_text('eula=true\n'); (B/'server.properties').write_text(f'level-name=w\nonline-mode=false\nserver-ip=127.0.0.1\nserver-port={25650+part}\npause-when-empty-seconds=-1\nview-distance=5\nsimulation-distance=5\nspawn-protection=0\n')
p=subprocess.Popen([J+r'\java.exe','-Xmx2200M','-Dgap='+os.environ.get('BT_GAP','0'),'--add-opens','java.base/java.lang=ALL-UNNAMED','-Dstdout.encoding=UTF-8','-Dfile.encoding=UTF-8','-cp',str(B/'src')+';'+CP,'곰시험','x','결과.txt','--nogui'],cwd=B,stdin=subprocess.PIPE,stdout=open(B/'out.log','w',encoding='utf8'),stderr=subprocess.STDOUT); t0=time.time()
try: p.wait(240)
except subprocess.TimeoutExpired: p.kill(); print('시간 넘김')
R=(B/'결과.txt').read_text(encoding='utf8').split('\n') if (B/'결과.txt').exists() else ['결과 없음']; print(f'[{part}] 자리',only,'맞음',sum(l.startswith('맞음') for l in R),'틀림',sum(l.startswith('틀림') for l in R),R[-2:],round(time.time()-t0),'초'); print('\n'.join(l for l in R if not l.startswith('맞음')))
log=(B/'out.log').read_text(encoding='utf8',errors='replace').splitlines(); print([l[:400] for l in log if re.search('ERROR|Exception|Failed to load|Unknown|Incorrect|Couldn',l)][:8])
