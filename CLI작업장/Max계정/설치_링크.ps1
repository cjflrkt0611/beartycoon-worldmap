# Max 계정 CLI 전용 설정 폴더(~/.claude-max)를 만들고, 하네스는 ~/.claude 원본을 가리키게 한다.
# 여러 번 실행해도 된다(있는 링크는 건너뛰고, 끊긴 링크만 다시 만든다). 관리자 권한 필요 없음.
#   - 폴더: 정션(mklink /J)      → 스킬 각각, hooks, 프로젝트 메모리
#   - CLAUDE.md: @import 한 줄  → 원본을 그대로 불러옴
#   - settings.json: 하드링크   → 같은 파일(한쪽 고치면 양쪽). 끊기면 이 스크립트가 다시 건다
# 로그인 정보(.credentials.json, .claude.json)와 대화 기록(projects/*.jsonl)은 따로 둔다.
$ErrorActionPreference = "Stop"
$src = Join-Path $HOME ".claude"
$dst = Join-Path $HOME ".claude-max"
New-Item -ItemType Directory -Force $dst | Out-Null
$report = @()

function Set-Junction($link, $target) {
  if (Test-Path $link) {
    $it = Get-Item $link -Force
    if ($it.LinkType -eq "Junction" -and ($it.Target -join "") -eq $target) { return "있음  $link" }
    if ($it.LinkType -eq "Junction") { cmd /c rmdir "$link" | Out-Null }
    else { return "건너뜀(실제 폴더가 있음, 손으로 확인) $link" }
  }
  New-Item -ItemType Directory -Force (Split-Path $link) | Out-Null
  cmd /c mklink /J "$link" "$target" | Out-Null
  return "만듦  $link -> $target"
}

# 1) CLAUDE.md: 원본 불러오기
$imp = "@~/.claude/CLAUDE.md`n"
$cm = Join-Path $dst "CLAUDE.md"
if (-not (Test-Path $cm) -or (Get-Content $cm -Raw) -ne $imp) { [IO.File]::WriteAllText($cm, $imp, (New-Object Text.UTF8Encoding $false)); $report += "만듦  CLAUDE.md (@import)" } else { $report += "있음  CLAUDE.md" }

# 2) 스킬: 직접 만든 것만(계정별 동기화 폴더 synced 제외)
Get-ChildItem (Join-Path $src "skills") -Directory | Where-Object { $_.Name -ne "synced" } | ForEach-Object {
  $report += Set-Junction (Join-Path $dst "skills\$($_.Name)") $_.FullName
}

# 3) 훅
$report += Set-Junction (Join-Path $dst "hooks") (Join-Path $src "hooks")

# 4) settings.json: 하드링크
$ss = Join-Path $src "settings.json"; $ds = Join-Path $dst "settings.json"
$same = $false
if (Test-Path $ds) {
  $links = (fsutil hardlink list $ss) 2>$null
  $same = [bool]($links | Where-Object { $_ -match "\\\.claude-max\\settings\.json$" })
}
if ($same) { $report += "있음  settings.json (하드링크)" }
else {
  if (Test-Path $ds) { Move-Item $ds "$ds.끊김_$(Get-Date -Format yyyyMMdd_HHmmss)" -Confirm:$false }
  cmd /c mklink /H "$ds" "$ss" | Out-Null
  $report += "만듦  settings.json (하드링크)"
}

# 5) 프로젝트 메모리(이 프로젝트 두 폴더: 루트, CLI작업장)
Get-ChildItem (Join-Path $src "projects") -Directory | Where-Object { $_.Name -like "C--Users----Desktop----------*" } | ForEach-Object {
  $mem = Join-Path $_.FullName "memory"
  if (-not (Test-Path $mem)) { New-Item -ItemType Directory -Force $mem | Out-Null }
  $report += Set-Junction (Join-Path $dst "projects\$($_.Name)\memory") $mem
}

$report
"완료: $dst"
