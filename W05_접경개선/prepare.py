from pathlib import Path
import shutil,zipfile,hashlib
d=Path(__file__).resolve().parent;p=d.parent/'W05_부분개선';old=p/'BearTycoon_W05_Harbor.zip'
assert hashlib.sha256(old.read_bytes()).hexdigest()=='75660ca22dd56ec47e54a5d8f94473d03635e11279df30a8e67f716b765cd623'
b=d/'baseline'; b.mkdir(exist_ok=True)
with zipfile.ZipFile(old) as a:a.extractall(b)
src=b/'BearTycoon_W05_Harbor';dst=d/'BearTycoon_W05_Borders'
shutil.copytree(src,dst,dirs_exist_ok=True)
for n in ['isolated05.py','Prompt05.java','SurveyAgent.java','Checks.java','SurveyTraversal.java']:shutil.copyfile(p/n,d/n)
s=(p/'client.py').read_text(encoding='utf-8-sig').replace("D/'BearTycoon_W05_Harbor'","D/'BearTycoon_W05_Borders'").replace("D/'Editing/","D.parent/'W05_부분개선/Editing/")
(d/'client.py').write_text(s,encoding='utf8')
s=(p/'SurveyWalk.java').read_text(encoding='utf8')
a=s.index(' try{if(output==null');s=s[:a]+''' try{if(prepare++<85)return;ended=true;var srv=mc.getSingleplayerServer();srv.execute(()->{try{
 var l=srv.overworld();var result=new JsonObject();
 for(String id:new String[]{"oak","birch","spruce","pine","pale_oak","swamp_oak","acacia"}){var samples=new JsonArray();
 for(int v=0;v<5;v++){int X=3072+32*v,Z=3184;for(int dx=-10;dx<=10;dx++)for(int dz=-10;dz<=10;dz++)for(int h=-1;h<26;h++)
 l.setBlock(new BlockPos(X+dx,257+h,Z+dz),h<0?net.minecraft.world.level.block.Blocks.DIRT.defaultBlockState():net.minecraft.world.level.block.Blocks.AIR.defaultBlockState(),2);
 srv.getCommands().performPrefixedCommand(srv.createCommandSourceStack(),"place feature minecraft:"+id+" "+X+" 257 "+Z);
 var tree=new JsonArray(); for(int dx=-10;dx<=10;dx++)for(int dz=-10;dz<=10;dz++)for(int h=0;h<26;h++){var state=l.getBlockState(new BlockPos(X+dx,257+h,Z+dz));String n=BuiltInRegistries.BLOCK.getKey(state.getBlock()).getPath();
 if(n.endsWith("_log")||n.endsWith("_leaves")||n.endsWith("_wood")){var row=new JsonArray();row.add(dx);row.add(h);row.add(dz);row.add(n);row.add(state.hasProperty(net.minecraft.world.level.block.state.properties.BlockStateProperties.AXIS)?state.getValue(net.minecraft.world.level.block.state.properties.BlockStateProperties.AXIS).toString():"");tree.add(row);}}
 if(tree.size()>12)samples.add(tree);}result.add(id,samples);}
 Path log=Path.of(Files.readString(Path.of("progress.txt")).trim());Files.writeString(log.resolveSibling("trees.json"),result.toString());Files.writeString(Path.of("survey.log"),"TRIALS_DONE");mc.execute(()->mc.stop());}catch(Exception e){e.printStackTrace();mc.execute(()->mc.stop());}});
 }catch(Exception e){throw new RuntimeException(e);}
 }
}'''
(d/'SurveyWalk.java').write_text(s,encoding='utf8')

