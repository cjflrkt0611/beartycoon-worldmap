from 학원눈 import *
k=int(sys.argv[1]); TAG=sys.argv[3] if len(sys.argv)>3 else ''; fs=sys.argv[2].split(','); b=box(); O=(b[0],b[4],b[2]); V=put(rdw(*b),O,fs); show(V,O,f'_학원후{TAG}{k}.png',range(k*2,k*2+2))
if k==0: topmap(V,O,'_학원위후.png',3,50)
