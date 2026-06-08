# setup_schedule.ps1
# 创建 Windows 任务计划：每日 9:00 自动发送试卷
# 以管理员身份运行此脚本

$ErrorActionPreference = "Stop"

$TaskName = "SendDailyPapers"
$ScriptPath = Join-Path $PSScriptRoot "send_papers.py"
$PythonPath = (Get-Command python).Source
$WorkingDir = $PSScriptRoot

# 删除已存在的同名任务
$existing = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
if ($existing) {
    Write-Host "发现已存在的任务 '$TaskName'，正在删除..."
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
}

# 创建任务操作：运行 python send_papers.py
$Action = New-ScheduledTaskAction `
    -Execute $PythonPath `
    -Argument "`"$ScriptPath`"" `
    -WorkingDirectory $WorkingDir

# 创建触发器：每日 9:00
$Trigger = New-ScheduledTaskTrigger -Daily -At "09:00"

# 创建任务设置（即使错过也尽快运行，最多重试3次）
$Settings = New-ScheduledTaskSettingsSet `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -StartWhenAvailable `
    -RestartCount 3 `
    -RestartInterval (New-TimeSpan -Minutes 5) `
    -ExecutionTimeLimit (New-TimeSpan -Minutes 10)

# 注册任务（以当前用户身份运行）
$Principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive

Register-ScheduledTask `
    -TaskName $TaskName `
    -Action $Action `
    -Trigger $Trigger `
    -Settings $Settings `
    -Principal $Principal `
    -Description "每日9点通过微信向依依发送保定市2025年四年级期末真题试卷" `
    -Force

Write-Host ""
Write-Host "✅ 任务计划创建成功！"
Write-Host "   任务名称: $TaskName"
Write-Host "   执行时间: 每日 09:00"
Write-Host "   脚本路径: $ScriptPath"
Write-Host ""
Write-Host "💡 提示："
Write-Host "   - 电脑需在 9:00 处于开机状态"
Write-Host "   - 微信需保持登录状态"
Write-Host "   - 查看任务: taskschd.msc 或 Get-ScheduledTask -TaskName '$TaskName'"
Write-Host "   - 手动测试: python `"$ScriptPath`""
Write-Host "   - 删除任务: Unregister-ScheduledTask -TaskName '$TaskName'"
