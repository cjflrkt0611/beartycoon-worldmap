import sys; from PIL import Image; P='C:/Users/처리/Desktop/베어타이쿤 월드맵/CLI작업장/Preview/34-0/'
I=[Image.open(P+x) for x in sys.argv[2:]]; w,h=I[0].size; J=Image.new('RGB',(w,(h+4)*len(I)),'white'); [J.paste(i,(0,q*(h+4))) for q,i in enumerate(I)]; J.save(P+sys.argv[1])
