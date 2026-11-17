import java.nio.file.*;
import java.io.*;
import net.minecraft.SharedConstants;
import net.minecraft.server.Bootstrap;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;

/** 07-0B: 엔티티 리전·바뀐 청크의 엔티티/블록 엔티티 id 가 26.2 레지스트리에 있는지. 줄 형식: E|B,파일,cx,cz */
public class Check07B {
 public static void main(String[] a) throws Exception {
  SharedConstants.tryDetectVersion(); Bootstrap.bootStrap();
  int bad = 0, ent = 0, be = 0, chunks = 0;
  for (String line : Files.readAllLines(Path.of(a[0]))) {
   String[] p = line.split(",");
   try (var rf = new RandomAccessFile(p[1], "r")) {
    int cx = Integer.parseInt(p[2]), cz = Integer.parseInt(p[3]);
    int idx = Math.floorMod(cx, 32) + Math.floorMod(cz, 32) * 32;
    rf.seek(idx * 4L); int off = rf.readInt() >>> 8;
    if (off == 0) { System.out.println("MISSING " + line); bad++; continue; }
    rf.seek(off * 4096L); int len = rf.readInt(); rf.readUnsignedByte(); byte[] buf = new byte[len - 1]; rf.readFully(buf);
    var nbt = net.minecraft.nbt.NbtIo.read(new DataInputStream(new java.util.zip.InflaterInputStream(new ByteArrayInputStream(buf))));
    chunks++;
    if (p[0].equals("E")) {
     var pos = nbt.getIntArray("Position").orElse(new int[0]);
     if (pos.length != 2 || pos[0] != cx || pos[1] != cz) { System.out.println("BAD_POSITION " + line); bad++; }
     var l = nbt.getListOrEmpty("Entities");
     for (int i = 0; i < l.size(); i++) {
      var t = l.getCompoundOrEmpty(i); String id = t.getStringOr("id", ""); ent++;
      if (BuiltInRegistries.ENTITY_TYPE.getOptional(Identifier.parse(id)).isEmpty()) { bad++; System.out.println("UNKNOWN_ENTITY " + id); }
     }
    } else {
     var l = nbt.getListOrEmpty("block_entities");
     for (int i = 0; i < l.size(); i++) {
      var t = l.getCompoundOrEmpty(i); String id = t.getStringOr("id", ""); be++;
      if (BuiltInRegistries.BLOCK_ENTITY_TYPE.getOptional(Identifier.parse(id)).isEmpty()) { bad++; System.out.println("UNKNOWN_BLOCK_ENTITY " + id); }
     }
    }
   }
  }
  System.out.println("CHECK07B chunks=" + chunks + " entities=" + ent + " block_entities=" + be + " bad=" + bad);
  if (bad > 0) System.exit(3);
 }
}
