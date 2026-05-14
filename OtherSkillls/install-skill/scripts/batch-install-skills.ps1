# 批量安装技能（通用版）
# 用法：
#   powershell -ExecutionPolicy Bypass <脚本路径>/batch-install-skills.ps1 -SourcePath "D:/源文件夹" -TargetPath "D:/目标文件夹"
#
# 参数：
#   -SourcePath   : 必需。源文件夹路径，包含多个技能子目录
#   -TargetPath   : 必需。目标技能安装目录
#   -Force        : 可选。强制覆盖已存在的技能目录

param(
    [Parameter(Mandatory = $true)]
    [string]$SourcePath,

    [Parameter(Mandatory = $true)]
    [string]$TargetPath,

    [switch]$Force
)

$installed = @()
$skipped = @()
$ignored = @()
$errors = @()

Write-Host "===== 批量安装技能 =====" -ForegroundColor Cyan
Write-Host "源目录: $SourcePath"
Write-Host "目标目录: $TargetPath"
if ($Force) { Write-Host "模式: 强制覆盖" -ForegroundColor Yellow }
Write-Host ""

# 验证源目录
if (-not (Test-Path $SourcePath)) {
    Write-Host "[错误] 源目录不存在: $SourcePath" -ForegroundColor Red
    exit 1
}

# 确保目标目录存在
if (-not (Test-Path $TargetPath)) {
    New-Item -Path $TargetPath -ItemType Directory -Force | Out-Null
    Write-Host "[创建] 目标目录: $TargetPath" -ForegroundColor DarkGray
}

# 遍历每个子目录
Get-ChildItem -Path $SourcePath -Directory | ForEach-Object {
    $skillDir = $_.FullName
    $skillName = $_.Name
    $skillMd = Join-Path $skillDir "SKILL.md"

    if (-not (Test-Path $skillMd)) {
        Write-Host "[忽略] $skillName - 无 SKILL.md" -ForegroundColor DarkGray
        $ignored += $skillName
        return
    }

    $targetPath = Join-Path $TargetPath $skillName

    if ((Test-Path $targetPath) -and (-not $Force)) {
        Write-Host "[跳过] $skillName - 目标目录已存在" -ForegroundColor Yellow
        $skipped += $skillName
        return
    }

    try {
        if (Test-Path $targetPath) {
            Remove-Item -Path $targetPath -Recurse -Force -Confirm:$false
        }
        Copy-Item -Path $skillDir -Destination $targetPath -Recurse -Force
        Write-Host "[安装] $skillName" -ForegroundColor Green
        $installed += $skillName
    } catch {
        Write-Host "[错误] $skillName - $_" -ForegroundColor Red
        $errors += "$skillName ($($_.Exception.Message))"
    }
}

Write-Host ""
Write-Host "===== 安装完成 =====" -ForegroundColor Cyan
Write-Host "成功安装: $($installed.Count) 个" -ForegroundColor Green
if ($skipped.Count -gt 0) { Write-Host "已跳过: $($skipped.Count) 个" -ForegroundColor Yellow }
if ($ignored.Count -gt 0) { Write-Host "忽略(无SKILL.md): $($ignored.Count) 个" -ForegroundColor DarkGray }
if ($errors.Count -gt 0) { Write-Host "失败: $($errors.Count) 个" -ForegroundColor Red }

if ($installed.Count -gt 0) {
    Write-Host ""
    Write-Host "安装的技能:" -ForegroundColor Cyan
    $installed | ForEach-Object { Write-Host "  - $_" }
}
