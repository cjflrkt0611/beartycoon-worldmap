"""(읽기만) 의심 자리 칸 값"""
from cm import *
w=World(3,'후'); v=World(3,'전')
for y in range(98,110): print(y,[(w.k(x,y,z) or '')[:22] for x,z in((3089,3290),(3088,3291),(3089,3291),(3090,3291),(3089,3292))],'|전',(v.k(3089,y,3290) or '')[:20],(v.k(3089,y,3291) or '')[:20])
w=World(8,'후'); print([(z,y,w.k(3151,y,z)[:40]) for z in(3033,3034,3035) for y in(110,111,112,113,114)])
w=World(6,'후'); print([w.k(3013,y,3232)[:30] for y in range(94,99)])
w=World(4,'후'); print([(x,z,w.k(x,126,z)[:60]) for x in(3221,3222,3223) for z in(3224,3225,3226)])
