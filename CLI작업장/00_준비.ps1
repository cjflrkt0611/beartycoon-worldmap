# 작업장 준비: 원본 월드를 작업장으로 복사하고, 원본과 기준 문서를 읽기 전용으로 잠근다.
$ErrorActionPreference = "Stop"
$root = "C:\Users\처리\Desktop\베어타이쿤 월드맵"
$ws   = "$root\CLI작업장"
$main = "$root\통합월드_W07\Minecraft\BearTycoon_W07_6000"
foreach ($d in "월드","Source","Editing","QA","Preview","산출물","백업","승인") { New-Item -ItemType Directory -Force "$ws\$d" | Out-Null }
if (-not (Test-Path "$ws\월드\BearTycoon_W07_6000\level.dat")) {
  robocopy $main "$ws\월드\BearTycoon_W07_6000" /E /COPY:DAT /R:1 /W:1 /NFL /NDL /NP | Out-Null
  if ($LASTEXITCODE -ge 8) { throw "월드 복사 실패" }
  "작업장 월드 복사 완료"
} else { "작업장 월드가 이미 있음 (복사 생략)" }
# 기존 공용 모듈을 작업장으로 복사(원본은 그대로)
robocopy "$root\통합월드_W07\Source" "$ws\Source\기존" /E /COPY:DAT /NFL /NDL /NP | Out-Null
# CLI 권한 설정 설치
New-Item -ItemType Directory -Force "$ws\.claude" | Out-Null
Copy-Item "$ws\claude_settings.json" "$ws\.claude\settings.json" -Force
"CLI 권한 설정 설치 완료"
# 원본 잠금
Get-ChildItem $main -Recurse -File | ForEach-Object { $_.IsReadOnly = $true }
Get-ChildItem "$root" -File -Filter "BearTycoon_*.md" | ForEach-Object { $_.IsReadOnly = $true }
"원본 월드·설정집 읽기 전용 설정 완료"
