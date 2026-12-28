<#
Installs the CK3 bridge for the current Windows user. No admin rights needed.
Run it again after the helper in the repo changes. See bridge/README.md.
#>
param(
    # Only needed if CK3 cannot be found: the full path to binaries\ck3.exe.
    [string]$GameExe
)

Set-StrictMode -Version 2
$ErrorActionPreference = 'Stop'
$utf8 = New-Object Text.UTF8Encoding $false

$repo = Split-Path (Split-Path $PSScriptRoot)
$modFolder = Join-Path $repo 'mod'
$installDir = Join-Path $env:LOCALAPPDATA 'CK3Bridge'
$userDir = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'Paradox Interactive\Crusader Kings III'

if (-not $GameExe) {
    $steam = (Get-ItemProperty 'HKCU:\Software\Valve\Steam' -ErrorAction SilentlyContinue | Select-Object -ExpandProperty SteamPath -ErrorAction SilentlyContinue)
    $libraries = @()
    if ($steam) {
        $libraries += $steam
        $list = Join-Path $steam 'steamapps\libraryfolders.vdf'
        if (Test-Path -LiteralPath $list) {
            $libraries += [regex]::Matches([IO.File]::ReadAllText($list), '"path"\s+"([^"]+)"') |
                ForEach-Object { $_.Groups[1].Value.Replace('\\', '\') }
        }
    }
    $GameExe = $libraries |
        # Join-Path fails if a library is on a drive that is not connected.
        ForEach-Object { [IO.Path]::Combine($_, 'steamapps\common\Crusader Kings III\binaries\ck3.exe') } |
        Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
}
if (-not $GameExe -or -not (Test-Path -LiteralPath $GameExe)) {
    throw 'Could not find CK3. Run this again with -GameExe "<path to>\binaries\ck3.exe".'
}
$GameExe = (Resolve-Path -LiteralPath $GameExe).ProviderPath
if (-not (Test-Path -LiteralPath $userDir)) { throw "Could not find $userDir. Start CK3 once, then run this again." }
if (-not (Test-Path -LiteralPath (Join-Path $modFolder 'descriptor.mod'))) { throw "No mod found in $modFolder." }

New-Item -ItemType Directory -Path $installDir -Force | Out-Null
Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'ck3-bridge.ps1') -Destination $installDir -Force

$settings = @{
    RepoPath        = $repo
    GameExe         = $GameExe
    UserDir         = $userDir
    MaxRunMinutes   = 240
    # The only console commands a test may use.
    ConsoleCommands = @('scripted_tests', 'observe', 'save_every', 'script_docs', 'dump_data_types')
}
[IO.File]::WriteAllText((Join-Path $installDir 'config.json'), (ConvertTo-Json $settings), $utf8)

$launcher = "@echo off`r`ntitle CK3 bridge`r`npowershell.exe -NoProfile -ExecutionPolicy Bypass -File `"%~dp0ck3-bridge.ps1`"`r`npause`r`n"
[IO.File]::WriteAllText((Join-Path $installDir 'Start CK3 bridge.cmd'), $launcher, (New-Object Text.ASCIIEncoding))

# The game finds mods through small files in its user folder that point at the real one.
# The helper writes that file, and does so again before each launch.
# Its variables are shared with this script, and $Config is one of them.
. (Join-Path $installDir 'ck3-bridge.ps1') -LoadOnly
$script:Config = [pscustomobject]$settings
Write-ModPointer

Write-Host 'Installed the CK3 bridge.'
Write-Host "  Game:       $GameExe"
Write-Host "  Mod:        $modFolder"
Write-Host "  Helper:     $installDir"
Write-Host ''
Write-Host "To let agents run CK3, start Steam, then open 'Start CK3 bridge.cmd' in the helper folder."
