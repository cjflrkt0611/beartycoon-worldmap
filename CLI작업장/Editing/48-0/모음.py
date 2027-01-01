import sys,glob; from PIL import Image
L=[f for a in sys.argv[2:] for f in glob.glob(a)]; L.sort(); I=Image.new('RGB',(1290,425*len(L)),(255,255,255)); [I.paste(Image.open(f),(0,i*425)) for i,f in enumerate(L)]; I.save(sys.argv[1],quality=86); print(len(L))
