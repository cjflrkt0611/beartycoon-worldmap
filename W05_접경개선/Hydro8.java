import java.nio.file.*;
import java.util.*;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LiquidBlock;
public class Hydro8 {
 static int[][] cells; static byte[] before;
 static int code(ServerLevel s,BlockPos p){var b=s.getBlockState(p);if(b.is(Blocks.WATER))return 1+b.getValue(LiquidBlock.LEVEL);if(b.is(Blocks.LAVA))return 17+b.getValue(LiquidBlock.LEVEL);return b.isAir()?0:33;}
 static void scan(ServerLevel s,boolean first){try{
 if(first){cells=Files.readAllLines(Path.of("waters.txt")).stream().map(l->Arrays.stream(l.split(" ")).mapToInt(Integer::parseInt).toArray()).toArray(int[][]::new);before=new byte[cells.length*36];Set<Long> chunks=new HashSet<>();for(var c:cells){long k=(((long)(c[0]>>4))<<32)|(c[1]>>4);if(chunks.add(k)){s.setChunkForced(c[0]>>4,c[1]>>4,true);s.getChunk(c[0]>>4,c[1]>>4);}}}
 int j=0,n=0;var diff=new StringBuilder();for(var c:cells)for(int y=56;y<92;y++,j++){var p=new BlockPos(c[0],y,c[1]);int k=code(s,p);if(first){before[j]=(byte)k;if(k>0&&k<=32)s.scheduleTick(p,s.getFluidState(p).getType(),1);}else if(k!=before[j]){n++;diff.append(c[0]+" "+y+" "+c[1]+" "+before[j]+" "+k+"\n");}}
 if(!first){var path=Path.of(Files.readString(Path.of("progress.txt")).trim()).resolveSibling("water_changes.txt");Files.writeString(path,diff.toString());SurveyWalk.log("HYDRO_VOLUME "+j+" CHANGES "+n);}
 }catch(Exception e){throw new RuntimeException(e);}}
}
