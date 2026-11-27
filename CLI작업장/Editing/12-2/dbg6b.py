import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from m6lib import *
if __name__ == '__main__':
    V, keys = read_volume('M6', X0, Z0, X1, Z1, Y0, Y1); nm, solid, climb, water = classify(keys)
    S = solid[V]; L = climb[V]; Wt = water[V]
    box = (1660, 3720, 1830, 3812, 150, 262)
    R, st = reach(S, L, Wt, [(1744, 230, 3790)], box)
    print('닿는 칸', int(R.sum()), '설 자리', int(st.sum()))
    top = np.where(R.any(0), R.shape[0]-1-np.argmax(R[::-1], 0)+box[4], 0)
    cx, cz = 1748, 3792
    print('닿는 가장 높은 발 높이(0=없음)'); print('      '+' '.join(f'{x%1000:3d}' for x in range(cx-16, cx+17)))
    for z in range(cz-16, cz+17): print(z, ' '.join(f'{top[z-box[1], x-box[0]]:3d}' for x in range(cx-16, cx+17)))
    print('상자 안 닿는 최고', top.max(), np.argwhere(top == top.max())[:5]+[box[1], box[0]])
