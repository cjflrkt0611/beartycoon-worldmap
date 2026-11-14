import java.lang.instrument.*;
import java.security.ProtectionDomain;
import org.objectweb.asm.*;
public class SurveyAgent {
 public static void premain(String args,Instrumentation instrumentation){
  instrumentation.addTransformer(new ClassFileTransformer(){
   public byte[] transform(ClassLoader loader,String name,Class<?> klass,ProtectionDomain domain,byte[] bytes){
    // This native client belongs to the disposable QA profile. Render to its own hidden window.
    if("com/mojang/blaze3d/platform/Window".equals(name)){
      ClassReader r=new ClassReader(bytes);ClassWriter w=new ClassWriter(r,ClassWriter.COMPUTE_MAXS);
      r.accept(new ClassVisitor(Opcodes.ASM9,w){public MethodVisitor visitMethod(int acc,String n,String d,String s,String[] ex){
        return new MethodVisitor(Opcodes.ASM9,super.visitMethod(acc,n,d,s,ex)){public void visitMethodInsn(int op,String owner,String call,String desc,boolean itf){
          if(owner.equals("org/lwjgl/glfw/GLFW") && call.equals("glfwCreateWindow")){
            super.visitLdcInsn(131076);super.visitInsn(Opcodes.ICONST_0);
            super.visitMethodInsn(Opcodes.INVOKESTATIC,"org/lwjgl/glfw/GLFW","glfwWindowHint","(II)V",false);
          }
          super.visitMethodInsn(op,owner,owner.equals("org/lwjgl/glfw/GLFW") && call.equals("glfwShowWindow")?"glfwHideWindow":call,desc,itf);
        }};
      }},0);return w.toByteArray();
    }
    if(!"net/minecraft/client/Minecraft".equals(name))return null;
    ClassReader reader=new ClassReader(bytes);ClassWriter writer=new ClassWriter(reader,0);
    reader.accept(new ClassVisitor(Opcodes.ASM9,writer){
     public MethodVisitor visitMethod(int access,String method,String descriptor,String signature,String[] exceptions){
      MethodVisitor mv=super.visitMethod(access,method,descriptor,signature,exceptions);
      if(!method.equals("tick")||!descriptor.equals("()V"))return mv;
      return new MethodVisitor(Opcodes.ASM9,mv){public void visitInsn(int opcode){
       if(opcode==Opcodes.RETURN)super.visitMethodInsn(Opcodes.INVOKESTATIC,"SurveyWalk","tick","()V",false);
       super.visitInsn(opcode);
      }};
     }
    },0);return writer.toByteArray();
   }
  });
 }
}

