import java.util.*; import java.nio.file.*; import java.lang.reflect.*; import net.minecraft.server.*; import net.minecraft.server.level.*; import net.minecraft.server.network.*; import net.minecraft.network.*; import net.minecraft.network.protocol.*; import net.minecraft.network.protocol.common.*; import net.minecraft.network.protocol.game.*; import net.minecraft.network.chat.*; import net.minecraft.server.dialog.*; import net.minecraft.server.dialog.body.*; import net.minecraft.world.entity.*; import net.minecraft.world.*; import net.minecraft.world.phys.*; import com.mojang.authlib.GameProfile; import io.netty.channel.embedded.EmbeddedChannel; import io.netty.channel.ChannelFutureListener;
// 38-0 말풍선판. 빈 서버에 가짜 사람을 넣어 NPC를 진짜로 눌러 봄. 뜬 대화창의 글과 단추를 읽고 단추를 눌러 끝까지 따라감. java 가짜사람 <할 일 파일> <결과 파일> (서버 인자…)
// 할 일 한 줄: 번호 \t id \t x \t y \t z
public class 말풍선시험 {
 static final Set<String> GIFT=Set.of("4","171","198","206","225"); static MinecraftServer S; static ServerPlayer P; static final List<ServerPlayer> PS=new ArrayList<>(); static final Map<ServerPlayer,int[]> TPS=new HashMap<>(); static final List<Object> IN=Collections.synchronizedList(new ArrayList<>()); static final List<String> OUT=new ArrayList<>(); static volatile int TP=-1;
 // 진짜 클라이언트가 하는 답: 순간이동 받음 + 둘레 땅 다시 부르기
 static void go(double x,double y,double z){ goP(P,x,y,z); }
 static void goP(ServerPlayer p,double x,double y,double z){ p.teleportTo(x,y,z); ackP(p); }
 static void ackP(ServerPlayer p){ int[] t=TPS.get(p); if(t[0]>=0){ int i=t[0]; t[0]=-1; p.connection.handleAcceptTeleportPacket(new ServerboundAcceptTeleportationPacket(i)); } p.level().getChunkSource().move(p); }
 static final long[] PK={0,0,0,0}; // 가는 것: 모두, NPC 모양 바꿈 수, 그 크기(바이트), 움직임·고개
 static void size(Packet<?> p){ PK[0]++; if(p instanceof ClientboundSetEntityDataPacket q){ PK[1]++; var b=new RegistryFriendlyByteBuf(io.netty.buffer.Unpooled.buffer(),S.registryAccess()); ClientboundSetEntityDataPacket.STREAM_CODEC.encode(b,q); PK[2]+=b.readableBytes()+3; b.release(); } else if(p instanceof ClientboundMoveEntityPacket||p instanceof ClientboundRotateHeadPacket||p instanceof ClientboundEntityPositionSyncPacket||p instanceof ClientboundTeleportEntityPacket) PK[3]++; }
 static class C extends Connection { int[] tp={-1}; C(){super(PacketFlow.SERVERBOUND);} void t(Packet<?> p){ if(p instanceof ClientboundPlayerPositionPacket q) tp[0]=q.id(); if(p instanceof ClientboundShowDialogPacket d) IN.add(d.dialog().value()); if(p instanceof ClientboundClearDialogPacket) IN.add("닫힘"); if(p instanceof ClientboundBundlePacket b) for(var q:b.subPackets()) t(q); else if(COUNT) size(p); }
  @Override public void send(Packet<?> p){t(p);} @Override public void send(Packet<?> p,ChannelFutureListener l){t(p);} @Override public void send(Packet<?> p,ChannelFutureListener l,boolean f){t(p);} @Override public void tick(){} @Override public boolean isConnected(){return true;} }
 static void run(Runnable r) throws Exception { S.submit(r).get(); }
 static void ticks(int n) throws Exception { int[] t={0}; run(()->t[0]=S.getTickCount()); int[] c={0}; do{Thread.sleep(8); run(()->c[0]=S.getTickCount());}while(c[0]-t[0]<n); }
 static void cmd(String c) throws Exception { run(()->S.getCommands().performPrefixedCommand(P.createCommandSourceStack(),c)); }
 static String tags() throws Exception { String[] o={""}; run(()->o[0]=new TreeSet<>(P.entityTags()).toString()); return o[0]; }
 static int items() throws Exception { int[] o={0}; run(()->{ for(int i=0;i<P.getInventory().getContainerSize();i++) o[0]+=P.getInventory().getItem(i).getCount(); }); return o[0]; }

