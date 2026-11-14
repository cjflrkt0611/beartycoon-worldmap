import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.BackupConfirmScreen;
import net.minecraft.client.gui.components.Button;
import net.minecraft.network.chat.Component;
import java.nio.file.*;
import java.lang.instrument.Instrumentation;
public class Prompt05 {
 public static void step() {
  try{
   var mc=Minecraft.getInstance();if(mc==null||mc.gui==null)return;
   var ui=mc.gui.screen();if(ui==null)return;
   var log=Path.of(Files.readString(Path.of("progress.txt")).trim()).resolveSibling("opening.log");
   String msg=ui.getClass().getSimpleName()+" "+ui.getTitle().getString();
   if(!Files.exists(log)||!Files.readString(log).contains(msg+"\n"))Files.writeString(log,msg+"\n",StandardOpenOption.CREATE,StandardOpenOption.APPEND);
   if(ui instanceof BackupConfirmScreen){
     String backup=Component.translatable("selectWorld.backupJoinConfirmButton").getString();
     for(var child:ui.children())if(child instanceof Button button && button.getMessage().getString().equals(backup)){button.onPress(null);break;}
   }
   if(mc.player!=null && ui instanceof net.minecraft.client.gui.screens.PauseScreen)mc.gui.setScreen(null);
  } catch(Exception e){throw new RuntimeException(e);}
 }
 public static void agentmain(String arg,Instrumentation ins){
  Thread worker=new Thread(()->{for(int i=0;i<120;i++)try{Minecraft.getInstance().execute(Prompt05::step);Thread.sleep(1000);}catch(Exception ex){return;}},"W05 temporary copy startup");worker.setDaemon(true);worker.start();
 }
}
