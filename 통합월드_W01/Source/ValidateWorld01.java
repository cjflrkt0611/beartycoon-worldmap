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
public class ValidateWorld01 {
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
    
    var palette=com.google.gson.JsonParser.parseString(Files.readString(Path.of(args[2]))).getAsJsonArray();
    int registryStates=0;
    for(var item:palette){
      var obj=item.getAsJsonObject();String blockName=obj.get("Name").getAsString();
      var id=net.minecraft.resources.Identifier.parse(blockName);
      if(!net.minecraft.core.registries.BuiltInRegistries.BLOCK.containsKey(id))throw new IllegalStateException("Unknown block "+blockName);
      var parsed=net.minecraft.world.level.block.state.BlockState.CODEC.parse(com.mojang.serialization.JsonOps.INSTANCE,obj);
      if(parsed.error().isPresent())throw new IllegalStateException("Invalid state "+obj+" "+parsed.error());
      registryStates++;
    }
    System.out.println("ALL_PALETTE_STATES_PASS "+registryStates);
    Path borderFolder=access.getDimensionPath(net.minecraft.world.level.Level.OVERWORLD).resolve("data");
    try(var ds=new net.minecraft.world.level.storage.SavedDataStorage(borderFolder,net.minecraft.util.datafix.DataFixers.getDataFixer(),stem.registries().compositeAccess())){
      var border=ds.get(net.minecraft.world.level.border.WorldBorder.TYPE);
      if(border==null)throw new IllegalStateException("Missing modern border SavedData");
      border.applyInitialSettings(0);
      if(border.getMinX()!=0||border.getMinZ()!=0||border.getMaxX()!=6000||border.getMaxZ()!=6000)throw new IllegalStateException("Wrong border");
      System.out.println("EXACT_PLAY_BORDER_PASS "+border.getMinX()+","+border.getMinZ()+" -> "+border.getMaxX()+","+border.getMaxZ());
    }

    int checked=0,heightFields=0,heightBad=0;
    var factory=net.minecraft.world.level.chunk.PalettedContainerFactory.create(stem.registries().compositeAccess());
    var height=net.minecraft.world.level.LevelHeightAccessor.create(-64,384);
    java.util.List<int[]> samples=new java.util.ArrayList<>();
    for(int cz:new int[]{0,32,64,96,128,160,192,224,256,288,320,374})for(int cx:new int[]{0,32,64,96,128,160,192,224,256,288,320,374})samples.add(new int[]{cx,cz});
    for(int[] q:new int[][]{{24,37},{21,37},{28,37},{54,23},{54,21},{48,17},{60,18},{9,63},{42,63},{72,63},{40,34},{64,34}})samples.add(q);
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
      var smap=new java.util.HashMap<Integer,net.minecraft.world.level.chunk.LevelChunkSection>();
      for(var section:chunk.sectionData())smap.put(section.y(),section.chunkSection());
      for(var hm:chunk.heightmaps().entrySet())for(int col=0;col<256;col++){
       int expected=(int)((hm.getValue()[col/7]>>>(9*(col%7)))&511);
       for(int y=319;y>=-64;y--){var sc=smap.get(Math.floorDiv(y,16));if(sc==null||sc.hasOnlyAir())continue;
        var bs=sc.getBlockState(col%16,y&15,col/16);
        if(hm.getKey().isOpaque().test(bs)){
         if(expected!=y+65){if(heightBad<5)System.out.println("HEIGHT_ERROR "+hm.getKey()+" "+cx+","+cz+":"+col+" "+expected+" vs "+(y+65)+" "+bs);heightBad++;}break;
        }
       }heightFields++;
      }
     }
    }
    System.out.println("CHUNK_CODEC_PASS "+checked);
    System.out.println("HEIGHT_FIELDS "+heightFields+" FAILURES "+heightBad);
    if(heightBad>0)throw new IllegalStateException("heightmap mismatch");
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
    int wetSamples=0;
    for(int bx=3942;bx<=3953;bx++)for(int bz=862;bz<=869;bz++){
     var pos=new net.minecraft.core.BlockPos(bx,62,bz);var cap=getter.getBlockState(pos);
     if(!(cap.is(net.minecraft.world.level.block.Blocks.ICE)||cap.is(net.minecraft.world.level.block.Blocks.PACKED_ICE))||!getter.getFluidState(pos.below()).isSource())throw new IllegalStateException("Frozen basin "+pos);
     wetSamples++;
    }System.out.println("FROZEN_CAP_AND_SOURCE_PASS "+wetSamples);
    int collisionChecked=0,failures=0;
    java.util.List<String> errors=new java.util.ArrayList<>();
    for(String line:Files.readAllLines(Path.of(args[1]))){
     String[] fields=line.split(",");double px=Double.parseDouble(fields[0]),pz=Double.parseDouble(fields[1]),py=Double.parseDouble(fields[2]);
     double feet=Double.NEGATIVE_INFINITY;
     for(int y=(int)Math.floor(py)-2;y<=(int)Math.floor(py)+1;y++){
      var pos=new net.minecraft.core.BlockPos((int)Math.floor(px),y,(int)Math.floor(pz));
      for(var box:getter.getBlockState(pos).getCollisionShape(getter,pos).toAabbs()){
       double top=box.maxY+y;
       if(box.minX<.8&&box.maxX>.2&&box.minZ<.8&&box.maxZ>.2&&top<=py+1.001&&top>=py-.6)feet=Math.max(feet,top);
      }
     }
     boolean blocked=!Double.isFinite(feet);
     if(!blocked){
      var body=new net.minecraft.world.phys.AABB(px-.299,feet+.001,pz-.299,px+.299,feet+1.799,pz+.299);
      for(int xx=(int)Math.floor(px-.3);xx<=(int)Math.floor(px+.3);xx++)for(int zz=(int)Math.floor(pz-.3);zz<=(int)Math.floor(pz+.3);zz++)for(int yy=(int)Math.floor(feet);yy<=(int)Math.floor(feet+1.8);yy++){
       var pos=new net.minecraft.core.BlockPos(xx,yy,zz);
       for(var box:getter.getBlockState(pos).getCollisionShape(getter,pos).toAabbs())if(box.move(xx,yy,zz).intersects(body))blocked=true;
      }
     }
     if(blocked){failures++;if(errors.size()<1000)errors.add(line+" feet="+feet);}
     collisionChecked++;
    }
    for(var error:errors)System.out.println("COLLISION_ERROR "+error);
    System.out.println("COLLISION_SHAPE_CHECK "+collisionChecked+" FAILURES "+failures);
    if(failures>0)throw new IllegalStateException("Blocked walking samples");

   }
  }catch(Throwable t){t.printStackTrace();System.out.println("WORLD_LOAD_FAIL");System.exit(1);}
  System.exit(0);
 }
}

