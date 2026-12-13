#!/usr/bin/env python3
"""内存诊断脚本 — 一键分析系统内存占用，定位泄漏源"""
import subprocess
import json
import sys


def run_powershell(cmd):
    """在 Git Bash 中运行 PowerShell 命令"""
    try:
        r = subprocess.run(
            ["powershell.exe", "-Command", cmd],
            capture_output=True, text=True, timeout=30
        )
        return r.stdout.strip(), r.stderr.strip(), r.returncode
    except subprocess.TimeoutExpired:
        return "", "TIMEOUT", 124
    except FileNotFoundError:
        return "", "powershell.exe not found", -1


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "full"

    if mode == "quick":
        out, err, rc = run_powershell(
            'Get-CimInstance Win32_OperatingSystem | '
            'Select-Object @{N="TotalGB";E={[math]::Round($_.TotalVisibleMemorySize/1MB,1)}}, '
            '@{N="FreeGB";E={[math]::Round($_.FreePhysicalMemory/1KB,1)}} | Format-List'
        )
        print("=== 内存概览 ===")
        print(out)

        out2, _, _ = run_powershell(
            'Get-Process | Sort-Object WorkingSet64 -Descending | '
            'Select-Object -First 5 Name, '
            '@{N="WS(MB)";E={[math]::Round($_.WorkingSet64/1MB,1)}}, '
            '@{N="PM(MB)";E={[math]::Round($_.PrivateMemorySize64/1MB,1)}} | '
            'Format-Table -AutoSize | Out-String -Width 200'
        )
        print("=== Top 5 进程 ===")
        print(out2)

    elif mode == "leak":
        out, err, rc = run_powershell(
            'Get-Process | Where-Object { $_.PrivateMemorySize64 -gt 500MB } | '
            'Sort-Object PrivateMemorySize64 -Descending | '
            'Select-Object Name, Id, '
            '@{N="PM(MB)";E={[math]::Round($_.PrivateMemorySize64/1MB,1)}}, '
            '@{N="WS(MB)";E={[math]::Round($_.WorkingSet64/1MB,1)}}, '
            '@{N="StartTime";E={$_.StartTime.ToString("MM-dd HH:mm")}} | '
            'Format-Table -AutoSize | Out-String -Width 200'
        )
        print("=== 内存泄漏检测 (PM > 500MB) ===")
        if out.strip():
            print(out)
        else:
            print("未发现异常大内存进程")

        out2, _, _ = run_powershell(
            'Get-Process | Measure-Object PrivateMemorySize64 -Sum | '
            'Select-Object @{N="TotalPrivateMB";E={[math]::Round($_.Sum/1MB,1)}} | Format-List'
        )
        print("=== 总私有内存 ===")
        print(out2)

    elif mode == "explorer":
        out, err, rc = run_powershell(
            '$exp = Get-Process explorer -ErrorAction SilentlyContinue; '
            'if ($exp) { '
            '$exp.Modules | Where-Object { $_.FileName -notlike "C:\\Windows\\*" } | '
            'Sort-Object ModuleMemorySize -Descending | '
            'Select-Object @{N="DLL";E={$_.ModuleName}}, '
            '@{N="Size(KB)";E={[math]::Round($_.ModuleMemorySize/1KB,1)}}, FileName | '
            'Format-Table -AutoSize -Wrap | Out-String -Width 200 '
            '} else { "explorer.exe 未运行" }'
        )
        print("=== explorer.exe 第三方 DLL ===")
        print(out)

    elif mode == "process":
        pname = sys.argv[2] if len(sys.argv) > 2 else "explorer"
        cmd = (
            'Get-Process -Name "' + pname + '" -ErrorAction SilentlyContinue | '
            'Select-Object Name, Id, '
            '@{N="WS(MB)";E={[math]::Round($_.WorkingSet64/1MB,1)}}, '
            '@{N="PM(MB)";E={[math]::Round($_.PrivateMemorySize64/1MB,1)}}, '
            '@{N="VM(MB)";E={[math]::Round($_.VirtualMemorySize64/1MB,1)}}, '
            '@{N="Threads";E={$_.Threads.Count}}, '
            '@{N="Handles";E={$_.HandleCount}}, '
            '@{N="StartTime";E={$_.StartTime.ToString("MM-dd HH:mm")}} | '
            'Format-Table -AutoSize | Out-String -Width 200'
        )
        out, _, _ = run_powershell(cmd)
        if out.strip():
            print("=== " + pname + " 进程详情 ===")
            print(out)
        else:
            print("未找到进程: " + pname)

    else:
        # full 模式
        print("=" * 50)
        print("系统内存完整诊断报告")
        print("=" * 50)

        out, _, _ = run_powershell(
            'Get-CimInstance Win32_OperatingSystem | '
            'Select-Object @{N="TotalGB";E={[math]::Round($_.TotalVisibleMemorySize/1MB,1)}}, '
            '@{N="FreeGB";E={[math]::Round($_.FreePhysicalMemory/1KB,1)}}, '
            '@{N="UsedGB";E={[math]::Round(($_.TotalVisibleMemorySize - $_.FreePhysicalMemory)/1KB,1)}}, '
            '@{N="Pct";E={[math]::Round((1 - $_.FreePhysicalMemory/$_.TotalVisibleMemorySize)*100,1)}} | '
            'Format-List'
        )
        print("\n系统概况")
        print(out)

        out, _, _ = run_powershell(
            'Get-CimInstance Win32_PerfFormattedData_PerfOS_Memory | '
            'Select-Object @{N="CommitGB";E={[math]::Round($_.CommittedBytes/1GB,1)}}, '
            '@{N="LimitGB";E={[math]::Round($_.CommitLimit/1GB,1)}}, '
            '@{N="PoolNonPagedMB";E={[math]::Round($_.PoolNonPagedBytes/1MB,1)}}, '
            '@{N="PoolPagedMB";E={[math]::Round($_.PoolPagedBytes/1MB,1)}} | Format-List'
        )
        print("交换&内核")
        print(out)

        out, _, _ = run_powershell(
            'Get-Process | Sort-Object PrivateMemorySize64 -Descending | '
            'Select-Object -First 15 Name, '
            '@{N="PM(MB)";E={[math]::Round($_.PrivateMemorySize64/1MB,1)}}, '
            '@{N="WS(MB)";E={[math]::Round($_.WorkingSet64/1MB,1)}} | '
            'Format-Table -AutoSize | Out-String -Width 200'
        )
        print("Top 15 内存占用进程")
        print(out)

        out, _, _ = run_powershell(
            'Get-Process | Where-Object { $_.PrivateMemorySize64 -gt 500MB } | '
            'Sort-Object PrivateMemorySize64 -Descending | '
            'Select-Object Name, Id, '
            '@{N="PM(MB)";E={[math]::Round($_.PrivateMemorySize64/1MB,1)}}, '
            '@{N="StartTime";E={$_.StartTime.ToString("MM-dd HH:mm")}} | '
            'Format-Table -AutoSize | Out-String -Width 200'
        )
        print("疑似泄漏 (PM > 500MB)")
        if out.strip():
            print(out)
            for line in out.split("\n"):
                if "explorer" in line.lower():
                    print("建议: explorer.exe 内存异常，可执行 taskkill /f /im explorer.exe && start explorer.exe 重启")
        else:
            print("未发现异常大内存进程")

        out, _, _ = run_powershell(
            'Get-Process | Measure-Object PrivateMemorySize64 -Sum | '
            'Select-Object @{N="TotalPrivateGB";E={[math]::Round($_.Sum/1GB,2)}} | Format-List'
        )
        print("汇总")
        print(out)

        print("=" * 50)
        print("诊断完成")


if __name__ == "__main__":
    main()