param(
    [Parameter(Mandatory = $true)]
    [string]$Prompt,

    [Parameter(Mandatory = $true)]
    [string]$OutPath,

    [string[]]$ReferenceImages = @(),

    [string]$AspectNote = "",

    [switch]$TransparentBackground
)

$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8

function Resolve-CodexExe {
    # 1. 优先使用 Codex Desktop (MSIX) 自带的最新版 codex.exe
    $pkg = Get-AppxPackage -Name "OpenAI.Codex" -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($pkg -and $pkg.InstallLocation) {
        $bundled = Join-Path $pkg.InstallLocation "app\resources\codex.exe"
        if (Test-Path $bundled) {
            return $bundled
        }
    }
    # 2. 其次回退到 PATH 中的 codex.exe / codex.cmd
    foreach ($name in @("codex.exe", "codex.cmd", "codex")) {
        $cmd = Get-Command $name -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($cmd) {
            return $cmd.Source
        }
    }
    throw "未找到 codex.exe。请确认已安装 Codex 桌面端或全局 @openai/codex。"
}

$codexExe = Resolve-CodexExe
$codexHome = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $env:USERPROFILE ".codex" }
$genDir = Join-Path $codexHome "generated_images"
if (-not (Test-Path $genDir)) {
    New-Item -ItemType Directory -Path $genDir -Force | Out-Null
}

# 验证参考图路径
$resolvedRefs = @()
foreach ($ref in $ReferenceImages) {
    if (-not (Test-Path $ref)) {
        throw "参考图不存在: $ref"
    }
    $resolvedRefs += (Resolve-Path $ref).Path
}

# 记录调用前已有图片文件集合与开始时间
$beforeFiles = @{}
Get-ChildItem -Path $genDir -File -Recurse -ErrorAction SilentlyContinue | ForEach-Object {
    $beforeFiles[$_.FullName] = $_.LastWriteTimeUtc
}
$startUtc = (Get-Date).ToUniversalTime().AddSeconds(-2)

# 组装发给 Codex 的指令（强制走内置 image_gen，禁止走 CLI/API）
$instructions = @(
    "Use your built-in image_gen tool (NOT CLI/API scripts and NOT OPENAI_API_KEY) to generate exactly ONE image matching the brief below."
    "Do not create SVG/HTML placeholders, do not run shell commands to move files, and do not ask follow-up questions."
    "After image_gen succeeds, reply briefly with 'DONE' and the generated image filename."
    ""
    "Brief:"
    $Prompt
)
if ($AspectNote) {
    $instructions += "Aspect / framing requirement: $AspectNote"
}
if ($TransparentBackground) {
    $instructions += "Background requirement: genuinely transparent background (preserve alpha channel)."
}
if ($resolvedRefs.Count -gt 0) {
    $instructions += "Use the attached reference image(s) according to the brief."
}
$fullPrompt = $instructions -join "`n"

# 准备临时输出消息文件
$lastMsgFile = Join-Path ([System.IO.Path]::GetTempPath()) ("codex_img_msg_" + [guid]::NewGuid().ToString("N") + ".txt")

# 构造参数列表（所有 OPTIONS 放在 PROMPT '-' 之前；开启 --json 以精准提取本次独占 thread_id，杜绝并发串图）
$argsList = @(
    "exec"
    "--skip-git-repo-check"
    "--ephemeral"
    "-s", "read-only"
    "--json"
    "-o", $lastMsgFile
)
foreach ($r in $resolvedRefs) {
    $argsList += @("-i", $r)
}
$argsList += "-"

Write-Host "[codex-image-bridge] Using: $codexExe"
Write-Host "[codex-image-bridge] Generating image via Codex built-in image_gen..."

# 通过 stdin UTF-8 传递 prompt，避免中文引号转义问题
$psi = New-Object System.Diagnostics.ProcessStartInfo
$psi.FileName = $codexExe
$psi.UseShellExecute = $false
$psi.RedirectStandardInput = $true
$psi.RedirectStandardOutput = $true
$psi.RedirectStandardError = $true
$psi.StandardOutputEncoding = [System.Text.Encoding]::UTF8
$psi.StandardErrorEncoding = [System.Text.Encoding]::UTF8

# 安全拼接命令行参数
$escapedArgs = $argsList | ForEach-Object {
    if ($_ -match '[\s"]') {
        '"' + ($_ -replace '(\\*)"', '$1$1\"' -replace '(\\+)$', '$1$1') + '"'
    } else {
        $_
    }
}
$psi.Arguments = $escapedArgs -join " "

$proc = New-Object System.Diagnostics.Process
$proc.StartInfo = $psi
[void]$proc.Start()

$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
$sw = New-Object System.IO.StreamWriter($proc.StandardInput.BaseStream, $utf8NoBom)
$sw.Write($fullPrompt)
$sw.Flush()
$sw.Close()

$stdoutTask = $proc.StandardOutput.ReadToEndAsync()
$stderrTask = $proc.StandardError.ReadToEndAsync()
$proc.WaitForExit()
$stdout = $stdoutTask.Result
$stderr = $stderrTask.Result

if ($proc.ExitCode -ne 0) {
    Write-Error "Codex 执行失败 (ExitCode=$($proc.ExitCode))`nSTDERR:`n$stderr`nSTDOUT:`n$stdout"
    exit $proc.ExitCode
}

# 从 --json 事件流中提取本次独占的 thread_id（彻底杜绝与桌面端并发出图串图）
$threadId = $null
foreach ($line in ($stdout -split "`r?`n")) {
    if (-not $line.Trim()) { continue }
    try {
        $ev = $line | ConvertFrom-Json -ErrorAction Stop
        if ($ev.thread_id) {
            $threadId = [string]$ev.thread_id
            break
        }
    } catch {
        # 忽略非 JSON 行
    }
}

$searchRoot = if ($threadId -and (Test-Path (Join-Path $genDir $threadId))) {
    Join-Path $genDir $threadId
} else {
    $genDir
}

# 查找本次会话生成的图片
$newFiles = Get-ChildItem -Path $searchRoot -File -Recurse -ErrorAction SilentlyContinue |
    Where-Object {
        ($_.Extension -match '^\.(png|jpg|jpeg|webp)$') -and (
            ($searchRoot -ne $genDir) -or
            (-not $beforeFiles.ContainsKey($_.FullName)) -or
            ($_.LastWriteTimeUtc -ge $startUtc)
        )
    } |
    Sort-Object LastWriteTimeUtc -Descending

if (-not $newFiles -or $newFiles.Count -eq 0) {
    $msgText = if (Test-Path $lastMsgFile) { Get-Content $lastMsgFile -Raw -Encoding UTF8 } else { "" }
    Write-Error "Codex 运行完成，但未在 $genDir 中检测到新生成的图片。`nLastMessage:`n$msgText`nSTDOUT:`n$stdout"
    exit 2
}

$latestImg = $newFiles[0]
$outDir = Split-Path -Path $OutPath -Parent
if ($outDir -and -not (Test-Path $outDir)) {
    New-Item -ItemType Directory -Path $outDir -Force | Out-Null
}
Copy-Item -Path $latestImg.FullName -Destination $OutPath -Force

if (Test-Path $lastMsgFile) {
    Remove-Item $lastMsgFile -Force -ErrorAction SilentlyContinue
}

$finalResolved = (Resolve-Path $OutPath).Path
Write-Output "CODEX_IMAGE_SOURCE: $($latestImg.FullName)"
Write-Output "CODEX_IMAGE_SAVED: $finalResolved"
