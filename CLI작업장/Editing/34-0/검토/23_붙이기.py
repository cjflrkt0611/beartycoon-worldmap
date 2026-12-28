import sys; from PIL import Image; P='C:/Users/처리/Desktop/베어타이쿤 월드맵/CLI작업장/Preview/34-0/'
f=sys.argv[2:]; I=[Image.open(P+x) for x in f]; w,h=I[0].size; J=Image.new('RGB',(w*2+4,(h+4)*((len(I)+1)//2)),'white'); [J.paste(i,((q%2)*(w+4),(q//2)*(h+4))) for q,i in enumerate(I)]; J.save(P+sys.argv[1])
