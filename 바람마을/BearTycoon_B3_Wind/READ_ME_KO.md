# 바람마을 B3 — Minecraft Java Edition26.2

1. ZIP을 모두 압축 해제한다.
2. Minecraft/BearTycoon_B3_Wind 폴더를 Minecraft saves 폴더에 복사한다. level.dat와dimensions폴더가 바로 들어 있는 실제 월드 폴더다.
3. Java Edition26.2에서BearTycoon_B3_Wind를 연다. 스폰X260 Y73 Z1500, 크리에이티브 모드다.
4. Preview/B3_Top_Map.png에서노란색A(SOUTH), 청록색B(SE)를 확인한다. 각각계곡에서자기정상까지독립진입로다. 9×9지도도 포함했다.

## 파일

Minecraft:실제월드. Preview:실제제작데이터미리보기. WorldPainter:지반.world와전체재현소스/입력스냅샷. QA:원시검사로그와26.2로더/충돌검사소스. 설정표:B3_Settings_and_Results_KO.md.

## 재현

Python(numpy/scipy/Pillow/matplotlib)으로WorldPainter/build_b3.py → check_routes.py → validate_independent.py → write_world.py순서. 포함된B1스냅샷과baseline_geometry.py를입력으로사용하므로B1원본을별도로구할필요가없다. write_world.py는독립재현용전체출력이다. 이번실제작업은patch_from_b2.py로B2작업본의변경청크만갱신했으며, 이증분스크립트를재사용하려면B2작업디렉터리도필요하다.

WorldPainter2.27.1의wpscript에create_world.js와WorldPainter폴더의절대경로를인자로주면지반.world를다시저장한다. 지형생성이완료된뒤실행해야한다. .world에는언더컷을표현할수없으므로굴착통로·다리·계단·고정수목을같게재현하려면네이티브후처리가필수다. DataVersion만강제변경하지않는다.

검수는WorldPainter/validate_world.py및QA의Java소스와원시로그를참고한다. 실제그래픽클라이언트보행검수와는구분한다. 건축물과전체맵통합은아직미완료다.
