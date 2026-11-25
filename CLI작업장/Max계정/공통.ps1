# Max 계정 공통 준비: 다른 스크립트가 . (점) 으로 불러 쓴다. 이 프로세스 안에서만 환경변수를 정한다.
# - CLAUDE_CONFIG_DIR = ~/.claude-max  (로그인 정보 .credentials.json 이 여기 저장되어 재부팅 뒤에도 유지)
# - 장기 토큰(1년, 장기토큰_설정.ps1 로 만든 것)이 있으면 그걸 우선 쓴다: 이 PC·이 Windows 사용자만 풀 수 있게 암호화되어 있음
$MaxDir = Join-Path $HOME ".claude-max"
$env:CLAUDE_CONFIG_DIR = $MaxDir
$MaxTokenFile = Join-Path $MaxDir "oauth_token.dpapi"
if (Test-Path $MaxTokenFile) {
  try {
    # 파일 끝 줄바꿈은 떼고 풀며, 복사 때 섞인 공백·줄바꿈은 토큰에서 지운다
    $sec = (Get-Content $MaxTokenFile -Raw).Trim() | ConvertTo-SecureString -ErrorAction Stop
    $env:CLAUDE_CODE_OAUTH_TOKEN = ([Runtime.InteropServices.Marshal]::PtrToStringBSTR([Runtime.InteropServices.Marshal]::SecureStringToBSTR($sec))) -replace '\s', ''
  } catch { Write-Warning "장기 토큰을 풀지 못했습니다(다른 사용자·PC에서 만든 것일 수 있음). 저장된 로그인으로 진행합니다." }
}

# 로그인 상태 요약: 반환 = @{ ok = $true/$false; text = "설명" }
function Get-MaxLoginState {
  if ($env:CLAUDE_CODE_OAUTH_TOKEN) { return @{ ok = $true; text = "장기 토큰 사용" } }
  $cred = Join-Path $MaxDir ".credentials.json"
  if (-not (Test-Path $cred)) { return @{ ok = $false; text = "로그인 안 됨: claude-max 창에서 /login" } }
  try {
    $o = (Get-Content $cred -Raw -Encoding UTF8 | ConvertFrom-Json).claudeAiOauth
    if ($o.refreshTokenExpiresAt) {
      $left = ([DateTimeOffset]::FromUnixTimeMilliseconds([int64]$o.refreshTokenExpiresAt).LocalDateTime - (Get-Date)).TotalDays
      if ($left -le 0) { return @{ ok = $false; text = "저장된 로그인 만료: claude-max 창에서 /login (또는 장기토큰_설정.ps1)" } }
      if ($left -le 5) { return @{ ok = $true; text = ("저장된 로그인 {0:N0}일 남음 — 곧 다시 로그인 필요, 장기토큰_설정.ps1 권장" -f $left) } }
      return @{ ok = $true; text = ("저장된 로그인({0}, {1:N0}일 남음)" -f $o.subscriptionType, $left) }
    }
    return @{ ok = $true; text = "저장된 로그인($($o.subscriptionType))" }
  } catch { return @{ ok = $true; text = "저장된 로그인(만료일 읽기 실패)" } }
}
