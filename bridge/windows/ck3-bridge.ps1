<#
CK3 bridge helper. Runs on Windows and lets an agent in the dev container
start CK3, run named tests and read the results.

It accepts five commands: launch, stop, logs, screenshot and test. It never
passes text from a request to a Windows shell. install.ps1 copies this file
out of the repo, and only that copy should be run, so that edits to the repo
cannot change what it allows. See bridge/README.md.

Written for Windows PowerShell 5.1. Keep this file ASCII: 5.1 misreads UTF-8
without a byte order mark.
#>
param(
    # Define the functions and return, without starting the helper. For tests.
    [switch]$LoadOnly
)

Set-StrictMode -Version 2
$ErrorActionPreference = 'Stop'

$HelperVersion = 3
$ModFile = 'mod/tct_template.mod'
$RelaunchGraceSeconds = 20
$MaxFrozenSeconds = 180
$MaxLogBytes = 50MB
$MaxRequestBytes = 8KB
$MaxDescriptorBytes = 100KB

$script:Config = $null
$script:Game = $null      # The last launch: Process, Started, Deadline, ExitSeen, ExitCode, StopReason
$script:Beat = 0
$script:Busy = ''

# --- Files -------------------------------------------------------------------

function Write-TextFile([string]$Path, [string]$Text) {
    # Written to a temporary name first, so a reader never sees half a file.
    $temp = "$Path.tmp"
    [IO.File]::WriteAllText($temp, $Text, (New-Object Text.UTF8Encoding $false))
    Move-Item -LiteralPath $temp -Destination $Path -Force
}

