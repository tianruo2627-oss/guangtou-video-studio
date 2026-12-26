# AI 短视频全风格创作工作台 · Windows 一键安装脚本
# 功能：
# 1. 将全套 13 个技能装入 反重力（Antigravity）~/.gemini/config/skills（免重启生效），同时兼容 Claude Code / Codex；
# 2. 将工作台模板与公共素材包（pack/、templates/、scripts/）同步到 %USERPROFILE%\ai-video-studio（不覆盖已有密钥、node_modules 与下载库）；
# 3. 自动初始化空白 豆包配音配置.txt（如已存在则绝不覆盖）。

$ErrorActionPreference = "Stop"
$repoRoot = $PSScriptRoot
$skillsSrc = Join-Path $repoRoot "skills"
$studioHome = Join-Path $env:USERPROFILE "ai-video-studio"

if (-not (Test-Path $skillsSrc)) {
  Write-Error "未找到 skills 目录：$skillsSrc"
  exit 1
}

Write-Host "=== 1/3 安装全套 AI 技能 ==="
$targets = @(
  @{ Name = "反重力 (Antigravity)"; Path = (Join-Path $env:USERPROFILE ".gemini\config\skills") },
  @{ Name = "Claude Code";          Path = (Join-Path $env:USERPROFILE ".claude\skills") }
)

$codexRoot = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $env:USERPROFILE ".codex" }
if (Test-Path $codexRoot) {
  $targets += @{ Name = "Codex"; Path = (Join-Path $codexRoot "skills") }
}

$skillDirs = Get-ChildItem -Directory $skillsSrc
foreach ($t in $targets) {
  New-Item -ItemType Directory -Force -Path $t.Path | Out-Null
  foreach ($d in $skillDirs) {
    $dest = Join-Path $t.Path $d.Name
    if (Test-Path $dest) { Remove-Item -Recurse -Force $dest }
    Copy-Item -Recurse -Force $d.FullName $dest
  }
  Write-Host "[OK] 已安装 $($skillDirs.Count) 个技能到 $($t.Name)：$($t.Path)"
}

Write-Host ""
Write-Host "=== 2/3 同步工作台公共素材包与模板到 $studioHome ==="
New-Item -ItemType Directory -Force -Path $studioHome | Out-Null

# 若当前就在 $studioHome 里执行则跳过自身拷贝
$sameDir = ((Resolve-Path $repoRoot).Path.TrimEnd('\').ToLower() -eq (Resolve-Path $studioHome).Path.TrimEnd('\').ToLower())
if (-not $sameDir) {
  foreach ($sub in @("pack", "scripts")) {
    $srcSub = Join-Path $repoRoot $sub
    $dstSub = Join-Path $studioHome $sub
    if (Test-Path $srcSub) {
      if (Test-Path $dstSub) { Remove-Item -Recurse -Force $dstSub }
      Copy-Item -Recurse -Force $srcSub $dstSub
    }
  }

  # 同步 templates（保留目标目录里可能已经装好的 node_modules 与 out/）
  $tplSrc = Join-Path $repoRoot "templates"
  $tplDst = Join-Path $studioHome "templates"
  New-Item -ItemType Directory -Force -Path $tplDst | Out-Null
  foreach ($proj in Get-ChildItem -Directory $tplSrc) {
    $pDst = Join-Path $tplDst $proj.Name
    New-Item -ItemType Directory -Force -Path $pDst | Out-Null
    foreach ($item in Get-ChildItem -Path $proj.FullName) {
      if ($item.Name -in @("node_modules", "out")) { continue }
      $targetItem = Join-Path $pDst $item.Name
      if (Test-Path $targetItem) { Remove-Item -Recurse -Force $targetItem }
      Copy-Item -Recurse -Force $item.FullName $targetItem
    }
  }
  Write-Host "[OK] 公共素材包（pack/）、脚本（scripts/）与 Remotion 模板（templates/）已同步至：$studioHome"
} else {
  Write-Host "[SKIP] 当前已在 $studioHome 目录运行，无需重复拷贝。"
}

Write-Host ""
Write-Host "=== 3/3 初始化豆包配音配置模板（不覆盖已有配置） ==="
$ttsTpl = Join-Path $studioHome "pack\脚本\豆包配音配置.模板.txt"
$ttsDst = Join-Path $studioHome "豆包配音配置.txt"
if ((Test-Path $ttsTpl) -and -not (Test-Path $ttsDst)) {
  Copy-Item -Force $ttsTpl $ttsDst
  Write-Host "[NEW] 已生成空白豆包配音配置：$ttsDst（做 3D/动漫/墨线配音前用记事本填入即可）"
} elseif (Test-Path $ttsDst) {
  Write-Host "[KEEP] 检测到已有豆包配音配置，已保留原文件：$ttsDst"
}

$fixTpl = Join-Path $studioHome "pack\脚本\发音修正.模板.txt"
$fixDst = Join-Path $studioHome "发音修正.txt"
if ((Test-Path $fixTpl) -and -not (Test-Path $fixDst)) {
  Copy-Item -Force $fixTpl $fixDst
}

Write-Host ""
Write-Host "=========================================================="
Write-Host "安装全部完成！反重力（Antigravity）免重启立即生效。"
Write-Host "下次新开对话直接发送「带我做条视频」，即可弹窗点选全部 8 大风格！"
Write-Host ""
Write-Host "常用后续命令（按需执行）："
Write-Host "  1. 一键环境自检：         powershell -ExecutionPolicy Bypass -File `"$studioHome\scripts\check-env.ps1`""
Write-Host "  2. 拉取 Remotion 动画库： powershell -ExecutionPolicy Bypass -File `"$studioHome\scripts\fetch-remotion-libs.ps1`""
Write-Host "  3. 下载 1080p AI超分器：  powershell -ExecutionPolicy Bypass -File `"$studioHome\scripts\download-realesrgan.ps1`""
Write-Host "=========================================================="
