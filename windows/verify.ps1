# Supply a publisher thumbprint obtained independently from the download.
param(
    [Parameter(Mandatory)] [string]$Path,
    [Parameter(Mandatory)] [ValidatePattern('^[a-fA-F0-9]{40}$')] [string]$Thumbprint
)
$ErrorActionPreference = 'Stop'
$signature = Get-AuthenticodeSignature -LiteralPath $Path
if ($signature.Status -ne 'Valid' -or $signature.SignerCertificate.Thumbprint -ne $Thumbprint) {
    throw 'The file is unsigned, untrusted, changed or from another publisher.'
}
Write-Output 'Valid Authenticode signature from the expected publisher.'
