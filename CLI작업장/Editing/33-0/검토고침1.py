from 도구 import *
OUT=[]
def fix(box,F,name):
    A=rdw(*box); O=(box[0],box[4],box[2]); B=Bd(A,O); 
    for x,y,z,n in F: print(name,(x,y,z),B.g(x,y,z),'→',n); B.s(x,y,z,n)
    lst('합_'+name,A,B.V,O)
fix((3110,3150,3225,3260,80,110),[(3128,91,3243,'air')],'고침_분수')
fix((850,880,1080,1110,20,60),[(865,40,1095,'air')],'고침_신전')
fix((5125,5160,2340,2390,120,140),[(5145,131,2351,'grass_block'),(5144,131,2352,'grass_block'),(5144,130,2352,'dirt'),(5144,131,2353,'grass_block'),(5143,131,2354,'grass_block'),(5142,131,2355,'grass_block'),(5142,131,2356,'grass_block'),(5133,131,2380,'dirt')],'고침_물길')
b=(1315,1345,2725,2750,0,60); V=rdw(*b); n=names(V)
for y in range(12,26): print(y,[(''.join('~' if n[y,z-2725,x-1315]=='water' else '.' if n[y,z-2725,x-1315]=='air' else '#' for x in range(1318,1340))) for z in range(2734,2742)])
