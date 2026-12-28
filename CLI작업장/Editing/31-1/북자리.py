import sys; sys.path[:0]=['../28-0','../26-0']; from 짓기 import *; from 마무리도구 import *
V,O=rd('_자리.npz'); X0,Y0,Z0=O; N=Nm(V); wd=N.end(('_log','_wood'))
print('통나무 단면(가로 x1360~1376, 세로 y 위→아래)')
for z in(2714,2724,2734,2746):
    print(z); 
    for y in range(6,-13,-1): print('%4d '%y+''.join('#' if wd[y-Y0,z-Z0,x-X0] else {'air':'.','cave_air':'.'}.get(NM[V[y-Y0,z-Z0,x-X0]],'+' if NM[V[y-Y0,z-Z0,x-X0]].endswith('leaves') else 'o') for x in range(1356,1382)))
s=np.s_[25:45,2700-Z0:2804-Z0,1338-X0:1450-X0]; print(collections.Counter(NM[V[s]].ravel().tolist()).most_common(40))
