# AI 短视频全风格创作工作台 · 统一一键环境自检脚本
$ErrorActionPreference = "Continue"
$root = Split-Path -Parent $PSScriptRoot

Write-Host "=========================================================="
Write-Host "  AI 短视频全风格创作工作台 · 统一环境自检"
Write-Host "  工作台根目录：$root"
Write-Host "=========================================================="
Write-Host ""

Write-Host "-- 1. 基础运行时（Python / Node / FFmpeg） --"
$pyExe = if (Get-Command python -ErrorAction SilentlyContinue) { "python" } elseif (Get-Command python3 -ErrorAction SilentlyContinue) { "python3" } else { $null }
$pyVer = if ($pyExe) { & $pyExe --version 2>&1 } else { $null }
$nodeVer = & node -v 2>$null
$npmVer = & npm.cmd -v 2>$null
$ffmpegHit = Get-Command ffmpeg -ErrorAction SilentlyContinue

Write-Host ("[Python]    {0}" -f ($(if ($pyVer) { "OK ($pyVer)" } else { "缺失 -> 请安装 Python 3.8+" })))
Write-Host ("[Node.js]   {0}" -f ($(if ($nodeVer) { "OK ($nodeVer) / npm v$npmVer" } else { "可选（仅 Remotion 风格需要）-> 安装 Node.js 18+" })))
Write-Host ("[FFmpeg]    {0}" -f ($(if ($ffmpegHit) { "OK ($($ffmpegHit.Source))" } else { "缺失 -> 建议安装 FFmpeg 并加入系统 PATH" })))

Write-Host ""
Write-Host "-- 2. Python 渲染与配音依赖（3D / 墨线 / 动漫 / 外星人） --"
if ($pyExe -and (Test-Path (Join-Path $root "pack\脚本\check_env.py"))) {
  $env:PACK = Join-Path $root "pack"
  & $pyExe (Join-Path $root "pack\脚本\check_env.py")
} else {
  Write-Host "[跳过] 未找到 Python 或 pack\脚本\check_env.py"
}

Write-Host ""
Write-Host "-- 3. Remotion 双工程状态（Vibe 知识大赏 / 黑金 HUD 动态视频） --"
foreach ($proj in @("vibe-knowledge", "hud-motion-video")) {
  $pPath = Join-Path $root "templates\$proj"
  $nm = Join-Path $pPath "node_modules"
  $status = if (Test-Path $nm) { "OK (node_modules 已就绪)" } else { "未安装依赖 -> cd templates\$proj; npm.cmd install" }
  Write-Host ("[模板] {0,-18} {1}" -f $proj, $status)
}

$libDir = Join-Path $root "remotion-libraries"
$sfxDir = Join-Path $root "remotion-sfx"
$libCount = if (Test-Path $libDir) { (Get-ChildItem -Directory $libDir).Count } else { 0 }
$sfxCount = if (Test-Path $sfxDir) { (Get-ChildItem -Directory $sfxDir).Count } else { 0 }
Write-Host ("[Remotion动画库] {0}/4{1}" -f $libCount, ($(if ($libCount -lt 4) { " -> 可选：运行 scripts\fetch-remotion-libs.ps1 一键补齐" } else { " (OK)" })))
Write-Host ("[CC0 微音效库]   {0}/2{1}" -f $sfxCount, ($(if ($sfxCount -lt 2) { " -> 可选：运行 scripts\fetch-remotion-libs.ps1 一键补齐" } else { " (OK)" })))

Write-Host ""
Write-Host "-- 4. Real-ESRGAN 1080p AI 超分工具（外星人/双引擎可选） --"
$esrgan = Join-Path $root "tools\realesrgan\realesrgan-ncnn-vulkan.exe"
Write-Host ("[Real-ESRGAN] {0}" -f ($(if (Test-Path $esrgan) { "OK (支持 GPU 4x AI 超分 1080p)" } else { "可选 -> 运行 scripts\download-realesrgan.ps1 下载（不装也可走 Lanczos）" })))

Write-Host ""
Write-Host "-- 5. 全局技能安装状态（反重力 ~/.gemini/config/skills） --"
$agySkills = Join-Path $env:USERPROFILE ".gemini\config\skills"
$expected = @(
  "video-studio-launcher", "alien-scifi-short", "vibe-knowledge", "hud-motion-video",
  "moxian-fitness-studio", "3d-explainer-studio", "3d-story-daihuo-studio",
  "anime-daihuo-studio", "viral-video-director-v4"
)
$okCount = 0
foreach ($sk in $expected) {
  $ok = Test-Path (Join-Path $agySkills "$sk\SKILL.md")
  if ($ok) { $okCount++ }
  Write-Host ("[技能] {0,-25} {1}" -f $sk, ($(if ($ok) { "OK" } else { "未安装 -> 运行 .\install.ps1" })))
}
Write-Host ""
Write-Host "核心风格技能就绪：$okCount / $($expected.Count)。自检完成！"
