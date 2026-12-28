from 도구 import *; import 그림도구; 그림도구.CAVE=True
f=sys.argv[1]; V,O=rd(f); L=json.loads(sys.argv[2]); eyes(V,O,[(a,tuple(b),tuple(c),d) for a,b,c,d in L],sys.argv[3])
