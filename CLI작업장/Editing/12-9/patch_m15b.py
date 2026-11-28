p = 'C:/Users/처리/Desktop/베어타이쿤 월드맵/CLI작업장/Source/12-9_M15_용암수로.py'
s = open(p, encoding='utf8').read()
def rep(a, b):
    global s
    assert a in s, a[:60]
    s = s.replace(a, b, 1)
rep("CAPES = [(1150, 'N', 14, 5.5, 31), (1163, 'S', 14, 5.0, 32), (1192, 'N', 14, 6.5, 33), (1210, 'S', 14, 5.0, 34), (1224, 'N', 11, 4.0, 35)]   # (가운데 x, 둑, 내민 길이, 반폭, 씨앗)",
    "# 보정 1차: 번갈음을 깨고(북·남·남·북·북), 하나는 짧게(7칸), 하나는 흐름 쪽으로 눕힘\nCAPES = [(1150, 'N', 12, 5.5, 31, 0.1), (1164, 'S', 14, 5.0, 32, -0.1), (1183, 'S', 7, 4.5, 36, 0.15), (1199, 'N', 13, 4.5, 33, 0.75), (1224, 'N', 10, 4.0, 35, 0.0)]   # (가운데 x, 둑, 내민 길이, 반폭, 씨앗, 눕힘)")
rep("    for xc, side, L, w, seed in CAPES:\n        n1 = C.noise((H, W), 4, seed, 2); n1 /= n1.std()\n        u = (xx - xc + 0.25 * (zz - 1095) * (1 if seed % 2 else -1) * 0.3) / w          # 살짝 비스듬히\n        prof = L * np.clip(1 - u * u, 0, 1) ** 0.6 + 1.2 * n1\n        dbank = (zz - 1081.5) if side == 'N' else (1109.5 - zz)                           # 둑에서의 거리",
    "    for xc, side, L, w, seed, lean in CAPES:\n        n1 = C.noise((H, W), 4, seed, 2); n1 /= n1.std()\n        dbank = (zz - 1081.5) if side == 'N' else (1109.5 - zz)                           # 둑에서의 거리\n        u = (xx - xc - lean * dbank) / w                                                 # 눕힘: 내밀수록 하류(동쪽)로\n        prof = L * np.clip(1 - u * u, 0, 1) ** 0.6 + 1.2 * n1")
rep("        while rock[:, xi].sum() > 0.5 * col_l.sum():", "        while rock[:, xi].sum() > 0.45 * col_l.sum():")
rep("    ok = mt['수로양끝_한덩어리'] and mt['양둑잇는암반'] == 0 and mt['수로폭_용암비율_최소'][0] >= 0.5 and newleak == 0",
    "    ok = mt['수로양끝_한덩어리'] and mt['양둑잇는암반'] == 0 and mt['수로폭_용암비율_최소'][0] >= 0.55 and newleak == 0")
rep("    print('작업본(12-9)의 M15 둘레가 기준과 같은 칸', int((B.V == S.V).sum()), '/', B.V.size)\n    assert (B.V == S.V).all(), '작업본의 이 상자가 기준과 다름(이미 적용됐는지 확인)'",
    "    print('작업본(12-9)의 M15 둘레가 기준과 같은 칸', int((B.V == S.V).sum()), '/', B.V.size)\n    if mode == 'apply': assert (B.V == S.V).all(), '작업본의 이 상자가 기준과 다름(이미 적용됐는지 확인)'\n    B.V[:] = S.V; B.V0[:] = S.V if mode == 'design' else B.V0")
rep("        if not pre.exists(): shutil.copy2(DST / REG, pre)", "        shutil.copy2(DST / REG, pre)")
open(p, 'w', encoding='utf8').write(s); print('ok')
