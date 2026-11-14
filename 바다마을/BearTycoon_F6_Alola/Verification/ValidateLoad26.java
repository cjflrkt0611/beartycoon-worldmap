import java.nio.file.*;
import java.util.concurrent.*;
import net.minecraft.SharedConstants;
import net.minecraft.server.Bootstrap;
import net.minecraft.server.WorldLoader;
import net.minecraft.server.WorldStem;
import net.minecraft.server.permissions.PermissionSet;
import net.minecraft.server.packs.repository.ServerPacksSource;
import net.minecraft.world.level.storage.LevelStorageSource;
import net.minecraft.core.registries.Registries;
import net.minecraft.commands.Commands;

/** Decode with the real 26.2 resource/world loader. Does not start a server or accept EULA. */
public class ValidateLoad26 {
 public static void main(String[] args)throws Exception {
  SharedConstants.tryDetectVersion();Bootstrap.bootStrap();
  Path world=Path.of(args[0]).toAbsolutePath();
  try(var access=LevelStorageSource.createDefault(world.getParent()).createAccess(world.getFileName().toString())){
   var raw=access.getUnfixedDataTagWithFallback();
   var tag=net.minecraft.util.datafix.DataFixers.getFileFixer().fix(access,raw,new net.minecraft.util.worldupdate.UpgradeProgress());
   var packs=ServerPacksSource.createPackRepository(access);
   var pc=LevelStorageSource.getPackConfig(tag,packs,false);
   var config=new WorldLoader.InitConfig(pc,Commands.CommandSelection.INTEGRATED,PermissionSet.ALL_PERMISSIONS);
   CompletableFuture<WorldStem> f=WorldLoader.load(config,ctx->{
    var dims=ctx.datapackDimensions().lookupOrThrow(Registries.LEVEL_STEM);
    var loaded=LevelStorageSource.getLevelDataAndDimensions(access,tag,ctx.dataConfiguration(),dims,ctx.datapackWorldgen());
    return new WorldLoader.DataLoadOutput<>(loaded.worldDataAndGenSettings(),loaded.dimensions().dimensionsRegistryAccess());
   },WorldStem::new,ForkJoinPool.commonPool(),Runnable::run);
   try(var stem=f.get(90,TimeUnit.SECONDS)){
    var data=stem.worldDataAndGenSettings();
    System.out.println("WORLD_LOAD_PASS "+SharedConstants.getCurrentVersion().name()+" "+data.data().getLevelName());
    System.out.println("SPAWN "+data.data().overworldData().getRespawnData());
    int checked=0;
    var factory=net.minecraft.world.level.chunk.PalettedContainerFactory.create(stem.registries().compositeAccess());
    var height=net.minecraft.world.level.LevelHeightAccessor.create(-64,384);
    java.util.List<int[]> samples=new java.util.ArrayList<>();
    for(int cz:new int[]{0,14,26,35,54,65,78,95})for(int cx:new int[]{0,15,27,40,56,68,85,95})samples.add(new int[]{cx,cz});
    for(int[] q:new int[][]{{19,34},{44,23},{44,32},{24,45},{55,45},{44,58},{30,53},{24,58},{30,61},{27,55},{27,60},{30,63}})samples.add(q);
    for(int[] q:samples){int cx=q[0],cz=q[1];
     Path rp=world.resolve("dimensions/minecraft/overworld/region/r."+(cx/32)+"."+(cz/32)+".mca");
     try(var rf=new java.io.RandomAccessFile(rp.toFile(),"r")){
      int index=(cx%32)+(cz%32)*32;rf.seek(index*4);int off=rf.readInt()>>>8;if(off==0)throw new IllegalStateException("Missing chunk "+cx+","+cz);
      rf.seek(off*4096L);int len=rf.readInt();int compression=rf.readUnsignedByte();if(compression!=2)throw new IllegalStateException("compression");byte[] chunkRaw=new byte[len-1];rf.readFully(chunkRaw);
      var input=new java.io.DataInputStream(new java.util.zip.InflaterInputStream(new java.io.ByteArrayInputStream(chunkRaw)));
      var tagChunk=net.minecraft.nbt.NbtIo.read(input);
      var upgraded=net.minecraft.util.datafix.DataFixTypes.CHUNK.updateToCurrentVersion(net.minecraft.util.datafix.DataFixers.getDataFixer(),tagChunk,tagChunk.getIntOr("DataVersion",0));
      var chunk=net.minecraft.world.level.chunk.storage.SerializableChunkData.parse(height,factory,upgraded);
      if(chunk==null||chunk.chunkPos().x()!=cx||chunk.chunkPos().z()!=cz)throw new IllegalStateException("chunk parse mismatch");checked++;
     }
    }
    System.out.println("CHUNK_CODEC_PASS "+checked);
    var getter=new net.minecraft.world.level.BlockGetter(){
     final java.util.Map<Long,java.util.Map<Integer,net.minecraft.world.level.chunk.LevelChunkSection>> cache=new java.util.HashMap<>();
     public int getHeight(){return 384;} public int getMinY(){return -64;}
     public net.minecraft.world.level.block.entity.BlockEntity getBlockEntity(net.minecraft.core.BlockPos p){return null;}
     public net.minecraft.world.level.material.FluidState getFluidState(net.minecraft.core.BlockPos p){return getBlockState(p).getFluidState();}
     public net.minecraft.world.level.block.state.BlockState getBlockState(net.minecraft.core.BlockPos p){
      int cx=Math.floorDiv(p.getX(),16),cz=Math.floorDiv(p.getZ(),16);long key=((long)cx<<32)^(cz&0xffffffffL);
      var sections=cache.computeIfAbsent(key,k->{try{
       Path rp=world.resolve("dimensions/minecraft/overworld/region/r."+Math.floorDiv(cx,32)+"."+Math.floorDiv(cz,32)+".mca");
       try(var rf=new java.io.RandomAccessFile(rp.toFile(),"r")){
        int index=Math.floorMod(cx,32)+Math.floorMod(cz,32)*32;rf.seek(index*4);int off=rf.readInt()>>>8;rf.seek(off*4096L);int len=rf.readInt();rf.readUnsignedByte();byte[] buf=new byte[len-1];rf.readFully(buf);
        var in=new java.io.DataInputStream(new java.util.zip.InflaterInputStream(new java.io.ByteArrayInputStream(buf)));var nbt=net.minecraft.nbt.NbtIo.read(in);
        nbt=net.minecraft.util.datafix.DataFixTypes.CHUNK.updateToCurrentVersion(net.minecraft.util.datafix.DataFixers.getDataFixer(),nbt,nbt.getIntOr("DataVersion",0));
        var dataChunk=net.minecraft.world.level.chunk.storage.SerializableChunkData.parse(height,factory,nbt);
        java.util.Map<Integer,net.minecraft.world.level.chunk.LevelChunkSection> map=new java.util.HashMap<>();for(var sec:dataChunk.sectionData())map.put(sec.y(),sec.chunkSection());return map;
       }
      }catch(Exception ex){throw new RuntimeException(ex);}});
      var sec=sections.get(Math.floorDiv(p.getY(),16));return sec==null?net.minecraft.world.level.block.Blocks.AIR.defaultBlockState():sec.getBlockState(Math.floorMod(p.getX(),16),Math.floorMod(p.getY(),16),Math.floorMod(p.getZ(),16));
     }
    };
    int flowChecked=0,nonzero=0,downward=0;
    for(String line:Files.readAllLines(Path.of(args[1]))){String[] parts=line.split(",");var pos=new net.minecraft.core.BlockPos(Integer.parseInt(parts[0]),Integer.parseInt(parts[1]),Integer.parseInt(parts[2]));var state=getter.getFluidState(pos);
     if(!state.getValue(net.minecraft.world.level.material.FlowingFluid.FALLING)||state.isSource())throw new IllegalStateException("Not falling water: "+pos+" "+state);
     var vector=state.getFlow(getter,pos);if(vector.lengthSqr()>0)nonzero++;if(vector.y()<0)downward++;flowChecked++;
    }
    System.out.println("FLUID_STATE_PASS "+flowChecked+" NONZERO_FLOW "+nonzero+" DOWNWARD_FLOW "+downward);
    if(flowChecked==0||downward==0)throw new IllegalStateException("No falling-water flow");

   }
  }catch(Throwable t){t.printStackTrace();System.out.println("WORLD_LOAD_FAIL");System.exit(1);}
  System.exit(0);
 }
}
