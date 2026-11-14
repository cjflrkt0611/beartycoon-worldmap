# 나무 분석·클로드 인계 패키지

먼저 Claude_Tree_Handoff_KO.md를 읽고, 클로드에게 그 문서와 tree_assets.json, Tree_Catalog.png를 함께 전달하세요.

- Claude_Tree_Handoff_KO.md: 실측 분석, 형태 분류, 적용 기준, 복사해 사용할 지시문.
- Tree_Catalog.png: 실제 블록 좌표로 만든 6종 간이 도감. 게임 스크린샷이 아닙니다.
- Tree_Measurements.csv: 크기·블록 수·재료·원본 범위.
- tree_assets.json: 나무 6종의 원본 상대좌표와 전체 블록 상태, 높이별 구성.
- Source_Manifest.json: 원본 파일명·해시·버전 및 검수 결과.
- scripts/: 분석과 도감 생성 코드. numpy와 Pillow가 필요하며 tree_analyze.py는 사용자 Downloads 폴더의 해당 ZIP을 읽습니다. 원본 ZIP은 패키지에 재배포하지 않았습니다.

분석은 다운로드 폴더에 있던 일반·겨울 무료 샘플 2개를 읽어서 수행했습니다. 원본 ZIP과 월드는 수정하지 않았습니다. 명칭은 식물학적 수종이 아닌 형태 분류입니다. 적용 수치와 지역 추천은 시험용 제안이며 확정된 월드 설정이 아닙니다.
