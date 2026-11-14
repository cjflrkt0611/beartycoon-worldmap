import net.minecraft.client.Minecraft;
import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import java.nio.file.*;import java.util.*;import com.google.gson.*;
public class SurveyWalk {
 static List<List<double[]>> tracks=new ArrayList<>();static Path output;static int run=0,age=0,way=1,elapsed;static long start;static boolean ended=false;static float oldYaw;
 static void log(String s)throws Exception{Files.writeString(output,s+"\n",StandardOpenOption.CREATE,StandardOpenOption.APPEND);Files.writeString(Path.of("survey.log"),s+"\n",StandardOpenOption.CREATE,StandardOpenOption.APPEND);}
 static int prepare=0; static int attempts=0; static java.util.Queue<Integer> queued=new java.util.ArrayDeque<>(); static void release(Minecraft mc){mc.options.keyUp.setDown(false);mc.options.keyLeft.setDown(false);mc.options.keyRight.setDown(false);}
 static void finish(Minecraft mc,String s)throws Exception{release(mc);log("run="+run+" lane="+(run/6+1)+" reverse="+(run%2)+" ticks="+elapsed+" seconds="+((System.nanoTime()-start)/1e9)+" "+s);if(!s.equals("ARRIVED") && attempts++<2){}else{attempts=0;run=queued.isEmpty()?18:queued.remove();}age=0;way=1;elapsed=0;}
 public static void tick(){var mc=Minecraft.getInstance();if(!ended && (prepare%20==0 || mc.player==null))Prompt05.step();if(ended||mc.player==null||mc.getSingleplayerServer()==null)return;
 try{if(output==null && (prepare++<95 || !mc.level.hasChunkAt(mc.player.blockPosition())))return;if(output==null){for(String v:Files.readString(Path.of("runs.txt")).trim().split(","))queued.add(Integer.parseInt(v));run=queued.remove();output=Path.of(Files.readString(Path.of("progress.txt")).trim());Files.writeString(output,"");var set=JsonParser.parseString(Files.readString(Path.of("lanes.json"))).getAsJsonObject().getAsJsonArray(Files.readString(Path.of("which.txt")).trim());
 if(!Checks.photo && Files.readString(Path.of("which.txt")).trim().equals("after")){var srv=mc.getSingleplayerServer();srv.execute(()->Checks.fluids(srv.overworld(),true));}for(var lane:set){List<double[]> line=new ArrayList<>();for(var pair:lane.getAsJsonArray()){var p=pair.getAsJsonArray();line.add(new double[]{p.get(0).getAsDouble()+.5,p.get(1).getAsDouble()+.5});}tracks.add(line);}}
 if(run==18 && Files.readString(Path.of("which.txt")).trim().equals("after")){Checks.play(mc);return;}
 if(run==18){ended=true;log("TRIALS_DONE");mc.stop();return;}
 var line=new ArrayList<>(tracks.get(run/6));if(run%2==1)Collections.reverse(line);var p=line.get(0);var first=line.get(1);
 float yaw=(float)Math.toDegrees(Math.atan2(p[0]-first[0],first[1]-p[1]));var pl=mc.player;
 if(age++==0){release(mc);var server=mc.getSingleplayerServer();var id=pl.getUUID();server.execute(()->{var sp=server.getPlayerList().getPlayer(id);var old=sp.getVehicle();sp.stopRiding();if(old!=null)old.discard();sp.teleportTo(server.overworld(),p[0],63,p[1],Set.of(),yaw,0,false);});return;}
 if(age==35){var server=mc.getSingleplayerServer();var id=pl.getUUID();server.execute(()->{var sp=server.getPlayerList().getPlayer(id);var boat=BuiltInRegistries.ENTITY_TYPE.getValue(Identifier.parse("minecraft:oak_boat")).spawn(server.overworld(),BlockPos.containing(p[0],63,p[1]),EntitySpawnReason.COMMAND);if(boat!=null){boat.setYRot(yaw);sp.startRiding(boat,true,true);}});return;}
 if(age<=70)return;var boat=pl.getVehicle();if(boat==null){if(age>160)finish(mc,"MOUNT_FAIL");return;}
 if(elapsed++==0){start=System.nanoTime();oldYaw=boat.getYRot();}
 double[] dest=line.get(way);double dx=dest[0]-boat.getX(),dz=dest[1]-boat.getZ();
 if(Math.hypot(dx,dz)<(way==line.size()-1?2.2:4.8)){if(++way==line.size()){finish(mc,"ARRIVED");return;}}
 float angle=(float)Math.toDegrees(Math.atan2(-dx,dz));float delta=Mth.wrapDegrees(boat.getYRot()-oldYaw);oldYaw=boat.getYRot();float error=Mth.wrapDegrees(angle-oldYaw)-delta*7;
 mc.options.keyUp.setDown(true);mc.options.keyLeft.setDown(error< -1.8);mc.options.keyRight.setDown(error>1.8);
 if(elapsed==90 && Math.hypot(p[0]-boat.getX(),p[1]-boat.getZ())<1){finish(mc,"NO_DEPARTURE");return;}if(elapsed%300==0)log("POS "+run+" "+way+" "+boat.position());if(elapsed>3500)finish(mc,"TIMEOUT at "+boat.position());
 }catch(Throwable t){ended=true;try{log("ERROR "+t);}catch(Exception ignored){}mc.stop();}}
}







