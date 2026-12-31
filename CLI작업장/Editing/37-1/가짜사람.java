import java.util.*; import java.nio.file.*; import java.lang.reflect.*; import net.minecraft.server.*; import net.minecraft.server.level.*; import net.minecraft.server.network.*; import net.minecraft.network.*; import net.minecraft.network.protocol.*; import net.minecraft.network.protocol.common.*; import net.minecraft.network.protocol.game.*; import net.minecraft.network.chat.*; import net.minecraft.server.dialog.*; import net.minecraft.server.dialog.body.*; import net.minecraft.world.entity.*; import net.minecraft.world.*; import net.minecraft.world.phys.*; import com.mojang.authlib.GameProfile; import io.netty.channel.embedded.EmbeddedChannel; import io.netty.channel.ChannelFutureListener;
// 37-13 빈 서버에 가짜 사람을 넣어 NPC를 진짜로 눌러 봄. 뜬 대화창의 글과 단추를 읽고 단추를 눌러 끝까지 따라감. java 가짜사람 <할 일 파일> <결과 파일> (서버 인자…)
// 할 일 한 줄: 번호 \t id \t x \t y \t z
public class 가짜사람 {
 static final Set<String> GIFT=Set.of("4","171","198","206","225"); static MinecraftServer S; static ServerPlayer P; static final List<Object> IN=Collections.synchronizedList(new ArrayList<>()); static final List<String> OUT=new ArrayList<>(); static volatile int TP=-1;
 // 진짜 클라이언트가 하는 답: 순간이동 받음 + 둘레 땅 다시 부르기
 static void go(double x,double y,double z){ P.teleportTo(x,y,z); ack(); }
 static void ack(){ if(TP>=0){ int i=TP; TP=-1; P.connection.handleAcceptTeleportPacket(new ServerboundAcceptTeleportationPacket(i)); } P.level().getChunkSource().move(P); }
 static class C extends Connection { C(){super(PacketFlow.SERVERBOUND);} void t(Packet<?> p){ if(p instanceof ClientboundPlayerPositionPacket q) TP=q.id(); if(p instanceof ClientboundShowDialogPacket d) IN.add(d.dialog().value()); if(p instanceof ClientboundClearDialogPacket) IN.add("닫힘"); if(p instanceof ClientboundBundlePacket b) for(var q:b.subPackets()) t(q); }
  @Override public void send(Packet<?> p){t(p);} @Override public void send(Packet<?> p,ChannelFutureListener l){t(p);} @Override public void send(Packet<?> p,ChannelFutureListener l,boolean f){t(p);} @Override public void tick(){} @Override public boolean isConnected(){return true;} }
 static void run(Runnable r) throws Exception { S.submit(r).get(); }
 static void ticks(int n) throws Exception { int[] t={0}; run(()->t[0]=S.getTickCount()); int[] c={0}; do{Thread.sleep(8); run(()->c[0]=S.getTickCount());}while(c[0]-t[0]<n); }
 record Pg(String text,List<Integer> go){}
 static Pg read(Dialog d){ StringBuilder b=new StringBuilder(); LinkedHashSet<Integer> g=new LinkedHashSet<>(); for(DialogBody q:d.common().body()) if(q instanceof PlainMessage m) m.contents().visit((st,s)->{ var ce=st.getClickEvent(); String f=String.valueOf(st.getFont()); if(ce instanceof ClickEvent.RunCommand rc) g.add(Integer.parseInt(rc.command().replace("trigger bt_npc_p set ",""))); else if(f.matches(".*bt_ui:[tb]\\d.*")) b.append(s).append('/'); return Optional.<Object>empty(); },Style.EMPTY); return new Pg(b.toString(),new ArrayList<>(g)); }
 static void cmd(String c) throws Exception { run(()->S.getCommands().performPrefixedCommand(P.createCommandSourceStack(),c)); }
 static Object last(){ synchronized(IN){ return IN.isEmpty()?null:IN.get(IN.size()-1);} }
 static String tags() throws Exception { String[] o={""}; run(()->o[0]=new TreeSet<>(P.entityTags()).toString()); return o[0]; }
 static int items() throws Exception { int[] o={0}; run(()->{ for(int i=0;i<P.getInventory().getContainerSize();i++) o[0]+=P.getInventory().getItem(i).getCount(); }); return o[0]; }
 static boolean click(String id) throws Exception { boolean[] ok={false}; run(()->{ var L=P.level(); for(Entity e:L.getAllEntities()) if(e instanceof Interaction && e.entityTags().contains("bt_npc_c_"+id)&&!e.isRemoved()){ Vec3 v=e.position(); go(v.x+1.2,v.y+.1,v.z+1.2); P.connection.handleInteract(new ServerboundInteractPacket(e.getId(),InteractionHand.MAIN_HAND,new Vec3(0,1,0),false)); ok[0]=true; break; } }); return ok[0]; }
 public static void main(String[] a) throws Exception {
  new Thread(()->{ try{ Main.main(Arrays.copyOfRange(a,2,a.length)); }catch(Throwable t){t.printStackTrace();} }).start();
  Class<?> k=Class.forName("java.lang.ApplicationShutdownHooks"); Field hf=k.getDeclaredField("hooks"); hf.setAccessible(true);
  while(S==null){ Thread.sleep(300); Map<Thread,Thread> m=(Map<Thread,Thread>)hf.get(null); if(m!=null) for(Thread t:new ArrayList<>(m.keySet())) for(Field f:t.getClass().getDeclaredFields()) if(MinecraftServer.class.isAssignableFrom(f.getType())){ f.setAccessible(true); S=(MinecraftServer)f.get(t);} }
  while(!S.isReady()) Thread.sleep(200);
  try{ GameProfile gp=new GameProfile(UUID.nameUUIDFromBytes("시험".getBytes()),"tester"); C c=new C(); new EmbeddedChannel(c);
  run(()->{ var ck=CommonListenerCookie.createInitial(gp,false); P=new ServerPlayer(S,S.overworld(),gp,ck.clientInformation()); S.getPlayerList().placeNewPlayer(c,P,ck); P.setGameMode(net.minecraft.world.level.GameType.CREATIVE); P.getAbilities().flying=true; P.connection.handleAcceptPlayerLoad(new ServerboundPlayerLoadedPacket()); ack(); S.getCommands().performPrefixedCommand(S.createCommandSourceStack(),"tick rate 60"); });   // 기다림은 모두 틱으로 세므로 빨리 돌려도 같은 시험
  for(String l:Files.readAllLines(Path.of(a[0]))){ String[] q=l.split("\t"); String id=q[1]; double x=Double.parseDouble(q[2]),y=Double.parseDouble(q[3]),z=Double.parseDouble(q[4]); String R=q[0]+"\t"+id+"\t";
   run(()->go(x+1.2,y+.1,z+1.2)); int it0=items(); boolean ok=false; for(int i=0;i<40&&!ok;i++){ ticks(10); IN.clear(); ok=click(id); }
   if(!ok){ OUT.add(R+"없음"); continue; } ticks(4);
   for(int round=0;round<3;round++){   // 처음 / 다시(또는 조건 대사) / 그다음
    int it=round==0?it0:items(); if(round>0){ IN.clear(); click(id); ticks(4); } Set<Integer> seen=new HashSet<>(); int n0=IN.size(); Object d=last(); if(!(d instanceof Dialog)){ OUT.add(R+round+"\t안 뜸 "+d); break; }
    Deque<Integer> todo=new ArrayDeque<>(); Pg p=read((Dialog)d); OUT.add(R+round+"\t뜬 수 "+n0+"\t"+p.text+"\t"+p.go);
    for(int g:p.go) if(g!=1) todo.add(g);
    while(!todo.isEmpty()){ int g=todo.poll(); if(!seen.add(g)) continue; IN.clear(); cmd("trigger bt_npc_p set "+g); ticks(5); d=last(); if(!(d instanceof Dialog)){ OUT.add(R+round+"\t다음 안 뜸 "+g+" "+d); continue; } Pg w=read((Dialog)d); OUT.add(R+round+"\t쪽"+g+"\t"+w.text+"\t"+w.go); for(int h:w.go) if(h!=1&&!seen.contains(h)) todo.add(h); }
    if(round==0&&Integer.parseInt(q[0])%8==0){ IN.clear(); ticks(110); OUT.add(R+"가만히 5초 동안 바뀐 수\t"+IN.size()); }
    IN.clear(); cmd("trigger bt_npc_p set 1"); ticks(5); OUT.add(R+round+"\t닫기 "+last()+"\t받은 것 "+(items()-it)); }
   OUT.add(R+"기억\t"+tags());
   if(Integer.parseInt(q[0])%20==0){ run(()->go(x+30,y+20,z)); IN.clear(); cmd("trigger bt_npc_p set 2"); ticks(5); OUT.add(R+"멀리서 손으로 침\t"+last()); }
   // 창을 연 채 스무 칸 물러나 누름 → 닫혀야 함. 선물 쪽을 번호로 되풀이 → 더 받으면 안 됨
   if(Integer.parseInt(q[0])%20==0||GIFT.contains(q[0])){ run(()->go(x+1.2,y+.1,z+1.2)); ticks(60); IN.clear(); click(id); ticks(4); int b=items(); for(int g=2;g<=600;g++) if(GIFT.contains(q[0])){ int h=g; run(()->S.getCommands().performPrefixedCommand(S.createCommandSourceStack(),"scoreboard players set tester bt_npc_p "+h)); ticks(3); } OUT.add(R+"번호 모두 쳐 봄 더 받은 것\t"+(items()-b)); click(id); ticks(4); run(()->go(x+12,y+16,z)); IN.clear(); cmd("trigger bt_npc_p set 2"); ticks(5); OUT.add(R+"연 채 물러나 누름\t"+last()); }
  } OUT.add("끝"); }catch(Throwable t){ java.io.StringWriter w=new java.io.StringWriter(); t.printStackTrace(new java.io.PrintWriter(w)); OUT.add("오류 "+w); }
  Files.write(Path.of(a[1]),OUT); S.halt(false); Runtime.getRuntime().halt(0); } }
