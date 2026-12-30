import sys; exec(open('검토/공.py',encoding='utf8').read())
def 평면(V,A,O,x0,x1,z0,z1,ys):
    """ys 각 높이의 짧은 이름 표"""
    N=names(V); ab={'air':'.','cave_air':'.','water':'~','lava':'L','stone':'s','andesite':'a','tuff':'t','dirt':'d','grass_block':'g','snow_block':'S','snow':'\'','packed_ice':'i','blue_ice':'I','blackstone':'b','basalt':'B','gravel':'v','coarse_dirt':'c'}
    for y in ys:
        print('Y',y,'X',x0,'~',x1)
        for z in range(z0,z1+1): print(z,' '.join(('*' if V[y-O[1],z-O[2],x-O[0]]!=A[y-O[1],z-O[2],x-O[0]] else ' ')+ab.get(N[y-O[1],z-O[2],x-O[0]],N[y-O[1],z-O[2],x-O[0]][:3]).ljust(3) for x in range(x0,x1+1)))
P,f,b,O,V,A,l=싣기('광7',15,15,10)
print('광7 가'); 평면(V,A,O,4050,4058,494,502,[-1,0,1,2])
print('광7 나'); 평면(V,A,O,4042,4050,514,522,[-14,-13,-12,-11])
print('광7 다'); 평면(V,A,O,4048,4060,513,524,[-11,-10,-9,-8,-7])
P,f,b,O,V,A,l=싣기('광3',15,15,10); print('광3'); 평면(V,A,O,1117,1125,2518,2526,[-6,-5,-4,-3])
P,f,b,O,V,A,l=싣기('광5',15,15,10); print('광5'); 평면(V,A,O,1086,1106,1230,1247,[41,42,43,44])
P,f,b,O,V,A,l=싣기('광10',15,15,10); print('광10'); 평면(V,A,O,2838,2856,1350,1362,[-3,-2,-1,0,1,2])
