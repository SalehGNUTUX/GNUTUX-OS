# GNUTUX OS - download the newest ISO from the GitHub releases, join its parts
# and verify it, in one PowerShell command:
#   irm https://salehgnutux.github.io/GNUTUX-OS/get-iso.ps1 | iex                       # Standard
#   & ([scriptblock]::Create((irm https://salehgnutux.github.io/GNUTUX-OS/get-iso.ps1))) pro   # Pro
#   & ([scriptblock]::Create((irm https://salehgnutux.github.io/GNUTUX-OS/get-iso.ps1))) lite  # Lite
# The ISO is saved in the Downloads folder. Parts are deleted once joined.
param([ValidateSet("standard", "pro", "lite")][string]$Edition = "standard")
$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"   # much faster downloads in Windows PowerShell

$repo = "SalehGNUTUX/GNUTUX-OS"
$prefix = switch ($Edition) { "pro" { "gnutux-os-pro-" } "lite" { "gnutux-os-lite-" } default { "gnutux-os-" } }
Write-Host "==> GNUTUX OS: looking for the newest $Edition ISO..."
$releases = Invoke-RestMethod "https://api.github.com/repos/$repo/releases?per_page=30"
# stable releases only: <city>-<month.year> (e.g. sale-12.2026) or the older date numbers
$release = $releases | Where-Object { $_.tag_name -match ("^" + [regex]::Escape($prefix) + "([0-9][0-9.]*|[a-z]+-[0-9]+(\.[0-9]+)+)$") } | Select-Object -First 1
# no stable release yet (or only test releases left): the newest beta or alpha
if (-not $release) { $release = $releases | Where-Object { $_.tag_name -match ("^" + [regex]::Escape($prefix) + "[a-z]+-[0-9]+(\.[0-9]+)+-(alpha|beta)$") } | Select-Object -First 1 }
if (-not $release) { throw "No $Edition ISO has been published yet." }

$sum = $release.assets | Where-Object { $_.name -like "*.sha256" } | Select-Object -First 1
$iso = $sum.name -replace '\.sha256$', ''
$parts = $release.assets | Where-Object { $_.name -match '\.part[0-9]+$' } | Sort-Object name
$dir = Join-Path $env:USERPROFILE "Downloads"
Write-Host "==> $iso ($($parts.Count) parts) -> $dir"

$i = 0
foreach ($p in $parts) {
    $i++
    Write-Host "==> part $i/$($parts.Count)"
    Invoke-WebRequest $p.browser_download_url -OutFile (Join-Path $dir $p.name)
}
Invoke-WebRequest $sum.browser_download_url -OutFile (Join-Path $dir $sum.name)

Write-Host "==> joining the parts"
$out = [IO.File]::Create((Join-Path $dir $iso))
try {
    foreach ($p in $parts) {
        $in = [IO.File]::OpenRead((Join-Path $dir $p.name))
        try { $in.CopyTo($out) } finally { $in.Close() }
    }
} finally { $out.Close() }

Write-Host "==> verifying"
$expected = ((Get-Content (Join-Path $dir $sum.name)) -split '\s+')[0].ToLower()
$actual = (Get-FileHash (Join-Path $dir $iso) -Algorithm SHA256).Hash.ToLower()
if ($expected -ne $actual) { throw "$iso : checksum FAILED" }
foreach ($p in $parts) { Remove-Item (Join-Path $dir $p.name) }
Write-Host "==> done: $(Join-Path $dir $iso) (checksum OK)"
Write-Host "    Write it to a USB stick (8 GB or more) with Fedora Media Writer, Rufus or Ventoy."
