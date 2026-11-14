import net.minecraft.client.Minecraft;import net.minecraft.client.Screenshot;import net.minecraft.server.level.ServerLevel;import net.minecraft.core.BlockPos;import java.nio.file.*;import java.util.*;
public class Checks {
 static final Map<BlockPos,String> states=new HashMap<>();static final Map<BlockPos,String> blocks=new HashMap<>(); static long time;static boolean begun=false;
 static void fluids(ServerLevel l,boolean first){
 Hydro8.scan(l,first);if(first){time=l.getGameTime();for(int[] p:new int[][]{{1790,64,678},{446,67,1480},{1791,71,1780},{314,74,1405},{1691,80,625},{1660,85,1705},{3828,62,4493},{3417,85,5025},{3453,77,4958},{3419,69,4914},{3383,67,4888},{4070,62,2550},{1758,63,655},{1841,64,1813},{3438,82,4996},{3434,74,4928},{3385,66,4884},{1391,66,3234},{1253,65,3320},{1248,63,3559},{1948,64,820}}){
 l.setChunkForced(p[0]>>4,p[2]>>4,true);l.getChunk(p[0]>>4,p[2]>>4);
 for(int dz=-6;dz<=6;dz++)for(int dx=-6;dx<=6;dx++)for(int dy=-6;dy<=3;dy++){var pos=new BlockPos(p[0]+dx,p[1]+dy,p[2]+dz);var f=l.getFluidState(pos);states.put(pos,f.toString());blocks.put(pos,l.getBlockState(pos).getBlock().toString());if(!f.isEmpty())l.scheduleTick(pos,f.getType(),1);}}}
 else{int n=0;for(var e:states.entrySet())if(!e.getValue().equals(l.getFluidState(e.getKey()).toString())){n++;try{SurveyWalk.log("FLUID_CHANGE "+e.getKey().toShortString()+" "+e.getValue()+" -> "+l.getFluidState(e.getKey())+" "+blocks.get(e.getKey())+" -> "+l.getBlockState(e.getKey()).getBlock());}catch(Exception ex){throw new RuntimeException(ex);}}try{SurveyWalk.log("FLUID ticks="+(l.getGameTime()-time)+" positions="+states.size()+" changed="+n);}catch(Exception e){throw new RuntimeException(e);}}}
 static int visit=0,age=0;static double[][] cams={{3843,65,4477,-80},{3940,66,4445,-85},{4002,69,4434,92},{4116,79,4507,105},{4359,73,2553,-90},{4850,74,2444,15},{5260,73,2400,-15},{3830,75,2564,-80},{2155,77,3493,85},{4190,66,2765,-75},{4426,140,649,180},{1837,84,4430,90},{1802,74,3659,0},{398,75,1500,-55},{1760,80,1770,-80}};
 static boolean done=false,sprint=false;static final boolean photo=Files.exists(Path.of("photo.flag"));
 static void play(Minecraft mc)throws Exception{
 if(!photo && !begun && mc.getSingleplayerServer().overworld().getGameTime()-time<12000){if(!sprint && time>0){sprint=true;var s=mc.getSingleplayerServer();s.execute(()->s.tickRateManager().requestGameToSprint(12050));}return;}
 if(!begun){cams=Files.readAllLines(Path.of("cameras.txt")).stream().map(line->Arrays.stream(line.split(" ")).mapToDouble(Double::parseDouble).toArray()).toArray(double[][]::new);begun=true;var server=mc.getSingleplayerServer();{server.execute(()->{server.getCommands().performPrefixedCommand(server.createCommandSourceStack(),"time set noon");server.getCommands().performPrefixedCommand(server.createCommandSourceStack(),"weather clear");});}if(!photo)server.execute(()->fluids(server.overworld(),false));}
 if(visit>=cams.length){if(photo){SurveyWalk.ended=true;SurveyWalk.log("TRIALS_DONE");mc.stop();}else SurveyTraversal.tick(mc);return;}
 double[] p=cams[visit];if(age++==0){var s=mc.getSingleplayerServer();var id=mc.player.getUUID();s.execute(()->{var sp=s.getPlayerList().getPlayer(id);sp.stopRiding();sp.teleportTo(s.overworld(),p[0]+.5,p[1],p[2]+.5,Set.of(),(float)p[3],(float)p[4],false);});}
 if(age==88)Screenshot.grab(mc,false);if(age>=94){visit++;age=0;}
 }
}





