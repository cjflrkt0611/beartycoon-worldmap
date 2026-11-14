import java.awt.image.BufferedImage;
import javax.imageio.ImageIO;
import java.nio.file.*;
import java.util.stream.IntStream;
import java.util.zip.ZipFile;
/** Perspective renders of decoded save voxels. Block colours / lighting are illustrative, not game textures. */
public class VoxelView {
 static final int W=1280,H=1024;static byte[] a;static int[] roofs=new int[80*64];
 static final String colors="000000 71777b 90979a 8b735c 849071 9d815c 939291 e2ecf1 69716d 35383a 454953 346980 82bacf 77a1b9 6691b0 856b50 939391 868584 818681 858c90 989997 e7eff5 655141 344e50 75664e 8b7357 6f5d41 f5c376 787f72 929391 5f5249 615e47 ac623e 7a5c4f 46887f 8a8986 9a9b76 8a7660 6f5944 6e584a 6e584a 7d6854 7d6854 737e7d 7c8784 849375 7d6958 967c60 967c60 967c60 967c60 7f9079 a49360 d2a453 705747 778451";
 static int[] rgb; static int pix(int r,int g,int b){return Math.max(0,Math.min(255,r))*65536+Math.max(0,Math.min(255,g))*256+Math.max(0,Math.min(255,b));}
 static int[][][] tex;static int[][] avg;static void textures(String jar)throws Exception{
 String[] n="air stone andesite coarse_dirt grass_block_top dirt_path_top gravel snow tuff bedrock deepslate water_still ice packed_ice blue_ice dirt stone_bricks cracked_stone_bricks cobblestone polished_andesite stone_bricks snow spruce_log spruce_leaves stripped_spruce_log spruce_planks spruce_planks lantern mossy_stone_bricks chiseled_stone_bricks dark_oak_log dark_oak_leaves red_terracotta brown_terracotta oxidized_cut_copper stone_bricks short_grass dead_bush spruce_trapdoor spruce_log spruce_log stripped_spruce_log stripped_spruce_log tuff_bricks polished_tuff moss_block podzol_top spruce_planks spruce_planks spruce_planks spruce_planks pale_oak_leaves birch_leaves yellow_terracotta oak_log oak_leaves".split(" ");
 tex=new int[n.length][2][];avg=new int[n.length][2];
 try(ZipFile file=new ZipFile(jar)){for(int k=0;k<n.length;k++)for(int s=0;s<2;s++){
 String name=n[k];if(s==0&&k==4)name="grass_block_side";if(s==0&&k==5)name="dirt_path_side";if(s==1&&name.endsWith("_log"))name+="_top";
 var e=file.getEntry("assets/minecraft/textures/block/"+name+".png");if(e==null)continue;BufferedImage img;try(var input=file.getInputStream(e)){img=ImageIO.read(input);}int[] tmp=new int[256];int sr=0,sg=0,sb=0;
 for(int i=0;i<256;i++){int c=img.getRGB(i%16,i/16);if((c>>>24)<64)c=rgb[k];int r=c>>16&255,g=c>>8&255,b=c&255;
 if(k==4&&s==1||name.endsWith("leaves")){int tint=k==23?0x69947e:(k==4?0x9daf81:0x9b9e61);r=r*(tint>>16)/215;g=g*(tint>>8&255)/215;b=b*(tint&255)/215;}
 tmp[i]=pix(r,g,b);sr+=r;sg+=g;sb+=b;}tex[k][s]=tmp;avg[k][s]=pix(sr/256,sg/256,sb/256);}}
 }
 static final double SX=-.53,SY=.78,SZ=.332; static int block(int x,int y,int z){return a[(y*H+z)*W+x]&255;}
 static boolean cast(double ox,double oy,double oz,double dx,double dy,double dz,double far,int[] hit){
  double ix=1/dx,iy=1/dy,iz=1/dz,ax=Math.abs(ix),ay=Math.abs(iy),az=Math.abs(iz);
  int sx=dx>0?1:-1,sy=dy>0?1:-1,sz=dz>0?1:-1;
  double t=Math.max(0,Math.max(Math.min((0-ox)*ix,(W-ox)*ix),Math.max(Math.min(-oy*iy,(256-oy)*iy),Math.min(-oz*iz,(H-oz)*iz))))+.00001;
  int axis=1;
  while(t<far){
   double px=ox+dx*t,py=oy+dy*t,pz=oz+dz*t;int x=(int)Math.floor(px),y=(int)Math.floor(py),z=(int)Math.floor(pz);
   if(x<0||x>=W||z<0||z>=H||y<0||y>=256)return false;
   int roof=roofs[(z>>4)*80+(x>>4)];
   if(y>roof){
    double tx=(((x>>4)+(sx>0?1:0))*16-px)*ix,tz=(((z>>4)+(sz>0?1:0))*16-pz)*iz,ty=dy<0?(roof+1-py)*iy:1e20;
    t+=Math.max(0,Math.min(tx,Math.min(tz,ty)))+.00001;axis=ty<=tx&&ty<=tz?1:(tx<tz?0:2);continue;
   }
   double tx=((sx>0?x+1:x)-px)*ix,ty=((sy>0?y+1:y)-py)*iy,tz=((sz>0?z+1:z)-pz)*iz;
   int k=block(x,y,z);
   if(k!=0){
    double hh=k==21?.125:k==20?.5:k==5?.9375:1.;
    if(py-y<=hh||dy<0&&(y+hh-py)*iy<=Math.min(tx,tz)){
     if(py-y>hh){t+=(y+hh-py)*iy;axis=1;}
     if(hit!=null){hit[0]=x;hit[1]=y;hit[2]=z;hit[3]=k;hit[4]=axis;hit[5]=(int)(t*10000);}
     return true;
    }
   }
   if(tx<ty&&tx<tz){t+=tx+.00001;axis=0;}else if(tz<ty){t+=tz+.00001;axis=2;}else{t+=ty+.00001;axis=1;}
  }return false;
 }
 static void render(Path p,int w,int h,double ox,double oy,double oz,double fx,double fy,double fz,double fov)throws Exception{
  if(ox>=0&&ox<W&&oy>=0&&oy<256&&oz>=0&&oz<H&&block((int)ox,(int)oy,(int)oz)!=0)throw new IllegalArgumentException("Camera in terrain: "+p);
  double vx=fx-ox,vy=fy-oy,vz=fz-oz,len=Math.sqrt(vx*vx+vy*vy+vz*vz);final double x0=vx/len,y0=vy/len,z0=vz/len,rlen=Math.hypot(x0,z0),rx=-z0/rlen,rz=x0/rlen,ux=-x0*y0/rlen,uy=rlen,uz=-z0*y0/rlen;
  int[] frame=new int[w*h];double focal=w/2./Math.tan(Math.toRadians(fov/2));
  IntStream.range(0,h).parallel().forEach(j->{int[] hit=new int[6];for(int i=0;i<w;i++){
   double u=(i+.5-w/2.)/focal,v=(h/2.-j-.5)/focal,dx=x0+rx*u+ux*v,dy=y0+uy*v,dz=z0+rz*u+uz*v,n=Math.sqrt(dx*dx+dy*dy+dz*dz);dx/=n;dy/=n;dz/=n;
   double sky=Math.min(1,Math.max(0,.28+dy*1.9));int r=(int)(207-92*sky),g=(int)(219-70*sky),b=(int)(228-40*sky);
   if(cast(ox,oy,oz,dx,dy,dz,2400,hit)){
    int x=hit[0],y=hit[1],z=hit[2],k=hit[3],side=hit[4];double t=hit[5]/10000.,px=ox+dx*t,py=oy+dy*t,pz=oz+dz*t;
    double nx=side==0?-Math.signum(dx):0,ny=side==1?-Math.signum(dy):0,nz=side==2?-Math.signum(dz):0;
    double light=Math.max(0,SX*nx+SY*ny+SZ*nz);boolean shadow=light>.01&&cast(px+.02*nx,py+.02*ny,pz+.02*nz,SX,SY,SZ,150,null);
    double tint=(side==1?.78:side==0?.66:.70)+(shadow?.04:.28)*light;
    int seed=((x*73856093)^(y*19349663)^(z*83492791));double grain=1+((seed&15)-7)*.002;
    if(k==7||k==21)grain=1+((seed&7)-3)*.0009;int c=rgb[k];int face=side==1?1:0;
    if(tex!=null&&tex[k][face]!=null){int[] tt=tex[k][face];int u0=(int)Math.floor(16*(side==0?pz:px))&15,v0=(int)Math.floor(16*(side==1?pz:-py))&15;int tc=tt[v0*16+u0],ac=avg[k][face];double mix=Math.max(.12,Math.min(.95,1-t/280.));c=pix((int)((tc>>16)*mix+(ac>>16)*(1-mix)),(int)((tc>>8&255)*mix+(ac>>8&255)*(1-mix)),(int)((tc&255)*mix+(ac&255)*(1-mix)));}
    double fog=Math.min(.50,t*t/3900000.);
    r=(int)(((c>>16)&255)*tint*grain*(1-fog)+190*fog);g=(int)(((c>>8)&255)*tint*grain*(1-fog)+205*fog);b=(int)((c&255)*(tint+(shadow?.028:0))*grain*(1-fog)+218*fog);
   }frame[j*w+i]=pix(r,g,b);
  }});BufferedImage img=new BufferedImage(w,h,BufferedImage.TYPE_INT_RGB);img.setRGB(0,0,w,h,frame,0,w);ImageIO.write(img,"png",p.toFile());
 }
 public static void main(String[]args)throws Exception{a=Files.readAllBytes(Path.of(args[0]));rgb=java.util.Arrays.stream(colors.split(" ")).mapToInt(s->Integer.parseInt(s,16)).toArray();
 if(args.length>2)textures(args[2]);for(int y=0;y<256;y++)for(int z=0;z<H;z++)for(int x=0;x<W;x++)if(block(x,y,z)!=0)roofs[(z>>4)*80+(x>>4)]=y;
 Path d=Path.of(args[1]);render(d.resolve("TN01_Overview.png"),1600,900,271,203,933,660,127,394,76);
 render(d.resolve("TN01_Gate.png"),1440,810,817,163,483,875,148,344,78);
 render(d.resolve("TN01_Bridge.png"),1440,810,405,82,693,397,90,596,75);
 }
}

