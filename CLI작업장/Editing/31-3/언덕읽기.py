"""산들바람 언덕(로비 고원) 정본 상자를 읽어 _언덕.npz(uint16) 로. 정본은 읽기만"""
import sys,time,json; sys.path[:0]=['../28-0','../26-0']; from 짓기 import *; t=time.time()
X0,X1,Z0,Z1,Y0,Y1=2560,3960,2540,3960,-64,190
V=np.empty((Y1-Y0,Z1-Z0,X1-X0),np.uint16)
for z in range(Z0,Z1,355):
    for x in range(X0,X1,350): V[:,z-Z0:z-Z0+355,x-X0:x-X0+350]=C.load_box(Path(L.AR),x,min(x+350,X1),z,min(z+355,Z1),Y0,Y1)
print(V.shape,int(V.max()),len(io.REG.names),round(time.time()-t,1)); np.save('_언덕.npy',V); json.dump(io.REG.keys,open('_언덕_이름.json','w')); print(round(time.time()-t,1))
