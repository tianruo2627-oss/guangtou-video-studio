# 一键下载官方 Real-ESRGAN (ncnn-vulkan) 1080p AI 超分工具（Windows 版）
# 说明：将 480P 视频 4x AI 纹理重建再超采样至 1080p（需支持 Vulkan 的显卡；无独显可跳过，改用脚本内置 --mode lanczos）
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$destDir = Join-Path $root "tools\realesrgan"
$exePath = Join-Path $destDir "realesrgan-ncnn-vulkan.exe"

if (Test-Path $exePath) {
  Write-Host "[OK] Real-ESRGAN 已存在：$exePath"
  exit 0
}

New-Item -ItemType Directory -Force -Path $destDir | Out-Null
$zipPath = Join-Path $root "tools\realesrgan-windows.zip"
$url = "https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesrgan-ncnn-vulkan-20220424-windows.zip"

Write-Host "[DOWN] 正在从官方 GitHub Release 下载 Real-ESRGAN v0.2.5.0 (~45 MB)..."
curl.exe -L --retry 3 --connect-timeout 25 -o $zipPath $url
if ($LASTEXITCODE -ne 0 -or !(Test-Path $zipPath) -or (Get-Item $zipPath).Length -lt 1000000) {
  Write-Error "下载失败，请检查网络连接或手动访问：$url"
  exit 1
}

Write-Host "[UNZIP] 正在解压到 $destDir ..."
Expand-Archive -Path $zipPath -DestinationPath $destDir -Force
Remove-Item -Force $zipPath

if (Test-Path $exePath) {
  Write-Host "[OK] Real-ESRGAN 安装完成：$exePath"
} else {
  Write-Warning "解压完成，但未在根目录探测到 realesrgan-ncnn-vulkan.exe，请检查 $destDir 子目录。"
}
