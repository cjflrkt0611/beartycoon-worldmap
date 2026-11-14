import java.nio.file.*;
import java.util.*;
import net.minecraft.client.Minecraft;
import net.minecraft.world.entity.*;
import net.minecraft.world.phys.Vec3;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
/** Traverse the design polylines on a real client entity. Every substep goes through Minecraft collision handling. */
public class SurveyTraversal {
 static final List<List<double[]>> routes=new ArrayList<>();static final List<Boolean> boats=new ArrayList<>();
 static int route=0,target=1,age=0,stall=0;static double travel=0;static boolean finished=false;
 static void tick(Minecraft mc)throws Exception{
  if(finished)return;
  if(routes.isEmpty())for(String line:Files.readAllLines(Path.of("traversal.txt"))){
   String[] parts=line.split(" ");List<double[]> points=new ArrayList<>();
   boats.add(parts[0].equals("boat"));
   for(int n=1;n<parts.length;n++){String[] row=parts[n].split(",");points.add(new double[]{Double.parseDouble(row[0])+.5,Double.parseDouble(row[1]),Double.parseDouble(row[2])+.5});}routes.add(points);
  }
  if(route==routes.size()){finished=true;SurveyWalk.log("TRIALS_DONE");mc.stop();return;}
  var points=routes.get(route);boolean boat=boats.get(route);var player=mc.player;var server=mc.getSingleplayerServer();
  if(age++==0){double[] p=points.get(0);var uuid=player.getUUID();server.execute(()->{
   var sp=server.getPlayerList().getPlayer(uuid);sp.stopRiding();sp.teleportTo(server.overworld(),p[0],p[1]+.05,p[2],Set.of(),0,0,false);
   if(boat){var craft=BuiltInRegistries.ENTITY_TYPE.getValue(Identifier.parse("minecraft:oak_boat")).spawn(server.overworld(),BlockPos.containing(p[0],64,p[2]),EntitySpawnReason.COMMAND);if(craft!=null)sp.startRiding(craft,true,true);}
  });return;}
  if(age<32)return; if(age>Math.max(1200,points.size()*700)){end("TIMEOUT");return;}
  Entity avatar=boat?player.getVehicle():player;
  if(avatar==null){if(age>130)end("NO_VEHICLE");return;}
  for(int sub=0;sub<(boat?7:14);sub++){
   double[] p=points.get(target);double dx=p[0]-avatar.getX(),dz=p[2]-avatar.getZ(),len=Math.hypot(dx,dz);
   if(len<.30){if(++target==points.size()){end("PASS");return;}continue;}
   if(!mc.level.hasChunkAt(avatar.blockPosition()))return;
   double step=Math.min(.27,len),x=avatar.getX(),z=avatar.getZ();
   player.setYRot((float)Math.toDegrees(Math.atan2(-dx,dz)));
   avatar.move(MoverType.SELF,new Vec3(dx/len*step,boat?0:-.08,dz/len*step));
   double delta=Math.hypot(avatar.getX()-x,avatar.getZ()-z);travel+=delta;
   if(delta<.005){if(++stall>120){end("BLOCKED "+avatar.position()+" target="+target);return;}}
   else stall=0;
   if(boat && sub==6)player.connection.send(net.minecraft.network.protocol.game.ServerboundMoveVehiclePacket.fromEntity(avatar));
  }
 }
 static void end(String reason)throws Exception{SurveyWalk.log("ROUTE "+route+" "+reason+" distance="+travel);route++;target=1;age=0;stall=0;travel=0;}
}




