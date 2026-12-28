<#
Tests for the helper's safety rules and file handling. They use a temporary
folder and never start CK3. Run on Windows with:
  powershell -NoProfile -ExecutionPolicy Bypass -File bridge\tests\helper_tests.ps1
#>
$ErrorActionPreference = 'Stop'
. (Join-Path (Split-Path $PSScriptRoot) 'windows/ck3-bridge.ps1') -LoadOnly

$root = Join-Path ([IO.Path]::GetTempPath()) "ck3-bridge-test-$([guid]::NewGuid().ToString('N'))"
$repo = Join-Path $root 'repo'; $user = Join-Path $root 'user'; $install = Join-Path $root 'install'
$testFolder = Join-Path $repo 'tests/bridge'
foreach ($folder in $testFolder, "$repo/.bridge/requests", "$repo/.bridge/results", "$user/logs", "$user/save games", $install) {
    New-Item -ItemType Directory -Path $folder -Force | Out-Null
}
$script:Config = [pscustomobject]@{
    RepoPath = $repo; UserDir = $user; InstallDir = $install; GameExe = 'unused'; MaxRunMinutes = 240
    ConsoleCommands = @('scripted_tests', 'observe')
}
$script:Failures = 0

function Test-Case([string]$Name, [scriptblock]$Body) {
    try { & $Body; Write-Host "ok    $Name" }
    catch { $script:Failures++; Write-Host "FAIL  $Name - $($_.Exception.Message)" }
}
function Assert-Equal($Actual, $Expected) {
    if ("$Actual" -cne "$Expected") { throw "expected '$Expected', got '$Actual'" }
}
function Assert-Refused([scriptblock]$Body, [string]$Because) {
    try { $null = & $Body }
    catch {
        if ($_.Exception.Message -notlike "*$Because*") { throw "refused for the wrong reason: $($_.Exception.Message)" }
        return
    }
    throw 'was accepted'
}
function Send-Request([string]$Json) {
    $id = "test-$([guid]::NewGuid().ToString('N').Substring(0, 8))"
    $path = Join-Path $repo ".bridge/requests/$id.json"
    [IO.File]::WriteAllText($path, $Json)
    Invoke-RequestFile (Get-Item -LiteralPath $path)
    if (Test-Path -LiteralPath $path) { throw 'the request was not removed' }
    [IO.File]::ReadAllText((Join-Path $repo ".bridge/results/$id/result.json")) | ConvertFrom-Json
}