function Assert-NoLinks([string]$Path) {
    # An agent can create links inside the repo. Following one could make the
    # helper read or write somewhere else on this PC.
    $root = [IO.Path]::GetFullPath($script:Config.RepoPath).TrimEnd('\', '/')
    $current = [IO.Path]::GetFullPath($Path)
    if (-not $current.StartsWith($root + [IO.Path]::DirectorySeparatorChar)) {
        throw 'Path is outside the repo.'
    }
    while ($current.Length -gt $root.Length) {
        $item = Get-Item -LiteralPath $current -Force -ErrorAction SilentlyContinue
        if ($item -and @('SymbolicLink', 'Junction') -contains $item.LinkType) {
            throw 'Links are not allowed in paths the bridge uses.'
        }
        $current = [IO.Path]::GetDirectoryName($current)
    }
}

function Write-BridgeFile([string]$Path, [string]$Text) {
    # The temporary name is checked too, because it is the one written to.
    foreach ($name in "$Path.tmp", $Path) { Assert-NoLinks $name }
    Write-TextFile $Path $Text
}

function Get-BridgePath([string]$Name) {
    Join-Path (Join-Path $script:Config.RepoPath '.bridge') $Name
}

function Initialize-BridgeFolders {
    # Checked and made again all the time, because cleaning the repo removes them.
    foreach ($name in 'requests', 'results') {
        Assert-NoLinks (Get-BridgePath $name)
        New-Item -ItemType Directory -Path (Get-BridgePath $name) -Force | Out-Null
    }
}

# --- The owner's game files --------------------------------------------------
# A test run replaces the active mod list and can overwrite autosaves. These
# files are backed up before each launch and put back when the game closes.

function Get-ProtectedFiles {
    $user = $script:Config.UserDir
    'dlc_load.json', 'continue_game.json' |
        ForEach-Object { Join-Path $user $_ }
    $saves = Join-Path $user 'save games'
    if (Test-Path -LiteralPath $saves) {
        Get-ChildItem -LiteralPath $saves -Filter 'autosave*.ck3' -File | ForEach-Object { $_.FullName }
    }
}

function Backup-UserFiles {
    $backup = Join-Path $script:Config.InstallDir 'backup'
    Restore-UserFiles -KeepCurrent
    $temp = "$backup.tmp"
    if (Test-Path -LiteralPath $temp) { Remove-Item -LiteralPath $temp -Recurse -Force }
    New-Item -ItemType Directory -Path $temp | Out-Null
    $index = 0
    $entries = @(foreach ($file in @(Get-ProtectedFiles)) {
            if (Test-Path -LiteralPath $file) {
                Copy-Item -LiteralPath $file -Destination (Join-Path $temp "$index")
                @{ stored = "$index"; path = $file }
            }
            # The game will make this file, so restoring means deleting it.
            else { @{ stored = $null; path = $file } }
            $index++
        })
    Write-TextFile (Join-Path $temp 'index.json') (ConvertTo-Json @{ files = $entries } -Depth 4)
    Move-Item -LiteralPath $temp -Destination $backup
}

function Restore-UserFiles([switch]$KeepCurrent) {
    $backup = Join-Path $script:Config.InstallDir 'backup'
    if (-not (Test-Path -LiteralPath $backup)) { return }
    $index = [IO.File]::ReadAllText((Join-Path $backup 'index.json')) | ConvertFrom-Json
    if ($KeepCurrent) {
        # The owner may have played since this backup was made, so nothing is lost.
        $kept = Join-Path $script:Config.InstallDir "replaced-$((Get-Item -LiteralPath (Join-Path $backup 'index.json')).LastWriteTime.ToString('yyyyMMdd-HHmmss'))"
        New-Item -ItemType Directory -Path $kept -Force | Out-Null
        foreach ($entry in @($index.files)) {
            $copy = Join-Path $kept (Split-Path $entry.path -Leaf)
            if ((Test-Path -LiteralPath $entry.path) -and -not (Test-Path -LiteralPath $copy)) {
                Copy-Item -LiteralPath $entry.path -Destination $copy
            }
        }
        Write-Host "Restoring files from an earlier run. The ones they replace are kept in $kept"
    }
    foreach ($entry in @($index.files)) {
        if ($null -ne $entry.stored) {
            Copy-Item -LiteralPath (Join-Path $backup $entry.stored) -Destination $entry.path -Force
        }
        elseif (Test-Path -LiteralPath $entry.path) { Remove-Item -LiteralPath $entry.path -Force }
    }
    # Renamed first, so that a half-deleted backup is never taken for a real one.
    if (Test-Path -LiteralPath "$backup.tmp") { Remove-Item -LiteralPath "$backup.tmp" -Recurse -Force }
    Move-Item -LiteralPath $backup -Destination "$backup.tmp"
    Remove-Item -LiteralPath "$backup.tmp" -Recurse -Force
    Write-Host 'Restored your mod list and autosaves.'
}

function Restore-Leftovers {
    # Finishes a restore that failed, or that an earlier helper never got to.
    if ($script:Game -and -not $script:Game.Closed) { return }
    if (Get-GameProcess) { return }
    Restore-UserFiles -KeepCurrent
}

# --- The game's pointer to our mod -------------------------------------------
# The game reads a small file in its own mod folder, not mod/descriptor.mod.
# That file is written again before each launch, so changes to replace_path
# reach the game. Only the fields below are taken from the repo, and the folder
# always comes from config.json, so the repo cannot point the game elsewhere.

function Write-ModPointer {
    $modFolder = Join-Path $script:Config.RepoPath 'mod'
    $source = Join-Path $modFolder 'descriptor.mod'
    Assert-NoLinks $source
    if ((Get-Item -LiteralPath $source).Length -gt $MaxDescriptorBytes) { throw 'descriptor.mod is too large.' }
    $lines = @(foreach ($line in [IO.File]::ReadAllLines($source)) {
            $line = $line.Trim()
            if ($line -cmatch '\A(?:name|version|supported_version)="[A-Za-z0-9 ._*-]{1,80}"\z' -or
                $line -cmatch '\Areplace_path="[a-z0-9_]+(?:/[a-z0-9_]+)*"\z') { $line }
            elseif ($line -match 'replace_path') { throw "descriptor.mod has a replace_path the bridge cannot use: $line" }
        })
    $lines += "path=`"$($modFolder.Replace('\', '/'))`""
    $target = Join-Path $script:Config.UserDir $ModFile
    New-Item -ItemType Directory -Path (Split-Path $target) -Force | Out-Null
    Write-TextFile $target (($lines -join "`n") + "`n")
}

# --- Checking requests -------------------------------------------------------

function Assert-Match([string]$Name, $Value, [string]$Pattern) {
    # \z and not $, because $ also matches before a trailing newline.
    if ($Value -isnot [string] -or $Value -cnotmatch "\A(?:$Pattern)\z") { throw "Invalid value for '$Name'." }
    $Value
}

function ConvertTo-ArgTable($Request, [string[]]$Allowed) {
    $table = @{}
    if ($Request.PSObject.Properties['args'] -and $Request.args) {
        foreach ($property in $Request.args.PSObject.Properties) {
            if ($Allowed -cnotcontains $property.Name) { throw "Unknown argument '$($property.Name)'." }
            $table[$property.Name] = $property.Value
        }
    }
    $table
}

function Get-Switch($Table, [string]$Name, [bool]$Default) {
    if (-not $Table.ContainsKey($Name)) { return $Default }
    if ($Table[$Name] -isnot [bool]) { throw "Invalid value for '$Name'." }
    $Table[$Name]
}

function Assert-ConsoleCommand([string]$Text) {
    # The first word must be on the owner's list. The rest cannot hold quotes,
    # slashes or other characters that could reach a path or a shell.
    $null = Assert-Match 'console command' $Text '[A-Za-z0-9_.]+(?: [A-Za-z0-9_.:=-]+)*'
    if ($Text.Length -gt 200 -or $Text.Contains('..')) { throw "Invalid value for 'console command'." }
    $word = $Text.Split(' ')[0]
    if (@($script:Config.ConsoleCommands) -cnotcontains $word) {
        throw "Console command '$word' is not on the allowed list in config.json."
    }
    $Text
}

function Get-LaunchPlan($Table) {
    $mode = 'menu'
    if ($Table.ContainsKey('mode')) {
        $mode = Assert-Match 'mode' $Table['mode'] 'menu|play|history|automated|console'
    }
    $plan = @{ Mod = (Get-Switch $Table 'mod' $true); Minutes = 30; Arguments = @('-debug_mode', '-suppress_error_log') }

    if ($Table.ContainsKey('max_minutes')) {
        $minutes = $Table['max_minutes']
        if (($minutes -isnot [int] -and $minutes -isnot [long]) -or $minutes -lt 1 -or $minutes -gt $script:Config.MaxRunMinutes) {
            throw "'max_minutes' must be a whole number from 1 to $($script:Config.MaxRunMinutes)."
        }
        $plan.Minutes = $minutes
    }
    if ($Table.ContainsKey('title') -and $mode -ne 'play') { throw "'title' needs mode 'play'." }
    if ($Table.ContainsKey('console') -and $mode -ne 'console') { throw "'console' needs mode 'console'." }

    switch ($mode) {
        'play' {
            if (-not $Table.ContainsKey('title')) { throw "Mode 'play' needs 'title'." }
            $plan.Arguments += '-skip', "-play=$(Assert-Match 'title' $Table['title'] '[hekdcb]_[a-z0-9_-]{1,80}')"
        }
        'history' { $plan.Arguments += '-skip', '-shutdown_after_history' }
        'automated' { $plan.Arguments += '-automated_test' }
        'console' {
            if (-not $Table.ContainsKey('console')) { throw "Mode 'console' needs 'console'." }
            $plan.Arguments += "-run_console_action=`"$(Assert-ConsoleCommand $Table['console'])`""
        }
    }
    if ($Table.ContainsKey('bookmark')) {
        $plan.Arguments += "-bookmark=$(Assert-Match 'bookmark' $Table['bookmark'] '[a-z0-9_]{1,80}')"
    }
    if (Get-Switch $Table 'nographics' $false) { $plan.Arguments += '-nographics' }
    $plan
}

function Read-TestSteps([string]$Name) {
    # Reads and checks the whole test before any of it runs.
    $null = Assert-Match 'name' $Name '[a-z0-9_]{1,80}'
    $path = Join-Path (Join-Path (Join-Path $script:Config.RepoPath 'tests') 'bridge') "$Name.txt"
    if (-not (Test-Path -LiteralPath $path -PathType Leaf)) { throw "No test named '$Name' in tests/bridge." }
    Assert-NoLinks $path
    if ((Get-Item -LiteralPath $path).Length -gt $MaxRequestBytes) { throw 'The test file is too large.' }
    $number = 0
    foreach ($line in [IO.File]::ReadAllLines($path)) {
        $number++
        $line = $line.Trim()
        if (-not $line -or $line.StartsWith('#')) { continue }
        $verb, $rest = $line -split ' ', 2
        if ($null -eq $rest) { $rest = '' }
        try {
            switch -CaseSensitive ($verb) {
                'console' { $null = Assert-ConsoleCommand $rest }
                'key' { $null = Assert-Match 'key' $rest 'space|escape|[1-5]' }
                'wait' { if ([int](Assert-Match 'wait' $rest '[0-9]{1,3}') -gt 600) { throw 'The longest wait is 600 seconds.' } }
                # Windows treats names such as con and lpt1 as devices, even with an extension.
                'screenshot' { $null = Assert-Match 'screenshot' $rest '(?!(?:con|prn|aux|nul|com[0-9]|lpt[0-9])\z)[a-z0-9_]{1,40}' }
                default { throw 'Unknown step. Use console, key, wait or screenshot.' }
            }
        }
        catch { throw "Test '$Name', line ${number}: $($_.Exception.Message)" }
        @{ Verb = $verb; Value = $rest }
    }
}

# --- Window, keyboard and screenshots ----------------------------------------

function Initialize-Native {
    # Windows PowerShell can treat a compiler warning as an error.
    Add-Type -IgnoreWarnings -ReferencedAssemblies System.Drawing -TypeDefinition @'
using System;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Imaging;
using System.Runtime.InteropServices;
using System.Text;
using System.Threading;

public static class BridgeNative
{
    [StructLayout(LayoutKind.Sequential)] struct RECT { public int Left, Top, Right, Bottom; }
    [StructLayout(LayoutKind.Sequential)] struct MOUSEINPUT { public int dx, dy; public uint data, flags, time; public IntPtr extra; }
    [StructLayout(LayoutKind.Sequential)] struct KEYBDINPUT { public ushort vk, scan; public uint flags, time; public IntPtr extra; }
    // The mouse member is never used, but it gives the union the size Windows expects.
    [StructLayout(LayoutKind.Explicit)] struct UNION { [FieldOffset(0)] public MOUSEINPUT mouse; [FieldOffset(0)] public KEYBDINPUT key; }
    [StructLayout(LayoutKind.Sequential)] struct INPUT { public uint type; public UNION u; }

    [DllImport("user32.dll")] static extern bool SetProcessDPIAware();
    [DllImport("user32.dll")] static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll")] static extern bool SetForegroundWindow(IntPtr window);
    [DllImport("user32.dll")] static extern bool ShowWindowAsync(IntPtr window, int command);
    [DllImport("user32.dll")] static extern bool IsIconic(IntPtr window);
    [DllImport("user32.dll")] static extern bool GetWindowRect(IntPtr window, out RECT rect);
    [DllImport("user32.dll")] static extern bool PrintWindow(IntPtr window, IntPtr dc, uint flags);
    [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr window, out uint process);
    delegate bool WindowCallback(IntPtr window, IntPtr data);
    [DllImport("user32.dll")] static extern bool EnumWindows(WindowCallback callback, IntPtr data);
    [DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr window);
    [DllImport("user32.dll", CharSet = CharSet.Unicode)] static extern int GetWindowText(IntPtr window, StringBuilder text, int size);
    [DllImport("user32.dll", SetLastError = true)] static extern uint SendInput(uint count, INPUT[] inputs, int size);

    const uint KeyUp = 2, Unicode = 4, ScanCode = 8;

    public static void Init() { SetProcessDPIAware(); }
    public static bool IsForeground(IntPtr window) { return GetForegroundWindow() == window; }

    static uint OwnerOf(IntPtr window)
    {
        uint process;
        GetWindowThreadProcessId(window, out process);
        return process;
    }

    // True for the game's own pop-ups as well as its main window.
    public static bool IsProcessInFront(int process) { return OwnerOf(GetForegroundWindow()) == (uint)process; }

    public static string[] WindowTitles(int process)
    {
        var titles = new List<string>();
        EnumWindows(delegate(IntPtr window, IntPtr data)
        {
            if (IsWindowVisible(window) && OwnerOf(window) == (uint)process)
            {
                var text = new StringBuilder(200);
                GetWindowText(window, text, text.Capacity);
                titles.Add(text.ToString());
            }
            return true;
        }, IntPtr.Zero);
        return titles.ToArray();
    }

    static void Send(ushort vk, ushort scan, uint flags)
    {
        var input = new INPUT[1];
        input[0].type = 1;
        input[0].u.key.vk = vk;
        input[0].u.key.scan = scan;
        input[0].u.key.flags = flags;
        if (SendInput(1, input, Marshal.SizeOf(typeof(INPUT))) != 1)
            throw new InvalidOperationException("Windows refused the key press.");
    }

    public static void Focus(IntPtr window)
    {
        if (IsIconic(window)) ShowWindowAsync(window, 9);
        if (IsForeground(window)) return;
        // Windows only lets a background program change focus after input, so tap Alt.
        Send(0x12, 0, 0);
        SetForegroundWindow(window);
        Send(0x12, 0, KeyUp);
    }

    public static void PressScanCode(ushort code)
    {
        Send(0, code, ScanCode);
        Thread.Sleep(50);
        Send(0, code, ScanCode | KeyUp);
    }

    public static void TypeChar(char c)
    {
        Send(0, c, Unicode);
        Send(0, c, Unicode | KeyUp);
    }

    // Returns false if the picture came out as one flat colour. Asking a frozen
    // window for its picture never returns, so that runs on a thread we can abandon.
    public static bool Capture(IntPtr window, string path, bool fromScreen)
    {
        bool good = false;
        Exception problem = null;
        var thread = new Thread(delegate()
        {
            try { good = CaptureNow(window, path, fromScreen); }
            catch (Exception e) { problem = e; }
        });
        thread.IsBackground = true;
        thread.Start();
        if (!thread.Join(10000)) throw new TimeoutException("The game did not answer the screenshot request.");
        if (problem != null) throw problem;
        return good;
    }

    static bool CaptureNow(IntPtr window, string path, bool fromScreen)
    {
        RECT r;
        if (!GetWindowRect(window, out r) || r.Right <= r.Left || r.Bottom <= r.Top)
            throw new InvalidOperationException("The game window has no size.");
        using (var image = new Bitmap(r.Right - r.Left, r.Bottom - r.Top, PixelFormat.Format24bppRgb))
        {
            using (var g = Graphics.FromImage(image))
            {
                if (fromScreen) g.CopyFromScreen(r.Left, r.Top, 0, 0, image.Size);
                else
                {
                    IntPtr dc = g.GetHdc();
                    try { PrintWindow(window, dc, 2); } finally { g.ReleaseHdc(dc); }
                }
            }
            image.Save(path, ImageFormat.Png);
            int first = image.GetPixel(image.Width / 2, image.Height / 2).ToArgb();
            for (int x = 1; x < 20; x++)
                for (int y = 1; y < 20; y++)
                    if (image.GetPixel(image.Width * x / 20, image.Height * y / 20).ToArgb() != first) return true;
            return false;
        }
    }
}
'@
    [BridgeNative]::Init()
}

function Get-GameWindow {
    if (-not (Test-GameRunning)) { throw 'The game is not running.' }
    $script:Game.Process.Refresh()
    $window = $script:Game.Process.MainWindowHandle
    if ($window -eq [IntPtr]::Zero) { throw 'The game has no window yet.' }
    $window
}

function Assert-GameFocus([IntPtr]$Window) {
    # Checked before every key, so nothing is typed into another program.
    if (-not [BridgeNative]::IsForeground($Window)) { throw 'The game lost focus, so typing was stopped.' }
}

function Set-GameFocus {
    $window = Get-GameWindow
    foreach ($try in 1..5) {
        [BridgeNative]::Focus($window)
        Start-Sleep -Milliseconds 300
        if ([BridgeNative]::IsForeground($window)) { return $window }
    }
    throw 'Could not bring the game window to the front.'
}

# Positions on the keyboard, so these work with any keyboard layout.
$ScanCodes = @{ 'console' = 0x29; 'enter' = 0x1C; 'space' = 0x39; 'escape' = 0x01; '1' = 2; '2' = 3; '3' = 4; '4' = 5; '5' = 6 }

function Send-GameKey([string]$Key) {
    $null = Set-GameFocus
    [BridgeNative]::PressScanCode($ScanCodes[$Key])
}

function Send-ConsoleCommand([string]$Text) {
    $window = Set-GameFocus
    [BridgeNative]::PressScanCode($ScanCodes['console'])
    Start-Sleep -Milliseconds 700
    foreach ($char in $Text.ToCharArray()) {
        Assert-GameFocus $window
        [BridgeNative]::TypeChar($char)
        Start-Sleep -Milliseconds 15
    }
    Start-Sleep -Milliseconds 200
    Assert-GameFocus $window
    [BridgeNative]::PressScanCode($ScanCodes['enter'])
    Start-Sleep -Milliseconds 700
    Assert-GameFocus $window
    [BridgeNative]::PressScanCode($ScanCodes['console'])
}

function Save-Screenshot([string]$Path) {
    $window = Get-GameWindow
    Assert-NoLinks $Path
    if (Test-GameResponding) {
        try { if ([BridgeNative]::Capture($window, $Path, $false)) { return 'window' } }
        catch { Write-Host "  $($_.Exception.Message)" }
    }
    # Some graphics modes, and a frozen game, cannot be captured directly.
    # Copying from the screen works, but only when the game or one of its
    # pop-ups is in front, so other windows stay private.
    $process = $script:Game.Process.Id
    if (-not [BridgeNative]::IsProcessInFront($process)) { [BridgeNative]::Focus($window) }
    Start-Sleep -Milliseconds 500
    if (-not [BridgeNative]::IsProcessInFront($process)) { throw 'The game is not in front, so no screenshot was taken.' }
    Assert-NoLinks $Path
    if ([BridgeNative]::Capture($window, $Path, $true)) { return 'screen' }
    'blank'
}

# --- The game process --------------------------------------------------------

function Get-GameProcess { @(Get-Process -Name ck3 -ErrorAction SilentlyContinue) }

function Test-GameRunning {
    [bool]($script:Game -and -not $script:Game.ExitSeen -and -not $script:Game.Process.HasExited)
}

function Test-GameResponding {
    if (-not (Test-GameRunning)) { return $false }
    $script:Game.Process.Refresh()
    # Windows itself waits up to 5 seconds before calling a program frozen.
    $script:Game.Process.Responding
}

function Get-GameWindowTitles { [BridgeNative]::WindowTitles($script:Game.Process.Id) }

function Test-StopRequested {
    foreach ($file in @(Get-ChildItem -LiteralPath (Get-BridgePath 'requests') -Filter '*.json' -File)) {
        try {
            Assert-NoLinks $file.FullName
            if ($file.Length -le $MaxRequestBytes -and
                ([IO.File]::ReadAllText($file.FullName) | ConvertFrom-Json).command -ceq 'stop') { return $true }
        }
        catch { continue }
    }
    $false
}

function Update-Game {
    # Called often. Notices when the game closes, and closes it when time is up.
    $game = $script:Game
    if (-not $game -or $game.Closed) { return }
    $now = Get-Date
    if (-not $game.Process.HasExited) {
        if ($now -gt $game.Deadline -and -not $game.StopReason) { Stop-Game 'time limit reached' }
        return
    }
    if (-not $game.ExitSeen) {
        $game.ExitSeen = $now
        try { $game.ExitCode = $game.Process.ExitCode } catch { $game.ExitCode = $null }
    }
    # Steam can close the game and start it again just after launch.
    if (-not $game.StopReason) {
        $replacement = Get-GameProcess | Where-Object { -not $_.HasExited -and $_.StartTime -ge $game.Started } | Select-Object -First 1
        if ($replacement) {
            $game.Process = $replacement
            $null = $replacement.Handle
            $game.ExitSeen = $null
            return
        }
        $early = ($game.ExitSeen - $game.Started).TotalSeconds -lt 90
        if ($early -and ($now - $game.ExitSeen).TotalSeconds -lt $RelaunchGraceSeconds) { return }
    }
    $game.Closed = $true
    Write-Host "Game closed (exit code $($game.ExitCode))."
    try { Restore-UserFiles }
    catch { Write-Host "Could not restore your files yet, and will try again: $($_.Exception.Message)" }
}

function Stop-Game([string]$Reason) {
    $game = $script:Game
    if (-not $game -or $game.Closed) { return }
    if ($game.Process.HasExited) {
        Update-Game  # Steam may have started it again since the last look.
        if ($game.Closed) { return }
    }
    $game.StopReason = $Reason
    if (-not $game.Process.HasExited) {
        Write-Host "Closing the game: $Reason."
        try {
            $game.Process.Refresh()
            $null = $game.Process.CloseMainWindow()
            if (-not $game.Process.WaitForExit(10000)) {
                $game.Process.Kill()
                $null = $game.Process.WaitForExit(10000)
            }
        }
        # These fail if the game closes by itself in the meantime.
        catch { Write-Host "  $($_.Exception.Message)" }
    }
    Update-Game
}

function Start-Game($Plan) {
    Update-Game
    if ($script:Game -and -not $script:Game.Closed) { throw 'The game is already running, or has only just closed. Use stop first.' }
    if (Get-GameProcess) { throw 'CK3 is already open, and the bridge did not start it.' }
    if (-not (Get-Process -Name steam -ErrorAction SilentlyContinue)) { throw 'Steam is not running.' }

    Backup-UserFiles
    try {
        $mods = @()
        if ($Plan.Mod) {
            Write-ModPointer
            $mods = @($ModFile)
        }
        Write-TextFile (Join-Path $script:Config.UserDir 'dlc_load.json') `
            (ConvertTo-Json @{ enabled_mods = $mods; disabled_dlcs = @() } -Compress)
        $started = Get-Date
        $process = Start-Process -FilePath $script:Config.GameExe -ArgumentList $Plan.Arguments `
            -WorkingDirectory (Split-Path $script:Config.GameExe) -PassThru
        # Reading the handle now is what makes ExitCode available later.
        $null = $process.Handle
    }
    catch {
        Restore-UserFiles
        throw
    }
    $script:Game = @{
        Process = $process; Started = $started; Deadline = $started.AddMinutes($Plan.Minutes)
        ExitSeen = $null; ExitCode = $null; StopReason = $null; Closed = $false
    }
}

# --- Collecting results ------------------------------------------------------

function Copy-SharedFile([string]$Source, [string]$Destination) {
    # The game keeps its logs open, so they must be opened for sharing.
    # Returns true if only the end of a very large file was copied.
    $in = New-Object IO.FileStream $Source, 'Open', 'Read', 'ReadWrite, Delete'
    try {
        $cut = $in.Length -gt $MaxLogBytes
        if ($cut) { $null = $in.Seek(-$MaxLogBytes, 'End') }
        $out = [IO.File]::Create($Destination)
        try { $in.CopyTo($out) } finally { $out.Dispose() }
    }
    finally { $in.Dispose() }
    $cut
}

function Copy-Logs([string]$Destination) {
    if (-not $script:Game) { throw 'The bridge has not started the game yet, so there are no logs to fetch.' }
    $since = $script:Game.Started
    $user = $script:Config.UserDir
    $copied = @(); $cut = @()

    $sources = @(@{ From = Join-Path $user 'logs'; To = 'logs'; Pattern = '\.(log|txt|tsv)\z' })
    foreach ($name in 'crashes', 'crash_reporter') {
        $crashes = Join-Path $user $name
        if (-not (Test-Path -LiteralPath $crashes)) { continue }
        foreach ($crash in Get-ChildItem -LiteralPath $crashes -Directory | Where-Object { $_.CreationTime -ge $since }) {
            $sources += @{ From = $crash.FullName; To = "$name/$($crash.Name)"; Pattern = '\.(log|txt|yml|json)\z' }
        }
    }
    foreach ($source in $sources) {
        if (-not (Test-Path -LiteralPath $source.From)) { continue }
        foreach ($file in Get-ChildItem -LiteralPath $source.From -File -Recurse) {
            if ($file.Name -notmatch $source.Pattern) { continue }
            # Windows can show an old time for a file that is still open, until someone opens it.
            (New-Object IO.FileStream $file.FullName, 'Open', 'Read', 'ReadWrite, Delete').Dispose()
            $file.Refresh()
            if ($file.LastWriteTime -lt $since) { continue }
            $name = $source.To + $file.FullName.Substring($source.From.Length).Replace('\', '/')
            $target = Join-Path $Destination $name
            Assert-NoLinks $target
            New-Item -ItemType Directory -Path (Split-Path $target) -Force | Out-Null
            if (Copy-SharedFile $file.FullName $target) { $cut += $name }
            $copied += $name
        }
    }
    @{ files = $copied; truncated = $cut; crashed = [bool]($sources.Count -gt 1) }
}

function Get-GameStatus {
    $game = $script:Game
    if (-not $game) { return @{ state = 'not started' } }
    $status = @{
        state = 'closed'; started = $game.Started.ToString('s'); exit_code = $game.ExitCode; stop_reason = $game.StopReason
    }
    if (Test-GameRunning) {
        $game.Process.Refresh()
        $status.state = 'running'
        $status.windows = @(Get-GameWindowTitles)
        $status.responding = Test-GameResponding
        $status.cpu_seconds = [int]$game.Process.TotalProcessorTime.TotalSeconds
        $status.closes_at = $game.Deadline.ToString('s')
    }
    elseif (-not $game.Closed) { $status.state = 'closing' }
    $status
}

function Write-Status {
    # The container decides the helper is alive by watching 'beat' change.
    $script:Beat++
    try {
        $status = @{ version = $HelperVersion; beat = $script:Beat; busy = $script:Busy; game = Get-GameStatus }
        Write-BridgeFile (Get-BridgePath 'status.json') (ConvertTo-Json $status -Depth 4)
    }
    catch { Write-Host "Could not write status: $($_.Exception.Message)" }
}

function Assert-TestCanContinue {
    # A stop request is left in place here. The main loop handles it next.
    Update-Game
    Write-Status
    if (-not (Test-GameRunning)) { throw 'The game closed during the test.' }
    if (Test-StopRequested) { throw 'The test was interrupted by a stop request.' }
}

function Wait-WithStatus([int]$Seconds) {
    $end = (Get-Date).AddSeconds($Seconds)
    while ((Get-Date) -lt $end) {
        Start-Sleep -Milliseconds 1000
        Assert-TestCanContinue
    }
}

function Wait-GameResponding {
    # Long pauses are normal while the game loads or runs heavy script.
    $end = (Get-Date).AddSeconds($MaxFrozenSeconds)
    while (-not (Test-GameResponding)) {
        Assert-TestCanContinue
        if ((Get-Date) -gt $end) {
            throw "The game stopped responding for $MaxFrozenSeconds seconds. Its windows: $((Get-GameWindowTitles) -join ', ')"
        }
        Start-Sleep -Milliseconds 1000
    }
}

# --- Handling requests -------------------------------------------------------

function Invoke-BridgeCommand($Request, [string]$Folder) {
    switch -CaseSensitive ($Request.command) {
        'launch' {
            $plan = Get-LaunchPlan (ConvertTo-ArgTable $Request @('mode', 'mod', 'title', 'bookmark', 'console', 'nographics', 'max_minutes'))
            Start-Game $plan
            return @{ arguments = $plan.Arguments; mod = $plan.Mod; max_minutes = $plan.Minutes }
        }
        'stop' {
            $null = ConvertTo-ArgTable $Request @()
            Stop-Game 'requested'
            if (Test-GameRunning) { throw 'The game did not close.' }
            return Get-GameStatus
        }
        'logs' {
            $null = ConvertTo-ArgTable $Request @()
            return Copy-Logs $Folder
        }
        'screenshot' {
            $null = ConvertTo-ArgTable $Request @()
            return @{ file = 'screenshot.png'; method = Save-Screenshot (Join-Path $Folder 'screenshot.png') }
        }
        'test' {
            $table = ConvertTo-ArgTable $Request @('name')
            $steps = @(Read-TestSteps ([string]$table['name']))
            $null = Get-GameWindow
            $files = @()
            foreach ($step in $steps) {
                Write-Host "  $($step.Verb) $($step.Value)"
                Assert-TestCanContinue
                # A picture of a frozen game is still useful, so don't wait for that.
                if ($step.Verb -ne 'screenshot') { Wait-GameResponding }
                switch ($step.Verb) {
                    'console' { Send-ConsoleCommand $step.Value }
                    'key' { Send-GameKey $step.Value }
                    'wait' { Wait-WithStatus ([int]$step.Value) }
                    'screenshot' {
                        $null = Save-Screenshot (Join-Path $Folder "$($step.Value).png")
                        $files += "$($step.Value).png"
                    }
                }
            }
            return @{ steps = $steps.Count; files = $files }
        }
        default { throw 'Unknown command.' }
    }
}

function Invoke-RequestFile([IO.FileInfo]$File) {
    $id = $File.BaseName
    if ($id -cnotmatch '\A[a-z0-9-]{8,40}\z') {
        Remove-Item -LiteralPath $File.FullName -Force
        return
    }
    $folder = Join-Path (Get-BridgePath 'results') $id
    $result = @{ id = $id; ok = $false; error = $null; data = $null }
    try {
        Assert-NoLinks $File.FullName
        if ($File.Length -gt $MaxRequestBytes) { throw 'The request is too large.' }
        try { $request = [IO.File]::ReadAllText($File.FullName) | ConvertFrom-Json }
        catch { throw 'The request is not valid JSON.' }
        # A list of commands would otherwise run without being named in the window.
        if (-not $request.PSObject.Properties['command'] -or $request.command -isnot [string]) { throw 'The request has no command.' }
        # Removed before running, so a request can never run twice.
        Remove-Item -LiteralPath $File.FullName -Force
        if (Test-Path -LiteralPath $folder) { throw 'This request ID was already used.' }
        New-Item -ItemType Directory -Path $folder | Out-Null
        Assert-NoLinks $folder

        $name = if (@('launch', 'stop', 'logs', 'screenshot', 'test') -ccontains $request.command) { $request.command } else { 'unknown command' }
        Write-Host "$(Get-Date -Format 'HH:mm:ss') $name"
        $script:Busy = $name
        Write-Status
        $result.data = Invoke-BridgeCommand $request $folder
        $result.ok = $true
    }
    catch {
        $result.error = $_.Exception.Message
        # The message can quote the request, so nothing that could control the window is shown.
        Write-Host "  Refused or failed: $($result.error -replace '[^\x20-\x7E]', '?')"
    }
    finally {
        $script:Busy = ''
        if (Test-Path -LiteralPath $File.FullName) { Remove-Item -LiteralPath $File.FullName -Force }
    }
    Assert-NoLinks $folder
    if (-not (Test-Path -LiteralPath $folder)) { New-Item -ItemType Directory -Path $folder | Out-Null }
    Write-BridgeFile (Join-Path $folder 'result.json') (ConvertTo-Json $result -Depth 6)
}

function Start-Bridge {
    $script:Config = [IO.File]::ReadAllText((Join-Path $PSScriptRoot 'config.json')) | ConvertFrom-Json
    $script:Config | Add-Member InstallDir $PSScriptRoot -Force
    Initialize-Native

    $lock = New-Object Threading.Mutex $false, 'CK3Bridge'
    if (-not $lock.WaitOne(0)) { throw 'The CK3 bridge is already running.' }
    try {
        Initialize-BridgeFolders
        # Anything sent while the helper was off had no permission to run.
        Get-ChildItem -LiteralPath (Get-BridgePath 'requests') -File | Remove-Item -Force

        Write-Host 'CK3 bridge is running. Agents can now start CK3.'
        Write-Host 'Press Ctrl+C to stop it. That also closes the game if the bridge started it.'
        Write-Host 'Closing this window instead leaves your own mod list and autosaves to be restored next time.'
        while ($true) {
            try {
                Update-Game
                Initialize-BridgeFolders
                Write-Status
                if ($script:Beat % 30 -eq 1) {
                    try { Restore-Leftovers } catch { Write-Host "Could not restore your files: $($_.Exception.Message)" }
                }
                Get-ChildItem -LiteralPath (Get-BridgePath 'requests') -Filter '*.json' -File |
                    Sort-Object Name | ForEach-Object { Invoke-RequestFile $_ }
            }
            catch { Write-Host "Problem: $($_.Exception.Message)" }
            Start-Sleep -Milliseconds 1000
        }
    }
    finally {
        try { Stop-Game 'the bridge was closed'; Restore-Leftovers }
        catch { Write-Host "Could not restore your files. Start the bridge again to retry: $($_.Exception.Message)" }
        Remove-Item -LiteralPath (Get-BridgePath 'status.json') -Force -ErrorAction SilentlyContinue
        $lock.ReleaseMutex()
    }
}

if (-not $LoadOnly) { Start-Bridge }
