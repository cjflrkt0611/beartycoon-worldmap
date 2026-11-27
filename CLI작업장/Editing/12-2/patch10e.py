s = open('M10b.py', encoding='utf8').read()
s = s.replace("'작은안': dict(bay=290, cape=130,", "'작은안': dict(bay=340, cape=160,")
s = s.replace("def design(d, D1, tag):\n    P_ = PLAN[tag];", "def design(d, D1, tag, seed=None):\n    P_ = dict(PLAN[tag]);\n    if seed is not None: P_['seed'] = seed\n")
s = s.replace("        Dz = design(d, D1, tag); o, R0, R1 = stats(d, D1, Dz, tag)", """        # 만·곶이 둘레에 고루 생기는 잡음 씨앗 고르기(30° 부채꼴 12개 중 경계가 60칸 넘게 움직인 개수가 가장 많은 것)
        best = None
        for sd in range(31, 31+14*7, 7):
            Dz = design(d, D1, tag, sd); ID = Dz['ID']; _, Ra = roundness(Dz['B'] == ID['pale_garden']); rb, Rb = roundness(Dz['B2'] == ID['pale_garden'])
            mv = np.abs(Rb-Ra).reshape(12, 15).max(1); sc = (int((mv >= 60).sum()), rb['반지름변동'])
            if best is None or sc > best[0]: best = (sc, sd)
        print(tag, '고른 씨앗', best)
        Dz = design(d, D1, tag, best[1]); o, R0, R1 = stats(d, D1, Dz, tag); o['잡음씨앗'] = best[1]; o['경계가_60칸넘게_움직인_부채꼴_12중'] = best[0][0]""")
open('M10b.py', 'w', encoding='utf8').write(s)
