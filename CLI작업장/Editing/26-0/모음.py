import sys; from 공통 import *
b, n, *k = sys.argv[1:]; grid_im([Image.open(PV/f'{b}_{n}_{i}.png') for i in k]).save(PV/f'{b}_{n}_모음{k[0]}.png')