 static volatile boolean COUNT=false;
 static ServerPlayer join(String n) throws Exception { GameProfile gp=new GameProfile(UUID.nameUUIDFromBytes(n.getBytes()),n); C c=new C(); new EmbeddedChannel(c); ServerPlayer[] r={null}; run(()->{ var ck=CommonListenerCookie.createInitial(gp,false); ServerPlayer p=new ServerPlayer(S,S.overworld(),gp,ck.clientInformation()); TPS.put(p,c.tp); S.getPlayerList().placeNewPlayer(c,p,ck); p.setGameMode(net.minecraft.world.level.GameType.CREATIVE); p.getAbilities().flying=true; p.connection.handleAcceptPlayerLoad(new ServerboundPlayerLoadedPacket()); ackP(p); r[0]=p; }); PS.add(r[0]); return r[0]; }
 static Entity find(String tag){ for(Entity e:S.overworld().getAllEntities()) if(e.entityTags().contains(tag)&&!e.isRemoved()) return e; return null; }
 static String bub(String id) throws Exception { String[] o={null}; run(()->{ Entity e=find("bt_npc_s_"+id); if(e instanceof Display.TextDisplay t) o[0]=((net.minecraft.network.chat.Component)t.getEntityData().get(TXT)).getString(); }); return o[0]; }
 static net.minecraft.network.syncher.EntityDataAccessor TXT;
 static boolean clickP(ServerPlayer p,String id) throws Exception { boolean[] ok={false}; run(()->{ Entity e=find("bt_npc_c_"+id); if(e instanceof Interaction){ Vec3 v=e.position(); goP(p,v.x+1.2,v.y+.1,v.z+1.2); p.connection.handleInteract(new ServerboundInteractPacket(e.getId(),InteractionHand.MAIN_HAND,new Vec3(0,1,0),false)); ok[0]=true; } }); return ok[0]; }
 static double[] mspt(int n) throws Exception { ticks(60); long[] L=new long[n]; int[] k={0}; double[] r=new double[3]; int left=n; while(left>0){ ticks(100); run(()->{ long[] t=S.getTickTimesNanos(); for(int i=0;i<100&&k[0]<n;i++) L[k[0]++]=t[i]; }); left=n-k[0]; } Arrays.sort(L); double s=0; for(long q:L) s+=q; r[0]=s/n/1e6; r[1]=L[n/2]/1e6; r[2]=L[n*95/100]/1e6; return r; }
 public static void main(String[] a) throws Exception {
  new Thread(()->{ try{ Main.main(Arrays.copyOfRange(a,2,a.length)); }catch(Throwable t){t.printStackTrace();} }).start();
  Class<?> k=Class.forName("java.lang.ApplicationShutdownHooks"); Field hf=k.getDeclaredField("hooks"); hf.setAccessible(true);
  while(S==null){ Thread.sleep(300); Map<Thread,Thread> m=(Map<Thread,Thread>)hf.get(null); if(m!=null) for(Thread t:new ArrayList<>(m.keySet())) for(Field f:t.getClass().getDeclaredFields()) if(MinecraftServer.class.isAssignableFrom(f.getType())){ f.setAccessible(true); S=(MinecraftServer)f.get(t);} }
  while(!S.isReady()) Thread.sleep(200);
  try{ Field tf=Display.TextDisplay.class.getDeclaredField("DATA_TEXT_ID"); tf.setAccessible(true); TXT=(net.minecraft.network.syncher.EntityDataAccessor)tf.get(null); List<String> W=Files.readAllLines(Path.of(a[0]));
  if(W.get(0).startsWith("부하")) load(W); else {
  P=join("tester"); ServerPlayer P2=join("tester2"); run(()->S.getCommands().performPrefixedCommand(S.createCommandSourceStack(),"tick rate 60"));
  for(String l:W){ String[] q=l.split("\t"); String id=q[1]; double x=Double.parseDouble(q[2]),y=Double.parseDouble(q[3]),z=Double.parseDouble(q[4]); int n=Integer.parseInt(q[0]); String R=n+"\t"+id+"\t"; int it=items();
   run(()->{ go(x+1.2,y+.1,z+1.2); goP(P2,x-1.2,y+.1,z-1.2); }); boolean ok=false; for(int i=0;i<40&&!ok;i++){ ticks(10); ok=clickP(P,id); } if(!ok){ OUT.add(R+"없음"); continue; }
   boolean deep=n%6==0;
   for(int c=0;c<(q[5].equals("1")?16:9);c++){ if(c>0){ ticks(8); clickP(P,id); } ticks(2); String b=bub(id); OUT.add(R+"마디\t"+b);
    if(c==0&&deep){ ticks(120); OUT.add(R+"가만히\t"+b.equals(bub(id))); IN.clear(); clickP(P2,id); ticks(2); OUT.add(R+"다른 사람이 누름\t"+b.equals(bub(id)));
     if(b.endsWith("▼")){ ticks(8); for(int h=0;h<20;h++){ clickP(P,id); ticks(4); } String b2=bub(id); clickP(P,id); ticks(2); OUT.add(R+"누르고 있기\t"+(!b2.equals(b)&&b2.equals(bub(id)))); OUT.add(R+"마디\t"+b2); } } }
   if(deep){ boolean w=false; for(int h=0;h<3&&!w;h++){ ticks(8); clickP(P,id); ticks(3); boolean[] o={false}; run(()->o[0]=P.entityTags().contains("bt_npc_w"+n)); w=o[0]&&!String.valueOf(bub(id)).isEmpty(); } String b=bub(id); run(()->go(x+30,y+5,z)); ticks(8); String e=bub(id); OUT.add(R+"멀어짐\t"+(!b.isEmpty()&&!e.equals(b))); }
   OUT.add(R+"받은 것\t"+(items()-it)); }
  } OUT.add("끝"); }catch(Throwable t){ java.io.StringWriter w=new java.io.StringWriter(); t.printStackTrace(new java.io.PrintWriter(w)); OUT.add("오류 "+w); }
  Files.write(Path.of(a[1]),OUT); S.halt(false); Runtime.getRuntime().halt(0); }
 // 부하 재기: 첫 줄 "부하", 다음 줄마다 x y z. 사람을 늘려 가며 NPC 끔/켬의 한 틱 걸린 시간
 static void load(List<String> W) throws Exception { int[] N=Arrays.stream(W.get(0).split("\t")[1].split(",")).mapToInt(Integer::parseInt).toArray(); int have=0;
  for(int n:N){ while(have<n){ ServerPlayer p=join("p"+have); String[] q=W.get(1+have%(W.size()-1)).split("\t"); double o=have/(W.size()-1)*3; run(()->goP(p,Double.parseDouble(q[0])+o,Double.parseDouble(q[1]),Double.parseDouble(q[2]))); have++; }
   ticks(160); for(int rep=0;rep<2;rep++) for(int on=0;on<2;on++){ String c=on==0?"function bt_npc:remove":"function bt_npc:on"; run(()->S.getCommands().performPrefixedCommand(S.createCommandSourceStack(),c)); if(on==0) run(()->S.getCommands().performPrefixedCommand(S.createCommandSourceStack(),"schedule clear bt_npc:tick")); else run(()->S.getCommands().performPrefixedCommand(S.createCommandSourceStack(),"schedule function bt_npc:tick 1t replace")); ticks(100); double[] r=mspt(300); Arrays.fill(PK,0); COUNT=true; ticks(200); COUNT=false; long[] pk=PK.clone(); int[] e={0,0,0}; run(()->{ for(Entity q:S.overworld().getAllEntities()){ e[0]++; if(q.entityTags().contains("bt_npc")) e[1]++; if(q.entityTags().contains("bt_npc_c")) e[2]++; } }); OUT.add(String.format("사람 %d\tNPC %s\t평균 %.2f\t가운데 %.2f\t95%% %.2f\t엔티티 %d\t그중 NPC 것 %d\t서 있는 NPC %d\t한 사람에게 1초마다 모양 바꿈 %.0f개 %.1fKB, 움직임 %.0f개",n,on==0?"끔":"켬",r[0],r[1],r[2],e[0],e[1],e[2],pk[1]/10.0/n,pk[2]/10240.0/n,pk[3]/10.0/n)); } } }
}