try {
    Test-Case 'play mode builds the documented options' {
        $plan = Get-LaunchPlan @{ mode = 'play'; title = 'k_tct_north'; bookmark = 'tct_start'; max_minutes = 5 }
        Assert-Equal ($plan.Arguments -join ' ') '-debug_mode -suppress_error_log -skip -play=k_tct_north -bookmark=tct_start'
        Assert-Equal $plan.Minutes 5
        Assert-Equal $plan.Mod $true
    }
    Test-Case 'launch values cannot add options or commands' {
        foreach ($bad in 'k_a -nographics', 'k_a"', "k_a`n", 'k_a&calc', '../k_a', 'x_a', '') {
            Assert-Refused { Get-LaunchPlan @{ mode = 'play'; title = $bad } } "Invalid value for 'title'"
        }
        Assert-Refused { Get-LaunchPlan @{ mode = 'shell' } } "Invalid value for 'mode'"
        Assert-Refused { Get-LaunchPlan @{ bookmark = 'a b' } } "Invalid value for 'bookmark'"
        Assert-Refused { Get-LaunchPlan @{ mod = 'yes' } } "Invalid value for 'mod'"
        Assert-Refused { Get-LaunchPlan @{ max_minutes = 9999 } } 'max_minutes'
    }
    Test-Case 'console commands are limited to the allowed list' {
        Assert-Equal (Assert-ConsoleCommand 'scripted_tests tct_') 'scripted_tests tct_'
        Assert-Refused { Assert-ConsoleCommand 'run file.txt' } 'allowed list'
        foreach ($bad in 'observe; calc', 'observe "x"', 'observe C:\x', 'observe a/b', "observe`ncalc", 'observe ..') {
            Assert-Refused { Assert-ConsoleCommand $bad } "Invalid value for 'console command'"
        }
    }
    Test-Case 'a valid test file is read' {
        [IO.File]::WriteAllText("$testFolder/good.txt", "# comment`n`nconsole observe`nkey space`nwait 5`nscreenshot a_1`n")
        Assert-Equal (@(Read-TestSteps 'good') | ForEach-Object { $_.Verb }) 'console key wait screenshot'
    }
    Test-Case 'the test files in this repo are valid' {
        $script:Config.ConsoleCommands = @('scripted_tests', 'observe')
        $real = Join-Path (Split-Path (Split-Path $PSScriptRoot)) 'tests/bridge'
        foreach ($file in Get-ChildItem -LiteralPath $real -Filter *.txt) {
            Copy-Item -LiteralPath $file.FullName -Destination $testFolder
            if (@(Read-TestSteps $file.BaseName).Count -eq 0) { throw "$($file.Name) has no steps" }
        }
    }
    Test-Case 'bad test names and steps are refused' {
        Assert-Refused { Read-TestSteps '../good' } "Invalid value for 'name'"
        Assert-Refused { Read-TestSteps 'missing' } 'No test named'
        foreach ($bad in 'powershell calc', 'key f4', 'wait 601', 'wait -1', 'screenshot ../x', 'screenshot con', 'screenshot lpt1', 'Console observe', 'wait') {
            [IO.File]::WriteAllText("$testFolder/bad.txt", "console observe`n$bad`n")
            Assert-Refused { Read-TestSteps 'bad' } 'line 2'
        }
    }
    Test-Case 'links and paths outside the repo are refused' {
        Assert-Refused { Assert-NoLinks (Join-Path $root 'repo-other/x') } 'outside the repo'
        Assert-Refused { Assert-NoLinks "$repo/../user/x" } 'outside the repo'
        try { New-Item -ItemType SymbolicLink -Path "$repo/link" -Target $user | Out-Null }
        catch { Write-Host '      (skipped links: creating one needs Developer Mode)'; return }
        Assert-Refused { Assert-NoLinks "$repo/link/dlc_load.json" } 'Links are not allowed'
        New-Item -ItemType SymbolicLink -Path "$repo/.bridge/status.json.tmp" -Target "$user/victim.txt" | Out-Null
        Write-Status
        Remove-Item -LiteralPath "$repo/.bridge/status.json.tmp"
        Assert-Equal (Test-Path "$user/victim.txt") $false
    }
    Test-Case 'bad requests get an error result and are removed' {
        foreach ($case in @(
                @('not json', 'not valid JSON'), @('{"x":1}', 'no command'),
                @('{"command":"shell","args":{}}', 'Unknown command'), @('{"command":"Stop"}', 'Unknown command'),
                @('{"command":["stop"]}', 'no command'), @('{"command":[]}', 'no command'), @('null', ''),
                @('{"command":"stop","args":{"x":1}}', "Unknown argument 'x'"),
                @('{"command":"test","args":{"name":"good"}}', 'not running'),
                @('{"command":"logs"}', 'not started the game'), @(('{"command":"' + 'a' * 9000 + '"}'), 'too large'))) {
            $result = Send-Request $case[0]
            Assert-Equal $result.ok $false
            if ($result.error -notlike "*$($case[1])*") { throw "wrong error: $($result.error)" }
        }
    }
    Test-Case 'a frozen game or a stop request ends a test' {
        function Test-GameRunning { $true }
        function Test-GameResponding { $script:Responding }
        function Get-GameWindowTitles { 'Pop-up' }
        function Get-GameStatus { @{ state = 'running' } }
        function Update-Game {}
        $MaxFrozenSeconds = 1
        $script:Responding = $true
        Wait-GameResponding
        $script:Responding = $false
        Assert-Refused { Wait-GameResponding } 'stopped responding for 1 seconds. Its windows: Pop-up'
        [IO.File]::WriteAllText("$repo/.bridge/requests/stop-request.json", '{"command":"stop"}')
        try { Assert-Refused { Wait-WithStatus 30 } 'interrupted by a stop request' }
        finally { Remove-Item "$repo/.bridge/requests/stop-request.json" }
    }
    Test-Case 'the game gets the current replace_path lines' {
        New-Item -ItemType Directory -Path "$repo/mod" | Out-Null
        $file = "$repo/mod/descriptor.mod"
        [IO.File]::WriteAllText($file, "name=`"My mod`"`ntags={`n`t`"X`"`n}`npath=`"C:/other`"`narchive=`"x.zip`"`nreplace_path=`"common/traits`"`n")
        Write-ModPointer
        $folder = "$repo/mod".Replace('\', '/')
        Assert-Equal ([IO.File]::ReadAllText("$user/mod/tct_template.mod")) "name=`"My mod`"`nreplace_path=`"common/traits`"`npath=`"$folder`"`n"
        [IO.File]::WriteAllText($file, 'replace_path="../other"')
        Assert-Refused { Write-ModPointer } 'cannot use'
    }
    Test-Case 'the mod list and autosaves are restored' {
        [IO.File]::WriteAllText("$user/dlc_load.json", 'mine')
        [IO.File]::WriteAllText("$user/save games/autosave.ck3", 'my save')
        Backup-UserFiles
        [IO.File]::WriteAllText("$user/dlc_load.json", 'changed')
        [IO.File]::WriteAllText("$user/save games/autosave.ck3", 'changed')
        Restore-UserFiles
        Assert-Equal ([IO.File]::ReadAllText("$user/dlc_load.json")) 'mine'
        Assert-Equal ([IO.File]::ReadAllText("$user/save games/autosave.ck3")) 'my save'
        Assert-Equal (Test-Path "$install/backup*") $false
    }
    Test-Case 'a file that was not there before is removed again' {
        Remove-Item "$user/dlc_load.json"
        Backup-UserFiles
        [IO.File]::WriteAllText("$user/dlc_load.json", 'made by the game')
        Restore-UserFiles
        Assert-Equal (Test-Path "$user/dlc_load.json") $false
    }
    Test-Case 'restoring an old backup keeps the files it replaces' {
        function Get-GameProcess {}
        [IO.File]::WriteAllText("$user/save games/autosave.ck3", 'old')
        Backup-UserFiles
        [IO.File]::WriteAllText("$user/save games/autosave.ck3", 'played since')
        Restore-Leftovers
        Assert-Equal ([IO.File]::ReadAllText("$user/save games/autosave.ck3")) 'old'
        Assert-Equal ([IO.File]::ReadAllText((Get-Item "$install/replaced-*/autosave.ck3").FullName)) 'played since'
        Restore-Leftovers
        Assert-Equal (Test-Path "$install/backup*") $false
    }
    Test-Case 'a failed restore is tried again' {
        function Get-GameProcess {}
        [IO.File]::WriteAllText("$user/save games/autosave.ck3", 'mine')
        Backup-UserFiles
        $script:Game = @{ Process = @{ HasExited = $true; ExitCode = 0 }; Started = (Get-Date).AddHours(-1); Closed = $false
            ExitSeen = $null; ExitCode = $null; StopReason = 'requested'; Deadline = Get-Date }
        [IO.File]::WriteAllText("$user/save games/autosave.ck3", 'changed')
        Rename-Item "$install/backup/index.json" 'hidden.json'
        Update-Game
        Assert-Equal $script:Game.Closed $true
        Rename-Item "$install/backup/hidden.json" 'index.json'
        Restore-Leftovers
        Assert-Equal ([IO.File]::ReadAllText("$user/save games/autosave.ck3")) 'mine'
        $script:Game = $null
    }
    Test-Case 'logs include open files and skip old ones' {
        [IO.File]::WriteAllText("$user/logs/old.log", 'old')
        (Get-Item "$user/logs/old.log").LastWriteTime = (Get-Date).AddDays(-1)
        New-Item -ItemType Directory "$user/crashes/ck3_1" -Force | Out-Null
        [IO.File]::WriteAllText("$user/crashes/ck3_1/exception.txt", 'boom')
        [IO.File]::WriteAllText("$user/crashes/ck3_1/minidump.dmp", 'skip me')
        $script:Game = @{ Started = (Get-Date).AddMinutes(-1); Closed = $true; ExitSeen = Get-Date; ExitCode = 1; StopReason = $null }
        $open = New-Object IO.FileStream "$user/logs/error.log", 'Create', 'Write', 'ReadWrite'
        try {
            $open.WriteByte(65); $open.Flush()
            $result = Send-Request '{"command":"logs"}'
        }
        finally { $open.Dispose() }
        Assert-Equal $result.ok $true
        Assert-Equal ((@($result.data.files) | Sort-Object) -join ' ') 'crashes/ck3_1/exception.txt logs/error.log'
        Assert-Equal $result.data.crashed $true
    }
}
finally { Remove-Item -LiteralPath $root -Recurse -Force }

if ($script:Failures) { Write-Host "$($script:Failures) test(s) failed."; exit 1 }
Write-Host 'All tests passed.'
