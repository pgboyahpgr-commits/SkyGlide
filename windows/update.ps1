# Run once for a check, or opt in to installation with -Install. Pin the
# publisher independently of GitHub. Never trust a release-provided key.
[CmdletBinding()]
param(
    [ValidatePattern('^[a-fA-F0-9]{40}$')][string]$Thumbprint,
    [switch]$Install,
    [switch]$SelfTest
)
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
function Select-SkyGlideRelease($Release, [version]$Installed, [bool]$Candidate=$false) {
    if ($Release.draft -or $Release.prerelease -or
        $Release.tag_name -cnotmatch '^v(0|[1-9][0-9]{0,3})\.(0|[1-9][0-9]{0,3})\.(0|[1-9][0-9]{0,3})$') { return }
    $version = [version]$Release.tag_name.Substring(1)
    if ($version -lt $Installed -or ($version -eq $Installed -and !$Candidate)) { return }
    foreach ($name in 'SkyGlide-Setup-x64.exe','SHA256SUMS.txt') {
        if (@($Release.assets | Where-Object { $_.name -ceq $name }).Count -ne 1) { return }
    }
    return $version
}
function Get-SkyGlideDigest([string[]]$Lines) {
    $entries = @($Lines | Where-Object { $_ -cmatch '^[0-9a-fA-F]{64}  SkyGlide-Setup-x64\.exe$' })
    if ($entries.Count -ne 1) { throw 'Missing or ambiguous Windows digest.' }
    return $entries[0].Substring(0,64)
}
if ($SelfTest) {
    $fixture = @{ tag_name='v1.2.0'; draft=$false; prerelease=$false
        assets=@(@{name='SkyGlide-Setup-x64.exe'},@{name='SHA256SUMS.txt'}) }
    if (!(Select-SkyGlideRelease $fixture '1.1.0')) { throw 'Stable release rejected' }
    if (Select-SkyGlideRelease $fixture '1.2.0') { throw 'Reinstall accepted' }
    if (Select-SkyGlideRelease $fixture '1.3.0') { throw 'Rollback accepted' }
    if (!(Select-SkyGlideRelease $fixture '1.2.0' $true)) { throw 'Candidate promotion rejected' }
    if (Select-SkyGlideRelease $fixture '1.3.0' $true) { throw 'Candidate rollback accepted' }
    foreach ($tag in 'v1.2.0-rc.1','v1.2.0-preview','v1.2.0/..','v1.02.0','v9.1') {
        $fixture.tag_name = $tag
        if (Select-SkyGlideRelease $fixture '1.0.0') { throw 'Invalid release accepted' }
    }
    $fixture.tag_name = 'v1.2.0'
    $fixture.assets[0].name = 'SkyGlide-Setup-x64-unsigned.exe'
    if (Select-SkyGlideRelease $fixture '1.0.0') { throw 'Unsigned preview accepted' }
    $line = ('a' * 64) + '  SkyGlide-Setup-x64.exe'
    if ((Get-SkyGlideDigest @($line)) -ne ('a' * 64)) { throw 'Digest mismatch' }
    try { Get-SkyGlideDigest @($line,$line); throw 'Duplicate accepted' }
    catch { if ($_.Exception.Message -ne 'Missing or ambiguous Windows digest.') { throw } }
    Write-Output 'Release policy tests passed.'
    return
}
if (!$Thumbprint) { throw 'Supply the publisher thumbprint from a separate trusted channel.' }
$registry = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\SkyGlide.Desktop_is1'
$current = (Get-ItemProperty -LiteralPath $registry -Name DisplayVersion).DisplayVersion
if ($current -notmatch '^\d+\.\d+\.\d+(-preview|-rc\.[1-9][0-9]*)?$') { throw 'Unknown installed version.' }
$repo = 'sivasaiboggu/SkyGlide'
try {
    $release = Invoke-RestMethod -Uri "https://api.github.com/repos/$repo/releases/latest" -MaximumRedirection 0 -TimeoutSec 20
} catch {
    if ($_.Exception.Response -and [int]$_.Exception.Response.StatusCode -eq 404) {
        Write-Output 'No stable release available.'
        return
    }
    throw
}
$next = Select-SkyGlideRelease $release ($current.Split('-')[0]) ($current.Contains('-'))
if (!$next) { Write-Output 'No eligible newer stable installer.'; return }
$root = Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $root | Out-Null
try {
    $url = "https://github.com/$repo/releases/download/v$next"
    $setup = Join-Path $root 'SkyGlide-Setup-x64.exe'
    Invoke-WebRequest "$url/SHA256SUMS.txt" -OutFile "$root/sums" -UseBasicParsing -TimeoutSec 30
    $expected = Get-SkyGlideDigest (Get-Content -LiteralPath "$root/sums")
    Invoke-WebRequest "$url/SkyGlide-Setup-x64.exe" -OutFile $setup -UseBasicParsing -TimeoutSec 180
    # Hold the verified bytes against replacement through process creation.
    $lock = [IO.File]::Open($setup,'Open','Read','Read')
    try {
        if ((Get-FileHash -LiteralPath $setup -Algorithm SHA256).Hash -ne $expected) { throw 'Wrong digest.' }
        & "$PSScriptRoot/verify.ps1" -Path $setup -Thumbprint $Thumbprint
        $info = [Diagnostics.FileVersionInfo]::GetVersionInfo($setup)
        if ($info.ProductVersion.Trim() -cne "$next") { throw 'Signed version does not match release.' }
        if (!$Install) { Write-Output "Verified $next. Run with -Install to update."; return }
        if (Get-Process SkyGlide -ErrorAction SilentlyContinue) { throw 'Close SkyGlide before updating.' }
        $job = Start-Process -FilePath $setup -ArgumentList '/VERYSILENT /SUPPRESSMSGBOXES /NORESTART' -PassThru -Wait
        if ($job.ExitCode) { throw 'Installer reported a failure.' }
    } finally { $lock.Dispose() }
} finally { Remove-Item -LiteralPath $root -Recurse -Force }
