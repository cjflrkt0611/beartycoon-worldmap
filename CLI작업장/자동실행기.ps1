# 베어타이쿤 CLI 자동 실행기 — 이 창을 열어 두면 큐 폴더의 작업을 순서대로 처리한다.
# 허용 동작은 두 가지뿐:
#   큐\<id>__cli.txt       : 내용을 프롬프트로 새 CLI 세션 실행
#   큐\<id>__cli-cont.txt  : 직전 CLI 세션을 이어서 실행
#   큐\<id>__반영.txt      : 승인\승인_리전.txt 의 리전만 원본에 반영 (반영.ps1)
# 그 밖의 파일은 무시한다. 종료: 이 창에서 Ctrl+C
$ErrorActionPreference = "Continue"
$ws = "C:\Users\처리\Desktop\베어타이쿤 월드맵\CLI작업장"
Set-Location $ws
foreach ($d in "큐","로그","완료") { New-Item -ItemType Directory -Force "$ws\$d" | Out-Null }
$OutputEncoding = New-Object System.Text.UTF8Encoding $false
[Console]::OutputEncoding = $OutputEncoding
# 이 PC의 CLI 셸은 PowerShell이므로 PowerShell(...) 규칙이 실제로 적용된다. Bash(...)는 Git Bash 환경 대비용.
# 파일 복사·삭제 cmdlet(Copy-Item/Remove-Item)은 넣지 않는다: 읽기 전용 원본도 -Force로 덮어쓸 수 있기 때문. 복사는 파이썬으로 한다.
$allowed = @("Read","Edit","Write","Glob","Grep","TodoWrite",
  "PowerShell(python:*)","PowerShell(py:*)","PowerShell(python3:*)",
  "PowerShell(Get-ChildItem:*)","PowerShell(Get-Content:*)","PowerShell(Get-Item:*)","PowerShell(Test-Path:*)","PowerShell(New-Item -ItemType Directory:*)",
  "Bash(python:*)","Bash(py:*)","Bash(python3:*)","Bash(ls:*)","Bash(mkdir:*)")
$flags = @("-p","--permission-mode","acceptEdits","--verbose","--output-format","stream-json","--allowedTools") + $allowed
# 사전 점검: 파이썬·numpy·Pillow가 없으면 CLI를 띄우지 않는다
function Test-Python {
  & python -c "import numpy, PIL" 2>$null
  return ($LASTEXITCODE -eq 0)
}
"자동 실행기 시작 $(Get-Date)  (큐: $ws\큐)"
while ($true) {
  "대기 중 $(Get-Date -Format 'HH:mm:ss')" | Set-Content "$ws\로그\_상태.txt" -Encoding UTF8
  $job = Get-ChildItem "$ws\큐" -File -Filter "*__*.txt" | Sort-Object Name | Select-Object -First 1
  if (-not $job) { Start-Sleep -Seconds 10; continue }
  $id, $kind = $job.BaseName -split "__", 2
  $log = "$ws\로그\$id.log"
  "실행 중 $id ($kind) $(Get-Date -Format 'HH:mm:ss')" | Set-Content "$ws\로그\_상태.txt" -Encoding UTF8
  "[$(Get-Date -Format 'HH:mm:ss')] $id 시작 ($kind)"
  $code = -1; if (Test-Path $log) { Remove-Item $log }
  try {
    switch ($kind) {
      "cli" {
        if (-not (Test-Python)) { "사전 점검 실패: python/numpy/Pillow 없음. CLI를 실행하지 않음." | Set-Content $log -Encoding UTF8; $code = 90; break }
        $p = "CLAUDE.md 규칙을 반드시 지켜라.`n`n" + (Get-Content $job.FullName -Raw -Encoding UTF8)
        # stream-json: 진행 중에도 로그에 한 줄씩 쌓인다. 최종 보고는 마지막 "result" 줄.
        $p | & claude @flags 2>&1 | ForEach-Object { Add-Content -Path $log -Value "$_" -Encoding UTF8 }
        $code = $LASTEXITCODE }
      "cli-cont" {
        if (-not (Test-Python)) { "사전 점검 실패: python/numpy/Pillow 없음. CLI를 실행하지 않음." | Set-Content $log -Encoding UTF8; $code = 90; break }
        $p = Get-Content $job.FullName -Raw -Encoding UTF8
        $p | & claude --continue @flags 2>&1 | ForEach-Object { Add-Content -Path $log -Value "$_" -Encoding UTF8 }
        $code = $LASTEXITCODE }
      "반영" {
        & powershell -ExecutionPolicy Bypass -File "$ws\반영.ps1" *> $log
        $code = $LASTEXITCODE }
      default { "알 수 없는 작업 종류: $kind (무시)" | Set-Content $log -Encoding UTF8 }
    }
  } catch { $_ | Out-String | Add-Content $log -Encoding UTF8 }
  Move-Item $job.FullName "$ws\완료\$($job.Name)" -Force
  "$id 종료 코드=$code $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')" | Add-Content "$ws\로그\_완료목록.txt" -Encoding UTF8
  "[$(Get-Date -Format 'HH:mm:ss')] $id 끝 (코드 $code)"
}
