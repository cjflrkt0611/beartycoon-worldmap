from 공 import *
L=['별채언덕','둘레_북둑','둘레_동물가','둘레_서언덕','둘레_마무리']
b=(1600,1976,4400,4840,-35,95); O=(b[0],b[4],b[2]); X0,Y0,Z0=O
def two():
    V=rdw(*b); A=put(V.copy(),O,L[::-1],'b'); return A,V
E_=lambda W:(TT['air']|TT['plant'])[W]
def P(q): return [(int(a[2]+X0),int(a[0]+Y0),int(a[1]+Z0)) for a in q]
