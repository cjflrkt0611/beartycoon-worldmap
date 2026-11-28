p = 'C:/Users/처리/Desktop/베어타이쿤 월드맵/CLI작업장/Source/12-9_M10_화산평지.py'
s = open(p, encoding='utf8').read()


def rep(a, b, n=1):
    global s
    assert a in s, a[:60]
    s = s.replace(a, b, n)


rep("                if dy >= 1: t3 |= kk == 3", "                t3 |= kk == 3                       # 지면 아래 3칸~위 4칸의 나무(묻힌 줄기 포함)")
s = s.replace("기준지도2.npz", "기준지도3.npz")
rep("    T[bA == 'pale_garden'] = 0.208; T[bA == 'windswept_hills'] = 0.14; T[bA == 'meadow'] = 0.19",
    "    T[bA == 'pale_garden'] = 0.235; T[bA == 'windswept_hills'] = 0.14; T[bA == 'meadow'] = 0.19")
rep("    T = T * np.where(bA == 'pale_garden', 0.5 + 0.5 * np.clip(drock / 12.0, 0, 1), 1.0)",
    "    T = T * np.where(bA == 'pale_garden', 0.55 + 0.45 * np.clip(drock / 8.0, 0, 1), 1.0)")
# 이번에 바뀔 것이 없는 리전이 작업본에 남아 있으면 기준으로 되돌린다(옛 적용이 남지 않게)
rep("        if not need[z0 - OZ:z1 - OZ, x0 - OX:x1 - OX].any() and not bfinal[(z0 - OZ) // 4:(z1 - OZ + 3) // 4, (x0 - OX) // 4:(x1 - OX + 3) // 4].any(): continue",
    "        if not need[z0 - OZ:z1 - OZ, x0 - OX:x1 - OX].any() and not bfinal[(z0 - OZ) // 4:(z1 - OZ + 3) // 4, (x0 - OX) // 4:(x1 - OX + 3) // 4].any():\n            if (DST / n).exists() and C.sha(DST / n) != C.sha(src):\n                shutil.copy2(src, DST / n); print(n, '바뀔 것 없음 → 기준으로 되돌림', flush=True)\n                hf.write(n + chr(9) + C.sha(DST / n) + chr(9) + '기준으로 되돌림(변경 없음)' + chr(9) + time.strftime('%Y-%m-%d %H:%M:%S') + chr(10))\n            continue")
open(p, 'w', encoding='utf8').write(s)
p = 'C:/Users/처리/Desktop/베어타이쿤 월드맵/CLI작업장/Source/12-9_M10_검사.py'
s = open(p, encoding='utf8').read()
s = s.replace("기준지도2.npz", "기준지도3.npz")
rep("                rs['나무 밑 3칸 안 변경'] += int((d & t3).sum())", "                rs['나무 밑 3칸 안 변경'] += int((d & t3).sum())\n                if (d & t3).any(): print('   나무 밑 변경', [(int(x_ + cx * 16), int(y_ - 64), int(z_ + cz * 16)) for y_, z_, x_ in zip(*np.nonzero(d & t3))][:6])")
rep("    changed = [n for n, r in regs.items() if r.get('바뀐 블록', 0) or r.get('바이옴 바뀐 4×4×4칸', 0)]",
    "    changed = [n for n, r in regs.items() if r.get('바뀐 블록', 0) or r.get('바이옴 바뀐 4×4×4칸', 0)]\n    for n, r in regs.items():\n        if n not in changed and (ED / ('바뀐칸_' + n[:-4] + '.npz')).exists():\n            np.savez_compressed(ED / ('바뀐칸_' + n[:-4] + '.npz'), x=np.zeros(0, np.int32), y=np.zeros(0, np.int16), z=np.zeros(0, np.int32), 전=np.zeros(0, str), 후=np.zeros(0, str)); print(n, '바뀐 칸 0 → 옛 목록을 빈 목록으로 덮어씀')")
open(p, 'w', encoding='utf8').write(s)
print('ok')
