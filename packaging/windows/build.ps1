[CmdletBinding()]
param(
    [string]$Python = 'python',
    [string]$Iscc = 'ISCC.exe'
)

$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$state = Join-Path $repo '.tensora-local/windows-installer'
$dist = Join-Path $state 'dist'
$name = 'Tensora Desktop'

Push-Location $repo
try {
    $version = & $Python -c "import platform, sys; from tensora import __version__; assert sys.platform == 'win32' and platform.machine() == 'AMD64', 'Use x64 Windows Python'; print(__version__)"
    if ($LASTEXITCODE -ne 0) { throw 'Could not read the Tensora version from the build environment.' }
    $version = $version.Trim()
    if ($version -notmatch '^\d+\.\d+\.\d+(?:[a-zA-Z0-9.]+)?$') {
        throw "Unsupported installer version: $version"
    }

    New-Item -ItemType Directory -Path $state -Force | Out-Null
    & $Python -m PyInstaller --noconfirm --clean --onedir --windowed --noupx --name $name `
        --collect-data tensora --distpath $dist --workpath (Join-Path $state 'work') --specpath $state `
        (Join-Path $PSScriptRoot 'desktop_launcher.py')
    if ($LASTEXITCODE -ne 0) { throw 'PyInstaller failed.' }

    $bundle = Join-Path $dist $name
    $notices = Join-Path $bundle 'licenses'
    New-Item -ItemType Directory -Path $notices | Out-Null
    Copy-Item -LiteralPath (Join-Path $repo 'LICENSE') -Destination (Join-Path $notices 'Tensora.txt')
    & $Python (Join-Path $PSScriptRoot 'bundle_notices.py') $notices
    if ($LASTEXITCODE -ne 0) { throw 'Could not bundle dependency notices.' }

    & $Iscc '/Qp' "/DAppVersion=$version" "/DBundlePath=$bundle" "/DOutputPath=$state" `
        (Join-Path $PSScriptRoot 'tensora.iss')
    if ($LASTEXITCODE -ne 0) { throw 'Inno Setup compilation failed.' }

    Get-FileHash -Algorithm SHA256 (Join-Path $state "Tensora-Desktop-$version-Windows-x64-Setup.exe")
} finally {
    Pop-Location
}
