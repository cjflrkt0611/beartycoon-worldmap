from PIL import Image; P='C:/Users/처리/Desktop/베어타이쿤 월드맵/CLI작업장/Preview/34-0/'; I=Image.open(P+'검토_맨흙지도.png'); X0,Z0=4090,1250
def c(n,x0,x1,z0,z1,s): I.crop((x0-X0,z0-Z0,x1-X0,z1-Z0)).resize(((x1-x0)*s,(z1-z0)*s),0).save(P+n)
c('검토_맨흙_서.png',4150,4450,1680,2100,4); c('검토_맨흙_남동.png',5250,5640,2230,2620,4); c('검토_맨흙_남서.png',4120,4520,2060,2620,3)
