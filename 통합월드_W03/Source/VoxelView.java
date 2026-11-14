import java.io.*;
import java.nio.file.*;
import java.awt.image.BufferedImage;
import javax.imageio.ImageIO;
import java.util.*;
import java.util.zip.*;
/** Offline pinhole camera; reads complete block columns decoded from the final region files. */
public class VoxelView {
    static final int W=1440,H=810;
    static Path cache; static byte[] islands; static int[] kind,tint,grass; static float[] levels;
    static int[][][][] tex; static final int N=375;
    static Cell[] cells=new Cell[N*N];static Map<Integer,byte[]> regions=new HashMap<>();
    static int intAt(byte[] b,int i){return ((b[i]&255)<<24)|((b[i+1]&255)<<16)|((b[i+2]&255)<<8)|(b[i+3]&255);}
    static class Cell{
        byte[] blocks;int max,bi;int[] ground=new int[256];boolean missing;
        Cell(int cx,int cz)throws Exception{
            int rx=cx/32,rz=cz/32,key=rx*12+rz;
            byte[] region=regions.get(key);
            if(region==null){
                Path file=cache.resolve(rx+"_"+rz+".bin");
                region=Files.exists(file)?Files.readAllBytes(file):new byte[0];regions.put(key,region);
            }
            if(region.length==0){missing=true;max=319;return;}
            int off=8*(cz%32*32+cx%32),loc=intAt(region,off),len=intAt(region,off+4);
            try(var stream=new InflaterInputStream(new ByteArrayInputStream(region,loc,len))){blocks=stream.readAllBytes();}
            bi=blocks.length-16;max=31+bi/512;
            for(int t=0;t<256;t++){
                int y=max;while(y>32){int id=id(t,y);if(id!=0&&kind[id]!=1&&kind[id]!=2)break;y--;}ground[t]=y;
            }
        }
        int id(int i,int y){if(y>max)return 0;if(y<32)return 1;return blocks[((y-32)*256+i)*2]&255;}
    }
    static Cell cell(int x,int z)throws Exception{
        int cx=x>>4,cz=z>>4,i=cz*N+cx;Cell c=cells[i];
        if(c==null){c=new Cell(cx,cz);cells[i]=c;}return c;
    }
    static void materials()throws Exception{
        try(var in=new DataInputStream(Files.newInputStream(cache.resolve("materials.bin")))){
            int n=in.readInt();kind=new int[n];tint=new int[n];levels=new float[n];grass=new int[n];tex=new int[n][2][5][];
            for(int i=0;i<n;i++){
                kind[i]=in.readInt();tint[i]=in.readInt();levels[i]=in.readFloat();grass[i]=in.readInt();
                for(int face=0;face<2;face++){
                    int[] base=new int[256];for(int k=0;k<256;k++){
                        int r=in.readUnsignedByte(),g=in.readUnsignedByte(),b=in.readUnsignedByte(),a=in.readUnsignedByte();
                        base[k]=(a<<24)|(r<<16)|(g<<8)|b;}
                    tex[i][face][0]=base;
                    for(int m=1;m<5;m++){
                        int size=16>>m;int[] mip=new int[size*size];
                        for(int k=0;k<mip.length;k++){int r=0,g=0,b=0,a=0,count=0;
                            for(int u=0;u<2;u++)for(int v=0;v<2;v++){
                                int c=tex[i][face][m-1][(2*(k/size)+v)*2*size+2*(k%size)+u];int alpha=c>>>24;a+=alpha;
                                r+=alpha*(c>>16&255);g+=alpha*(c>>8&255);b+=alpha*(c&255);count+=alpha;}
                            if(count!=0)mip[k]=(a/4<<24)|(r/count<<16)|(g/count<<8)|b/count;
                        }tex[i][face][m]=mip;
                    }
                }
            }
        }
        islands=Files.readAllBytes(cache.resolve("islands.bin"));
    }
    static int rgb(double r,double g,double b){return Math.min(255,(int)r)<<16|Math.min(255,(int)g)<<8|Math.min(255,(int)b);}
    static int mix(int a,int b,double t){
        return rgb((a>>16&255)*(1-t)+(b>>16&255)*t,(a>>8&255)*(1-t)+(b>>8&255)*t,(a&255)*(1-t)+(b&255)*t);
    }
    static int sky(double dy){
        double t=Math.max(0,Math.min(1,dy*2.2));
        return mix(0xc2d8e3,0x668fbd,Math.sqrt(t));
    }
    static double frac(double t){return t-Math.floor(t);}
    static int tintColor(int biome,int type){
        if(biome>=11&&biome<=15)return new int[]{0xce8338,0xc66032,0xbb603a,0xe8a547,0x9c9d52}[biome-11];
        if(type==2)return biome==3||biome==2?0x83ae93:biome==7?0x83a863:0x83b663;
        return biome==3||biome==2?0x9ab897:biome==6?0xb6b478:biome==7?0x93ad74:0x9ac966;
    }
    static double px,py,pz;static int rd;static int[] counts=new int[12],xmin=new int[12],xmax=new int[12];static long missing=0;
    static int trace(double dx,double dy,double dz,int col)throws Exception{
        double t=0,sx=dx>=0?1:-1,sy=dy>=0?1:-1,sz=dz>=0?1:-1;
        double invx=1/Math.max(1e-15,Math.abs(dx)),invy=1/Math.max(1e-15,Math.abs(dy)),invz=1/Math.max(1e-15,Math.abs(dz));
        double limit=rd*16/Math.max(.01,Math.hypot(dx,dz));int face=1;double ex=px,ey=py,ez=pz;
        while(t<limit){
            int x=(int)Math.floor(ex),y=(int)Math.floor(ey),z=(int)Math.floor(ez);
            if(y>319||y<32||x<0||z<0||x>=6000||z>=6000)break;
            Cell c=cell(x,z);if(c.missing){missing++;break;}
            double tx=((sx>0?x+1-ex:ex-x)*invx),tz=((sz>0?z+1-ez:ez-z)*invz),ty=((sy>0?y+1-ey:ey-y)*invy);
            if(y>c.max){
                tx=(sx>0?(x|15)+1-ex:ex-(x&~15))*invx;tz=(sz>0?(z|15)+1-ez:ez-(z&~15))*invz;
                ty=dy<0?(ey-(c.max+1))*invy:1e20;
            }else{
                int idx=(z&15)*16+(x&15),id=c.id(idx,y);
                if(id!=0){
                    double end=Math.min(tx,Math.min(ty,tz)),inc=0;int f=face;
                    if(kind[id]==4 && ey-y>levels[id]+.00001){
                        inc=dy<0?(ey-y-levels[id])*invy:1e20;f=1;
                    }else if(kind[id]==2){
                        double a=-(ex-x-(ez-z))/(dx-dz),b=(1-(ex-x)-(ez-z))/(dx+dz);
                        inc=Math.min(a>=-1e-5?a:1e20,b>=-1e-5?b:1e20);f=0;
                    }else if(kind[id]==5){
                        if(Math.abs(ex-x-.5)>.18&&Math.abs(ez-z-.5)>.18)inc=1e20;
                    }
                    if(inc<=end+.00001){
                        double mx=ex+dx*inc,my=ey+dy*inc,mz=ez+dz*inc;
                        double u=f==0?frac(mz):frac(mx),v=f==1?frac(mz):1-frac(my);
                        if(kind[id]==2)u=frac(mx);
                        int mip=Math.max(0,Math.min(4,(int)(Math.log(Math.max(1,t/65))/Math.log(2))));
                        int size=16>>mip;
                        int argb=tex[id][f==1?1:0][mip][Math.min(size-1,(int)(v*size))*size+Math.min(size-1,(int)(u*size))];
                        if(kind[id]==1||((argb>>>24)>(kind[id]==2||kind[id]==3?63:8))){
                            int biome=c.blocks[c.bi+(z%16/4)*4+x%16/4]&255;double shade=f==1?1.03:f==0?(dx<0?.85:.72):(dz<0?.91:.78);
                            int rr=argb>>16&255,gg=argb>>8&255,bb=argb&255;
                            if(tint[id]!=0 && (grass[id]==0||f==1)){
                                int tintc=tintColor(biome,tint[id]);rr=rr*(tintc>>16&255)/255;gg=gg*(tintc>>8&255)/255;bb=bb*(tintc&255)/255;}
                            int color=rgb(rr*shade,gg*shade,bb*shade);
                            if(kind[id]==1){
                                double depth=Math.min(1,Math.max(0,(y-c.ground[idx])/15.0));double wave=(Math.sin(mx*.31+mz*.45)+Math.sin(mz*.61-mx*.19))/2;
                                color=mix(0x60aab0,0x306b96,depth*.86);color=mix(color,0xb5d2dc,Math.min(.34,.02+.12*Math.pow(1-Math.abs(dy),8)+.028*wave));
                            }
                            if(kind[id]!=1&&t<360){
                                double shadeSum=0;
                                for(int n=1;n<=16;n*=2){
                                    int txs=x-n,tzs=z-(n*3/4+1);
                                    if(txs<0||tzs<0)continue;
                                    Cell sc=cell(txs,tzs);
                                    if(!sc.missing && sc.ground[(tzs&15)*16+(txs&15)]>my+n*.90+.5)shadeSum+=.067;
                                }
                                color=mix(color,0x273947,shadeSum);
                            }
                            double r=Math.max(0,Math.min(1,(t/limit-.72)/.28));
                            double fog=.23*Math.min(1,t/limit)+(1-.23*Math.min(1,t/limit))*r*r*(3-2*r);
                            if(fog<.965&&kind[id]!=1&&x>=2490&&x<4920&&z>=3830&&z<4900){
                                int k=islands[(z-3830)*2430+x-2490]&255;
                                if(k>0){counts[k]++;xmin[k]=Math.min(xmin[k],col);xmax[k]=Math.max(xmax[k],col);}}
                            return mix(color,sky(Math.min(0,dy)),fog);
                        }
                    }
                }
            }
            double jump=Math.min(tx,Math.min(tz,ty));face=jump==ty?1:jump==tx?0:2;
            t+=Math.max(0,jump)+.00001;ex=px+dx*t;ey=py+dy*t;ez=pz+dz*t;
        }
        return sky(dy);
    }
    public static void main(String[] a)throws Exception{
        cache=Path.of(a[0]);materials();px=Double.parseDouble(a[1]);py=Double.parseDouble(a[2]);pz=Double.parseDouble(a[3]);
        double angle=Math.toRadians(Double.parseDouble(a[4])),pitch=Math.toRadians(Double.parseDouble(a[5])),
          fov=Math.tan(Math.toRadians(Double.parseDouble(a[6]))*.5);rd=Integer.parseInt(a[7]);
        double ax=Math.sin(angle),az=Math.cos(angle),cp=Math.cos(pitch),sp=Math.sin(pitch);
        BufferedImage out=new BufferedImage(W,H,BufferedImage.TYPE_INT_RGB);
        Arrays.fill(xmin,W);Arrays.fill(xmax,-1);
        for(int j=0;j<H;j++)for(int i=0;i<W;i++){
            double u=(2*(i+.5)/W-1)*fov,v=(1-2*(j+.5)/H)*fov*H/W;
            double xx=ax*(cp-v*sp)-az*u,zz=az*(cp-v*sp)+ax*u,yy=sp+v*cp,inv=1/Math.sqrt(xx*xx+zz*zz+yy*yy);
            out.setRGB(i,j,trace(xx*inv,yy*inv,zz*inv,i));
        }
        ImageIO.write(out,"PNG",new File(a[8]));
        for(int i=8;i<=11;i++)System.out.println(i+" "+counts[i]+" "+xmin[i]+" "+xmax[i]);
        System.out.println("missing "+missing);
    }
}
