# Build an unsigned x64 package for Partner Center. Store identities are
# assigned by Microsoft. The fixture package must never be distributed.
[CmdletBinding(DefaultParameterSetName='Store')]
param(
 [Parameter(Mandatory,ParameterSetName='Store')] [ValidatePattern('^[A-Za-z0-9.-]{3,50}$')] [string]$IdentityName,
 [Parameter(Mandatory,ParameterSetName='Store')] [ValidatePattern('^CN=.+$')] [string]$Publisher,
 [Parameter(Mandatory,ParameterSetName='Store')] [string]$PublisherDisplayName,
 [Parameter(Mandatory,ParameterSetName='Test')] [switch]$SelfTest
)
$ErrorActionPreference = 'Stop'
if ($SelfTest) {
 $IdentityName = 'SkyGlide.BuildCheck'
 $Publisher = 'CN=Local Packaging Test'
 $PublisherDisplayName = 'Local Packaging Test'
}
$dist = (Resolve-Path "$PSScriptRoot/../dist").Path
$makeAppx = Get-ChildItem "${env:ProgramFiles(x86)}\Windows Kits\10\bin\*\x64\makeappx.exe" |
    Sort-Object FullName -Descending | Select-Object -First 1
if (!$makeAppx) { throw 'Install the Windows SDK with MakeAppx.' }
$stage = Join-Path $env:TEMP ([guid]::NewGuid().ToString())
$out = Join-Path $dist $(if ($SelfTest) {'fixture.msix'} else {'SkyGlide-Store-x64.msix'})
$version = (Select-String -Path "$PSScriptRoot/setup.iss" -Pattern '^VersionInfoVersion=([0-9.]+)$').Matches[0].Groups[1].Value
if (!$version.EndsWith('.0')) { throw 'Use a zero revision for the Store.' }
try {
 $null = New-Item -ItemType Directory -Path "$stage/Assets" -Force
 foreach ($name in 'SkyGlide.exe','webview.dll','WebviewPy-License.txt','LICENSE','NOTICE.txt','PRIVACY.md','README.md','ROADMAP.md') {
  Copy-Item -LiteralPath "$dist/Windows/$name" -Destination $stage
 }
 Add-Type -AssemblyName System.Drawing
 $icon = [Drawing.Icon]::new("$PSScriptRoot/skyglide.ico",256,256)
 $source = $icon.ToBitmap()
 try {
  foreach ($size in 44,50,150) {
   $bitmap = [Drawing.Bitmap]::new($source,$size,$size)
   try { $bitmap.Save("$stage/Assets/Plane$size.png",[Drawing.Imaging.ImageFormat]::Png) }
   finally { $bitmap.Dispose() }
  }
 } finally { $source.Dispose(); $icon.Dispose() }
 $nameXml = [Security.SecurityElement]::Escape($PublisherDisplayName)
 $publisherXml = [Security.SecurityElement]::Escape($Publisher)
 $manifest = @"
<?xml version="1.0" encoding="utf-8"?>
<Package xmlns="http://schemas.microsoft.com/appx/manifest/foundation/windows10"
 xmlns:uap="http://schemas.microsoft.com/appx/manifest/uap/windows10"
 xmlns:rescap="http://schemas.microsoft.com/appx/manifest/foundation/windows10/restrictedcapabilities" IgnorableNamespaces="uap rescap">
 <Identity Name="$IdentityName" Publisher="$publisherXml" Version="$version" ProcessorArchitecture="x64" />
 <Properties><DisplayName>SkyGlide</DisplayName><PublisherDisplayName>$nameXml</PublisherDisplayName><Logo>Assets\Plane50.png</Logo></Properties>
 <Dependencies><TargetDeviceFamily Name="Windows.Desktop" MinVersion="10.0.19041.0" MaxVersionTested="10.0.26100.0"/></Dependencies>
 <Resources><Resource Language="en-us"/></Resources>
 <Applications><Application Id="SkyGlide" Executable="SkyGlide.exe" EntryPoint="Windows.FullTrustApplication">
  <uap:VisualElements DisplayName="SkyGlide" Description="Voice guidance for your desktop" BackgroundColor="transparent"
    Square150x150Logo="Assets\Plane150.png" Square44x44Logo="Assets\Plane44.png"/>
 </Application></Applications>
 <Capabilities><rescap:Capability Name="runFullTrust"/><DeviceCapability Name="microphone"/><DeviceCapability Name="bluetooth"/></Capabilities>
</Package>
"@
 [IO.File]::WriteAllText("$stage/AppxManifest.xml",$manifest,[Text.UTF8Encoding]::new($false))
 & $makeAppx.FullName pack /o /d $stage /p $out
 if ($LASTEXITCODE -or !(Test-Path $out)) { throw 'Windows SDK packaging failed.' }
 Get-FileHash $out -Algorithm SHA256
} finally {
 if (Test-Path $stage) { Remove-Item -LiteralPath $stage -Recurse -Force }
 if ($SelfTest -and (Test-Path $out)) { Remove-Item -LiteralPath $out }
}
