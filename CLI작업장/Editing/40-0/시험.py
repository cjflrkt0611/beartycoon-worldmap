"""빈 평지 서버에서 가짜 사람 둘이 네 가지 방법을 직접 해 봄. python 시험.py <새 폴더> (37-1에서)"""
import sys,os,glob,pathlib,subprocess,re,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from 시제품 import 만들기
B=pathlib.Path(sys.argv[1]).resolve(); (B/'w').mkdir(parents=True); 만들기(B/'w/datapacks/bt_hide',8,-60,8); J=glob.glob(os.path.expandvars(r'%LOCALAPPDATA%\Packages\Microsoft.4297127D64EC6_*\LocalCache\Local\runtime\java-runtime-epsilon\windows-x64\java-runtime-epsilon\bin'))[0]; SRC=pathlib.Path('../09-4b/srv').resolve(); CP=(SRC/'cp.txt').read_text().strip()
L=open('말풍선시험.java',encoding='utf8').read().split('\n'); i=next(k for k,l in enumerate(L) if 'static ServerPlayer join' in l); h='\n'.join(L[:i+1]).replace('public class 말풍선시험','public class 숨은시험'); m='\n'.join(l for l in L[27:31]).split('  while(!S.isReady())')[0] if 0 else '\n'.join(L[next(k for k,l in enumerate(L) if 'public static void main' in l):][:5])
body=r'''
  try{ ServerPlayer A=join("aa"),D=join("dd"); P=A; ticks(40);
   // 1 톡
   at(A,8.5,10); at(D,8.5,6); ticks(60); chk("1 톡: 처음 누름 +1",hit(A,1,null)&&n(A)==1&&n(D)==0); hit(A,1,null); chk("1 톡: 또 눌러도 그대로",n(A)==1); hit(D,1,null); chk("1 톡: 다른 사람도 따로 찾음",n(D)==1&&n(A)==1);
   // 2 살금
   at(A,32.5,20); at(D,8.5,20); ticks(40); near(A,32.5,11); ticks(5); hit(A,2,null); chk("2 살금: 서서 가면 숨고 안 세어짐",n(A)==1); near(A,32.5,22); ticks(130); sneak(A,true); near(A,32.5,11); ticks(5); hit(A,2,null); chk("2 살금: 웅크리고 가면 만남",n(A)==2); sneak(A,false); at(D,31.5,18); sneak(D,true); near(D,31.5,11); ticks(5); hit(D,2,null); chk("2 살금: 이미 찾은 사람이 서 있어도 다음 사람이 만남",n(D)==2); sneak(D,false);
   // 3 졸졸
   at(D,56.5,12); at(A,56.5,14); ticks(40); hit(D,3,null); chk("3 졸졸: 누르기만 하면 안 세어짐",n(D)==2); hit(A,3,null); chk("3 졸졸: 노는 중엔 다른 사람 못 끼어듦",n(A)==2); near(D,56.5,30); ticks(230); double[] q=pos(3); chk("3 졸졸: 안 따라가면 제자리로 돌아옴",Math.abs(q[0]-56.5)<.1&&n(D)==2);
   hit(A,3,null); for(int r=0;r<3;r++){ q=pos(3); near(A,q[0]+1,q[2]); ticks(6); } chk("3 졸졸: 끝까지 따라가면 만남",n(A)==3); ticks(5); q=pos(3); chk("3 졸졸: 다음 사람을 위해 제자리로",Math.abs(q[0]-56.5)<.1);
   hit(A,3,null); q=pos(3); chk("3 졸졸: 이미 찾은 사람은 인사만, 자리를 안 막음",Math.abs(q[0]-56.5)<.1&&n(A)==3); ServerPlayer G=join("gg"); near(G,56.5,14); hit(G,3,null); run(()->S.getPlayerList().remove(G)); ticks(10); ServerPlayer G2=join("gg"); near(G2,56.5,16); ticks(10); q=pos(3); double q0=q[0]; hit(D,3,null); double[] q1=pos(3); chk("3 졸졸: 놀다 끊고 다시 와도 안 잠김",Math.abs(q0-56.5)<.1&&Math.abs(q1[0]-56.5)>1); near(D,56.5,30); ticks(230);
   // 4 하나만
   at(A,84.5,12); near(D,84.5,16); ticks(40); boolean w=false; for(int r=0;r<3;r++){ hit(A,4,"아님"); w|=n(A)!=3; } chk("4 하나만: 틀리면 안 세어짐",!w); hit(A,4,"진짜"); chk("4 하나만: 틀린 직후에는 쉼",n(A)==3); ticks(70); hit(A,4,"진짜"); chk("4 하나만: 맞히면 만남",n(A)==4);
   // 나갔다 다시 들어옴
   run(()->S.getPlayerList().remove(A)); ticks(10); ServerPlayer A2=join("aa"); ticks(20); chk("나갔다 와도 수가 남음",n(A2)==4); near(A2,8.5,10); ticks(60); hit(A2,1,null); chk("나갔다 와서 눌러도 두 번 안 세어짐",n(A2)==4); near(D,300,300); near(G2,304,300); near(A2,300,304); ticks(60); int[] c={0}; run(()->{ for(Entity e:S.overworld().getAllEntities()) if(e.entityTags().contains("bt_hide")&&!e.isRemoved()) c[0]++; }); chk("아무도 없으면 몸이 치워짐("+c[0]+")",c[0]==0);
   OUT.add("끝"); }catch(Throwable t){ java.io.StringWriter w=new java.io.StringWriter(); t.printStackTrace(new java.io.PrintWriter(w)); OUT.add("오류 "+w); }
  Files.write(Path.of(a[1]),OUT); S.halt(false); Runtime.getRuntime().halt(0); }
 static void chk(String s,boolean b){ OUT.add((b?"맞음 ":"틀림 ")+s); }
 static void near(ServerPlayer p,double x,double z) throws Exception { run(()->goP(p,x,-60,z)); ticks(4); }
 static void at(ServerPlayer p,double x,double z) throws Exception { near(p,x,z); }
 static void sneak(ServerPlayer p,boolean b) throws Exception { run(()->{ p.getAbilities().flying=false; p.connection.handlePlayerInput(new ServerboundPlayerInputPacket(new net.minecraft.world.entity.player.Input(false,false,false,false,false,b,false))); p.doTick(); if(p.isCrouching()!=b) OUT.add("참고: 자세가 안 바뀜 "+p.getPose()); }); ticks(3); }
 static int n(ServerPlayer p) throws Exception { int[] r={0}; run(()->{ var sb=S.getScoreboard(); var o=sb.getObjective("bt_hide_n"); var s=sb.getPlayerScoreInfo(p,o); r[0]=s==null?0:s.value(); }); return r[0]; }
 static double[] pos(int i) throws Exception { double[] r=new double[3]; run(()->{ for(Entity e:S.overworld().getAllEntities()) if(e instanceof Interaction&&e.entityTags().contains("bt_hide_"+i)&&!e.isRemoved()){ r[0]=e.getX(); r[1]=e.getY(); r[2]=e.getZ(); } }); return r; }
 static boolean hit(ServerPlayer p,int i,String w) throws Exception { boolean[] ok={false}; run(()->{ for(Entity e:S.overworld().getAllEntities()) if(e instanceof Interaction&&e.entityTags().contains("bt_hide_"+i)&&!e.isRemoved()&&!ok[0]&&(w==null||e.entityTags().contains("bt_hide_real")==w.equals("진짜"))){ Vec3 v=e.position(); if(i!=2) goP(p,v.x+(i==3?0:.3),v.y,v.z+(i==3?3:1.6)); p.connection.handleInteract(new ServerboundInteractPacket(e.getId(),InteractionHand.MAIN_HAND,new Vec3(0,1,0),false)); ok[0]=true; } }); ticks(3); return ok[0]; }
}
'''
(B/'src').mkdir(); (B/'src/숨은시험.java').write_text(h+'\n'+m+body,encoding='utf8'); r=subprocess.run([J+r'\javac.exe','-encoding','UTF-8','-cp',CP,'-d',str(B/'src'),str(B/'src/숨은시험.java')],capture_output=True,text=True,encoding='utf8',errors='replace'); r.returncode and sys.exit(r.stderr[-3000:])
(B/'eula.txt').write_text('eula=true\n'); (B/'server.properties').write_text('level-name=w\nlevel-type=minecraft\\:flat\ngenerate-structures=false\nspawn-monsters=false\nonline-mode=false\nserver-ip=127.0.0.1\nserver-port=25640\npause-when-empty-seconds=-1\nview-distance=5\nsimulation-distance=5\nspawn-protection=0\n')
p=subprocess.Popen([J+r'\java.exe','-Xmx1500M','--add-opens','java.base/java.lang=ALL-UNNAMED','-Dstdout.encoding=UTF-8','-Dfile.encoding=UTF-8','-cp',str(B/'src')+';'+CP,'숨은시험','x','결과.txt','--nogui'],cwd=B,stdin=subprocess.PIPE,stdout=open(B/'out.log','w',encoding='utf8'),stderr=subprocess.STDOUT)
try: p.wait(150)
except subprocess.TimeoutExpired: p.kill(); print('시간 넘김')
print((B/'결과.txt').read_text(encoding='utf8') if (B/'결과.txt').exists() else '결과 없음'); log=(B/'out.log').read_text(encoding='utf8',errors='replace').splitlines(); print([l[:300] for l in log if re.search('ERROR|Exception|Failed to load|Unknown|Incorrect',l)][:8])
