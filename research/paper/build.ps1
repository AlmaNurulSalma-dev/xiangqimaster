<#
.SYNOPSIS
  Build a paper in research/paper/ into a PDF. Defaults to main.tex;
  pass -Name cog for the CoG submission generated from 21_cog_paper.md.

.DESCRIPTION
  The paper needs XeLaTeX, because the preamble uses fontspec for TeX Gyre Termes
  and Noto Serif SC. Figures, the CJK font and references.bib are shared with
  ../proposal/ rather than copied (the font alone is 24 MB), so the build reads
  from the parent directory and must be run from this one.

  Uses whichever engine is available:
    1. tectonic  - single binary, no install, fetches packages on demand
    2. latexmk   - from MiKTeX or TeX Live
    3. xelatex   - plain four-pass build with bibtex

.EXAMPLE
  cd research\paper
  .\build.ps1

.EXAMPLE
  # Point at a tectonic binary that is not on PATH
  .\build.ps1 -Tectonic C:\path\to\tectonic.exe
#>
param(
    [string]$Tectonic = "",
    [string]$Name = "main"
)

$ErrorActionPreference = "Stop"
Set-Location -Path $PSScriptRoot

function Find-Engine($name) {
    $c = Get-Command $name -ErrorAction SilentlyContinue
    if ($c) { return $c.Source } else { return $null }
}

if (-not $Tectonic) { $Tectonic = Find-Engine "tectonic" }

if ($Tectonic -and (Test-Path $Tectonic)) {
    Write-Host "Building with tectonic: $Tectonic"
    # --keep-intermediates so the .bbl survives if bibtex misbehaves; --keep-logs
    # so main.log is there both for debugging and for the page count below.
    & $Tectonic -X compile "$Name.tex" --keep-intermediates --keep-logs --synctex
    if ($LASTEXITCODE -ne 0) { throw "tectonic failed with exit code $LASTEXITCODE" }
}
elseif (Find-Engine "latexmk") {
    Write-Host "Building with latexmk -xelatex"
    & latexmk -xelatex -interaction=nonstopmode "$Name.tex"
    if ($LASTEXITCODE -ne 0) { throw "latexmk failed with exit code $LASTEXITCODE" }
}
elseif (Find-Engine "xelatex") {
    Write-Host "Building with xelatex (4 passes + bibtex)"
    & xelatex -interaction=nonstopmode "$Name.tex"
    & bibtex $Name
    & xelatex -interaction=nonstopmode "$Name.tex"
    & xelatex -interaction=nonstopmode "$Name.tex"
}
else {
    Write-Error @"
No LaTeX engine found. Pick one:

  Tectonic (no admin, ~21 MB, recommended)
    Download tectonic-*-x86_64-pc-windows-msvc.zip from
    https://github.com/tectonic-typesetting/tectonic/releases
    unzip it, then:  .\build.ps1 -Tectonic <path>\tectonic.exe

  MiKTeX (needs an ADMIN PowerShell)
    choco install miktex -y

  Overleaf (nothing to install)
    Upload research/paper/ and research/proposal/ keeping the folder layout,
    set the compiler to XeLaTeX, and make research/paper/$Name.tex the main file.
"@
    exit 1
}

if (Test-Path "$Name.pdf") {
    # The page tree lives inside a compressed object stream, so it cannot be read
    # out of the raw PDF bytes. The TeX log states the count directly.
    $pages = "unknown"
    if (Test-Path "$Name.log") {
        $m = Select-String -Path "$Name.log" -Pattern "Output written on .*\((\d+) pages?" |
             Select-Object -Last 1
        if ($m) { $pages = $m.Matches[0].Groups[1].Value }
    }
    "{0}  ({1:N0} bytes, {2} pages)" -f (Resolve-Path "$Name.pdf"), (Get-Item "$Name.pdf").Length, $pages
    $under = (Select-String -Path "$Name.log" -Pattern "Underfull" -ErrorAction SilentlyContinue).Count
    if ($under) { "note: $under underfull box warnings (cosmetic line breaking)" }
    # Overfull is the one that matters: content is sticking out of the column.
    $over = Select-String -Path "$Name.log" -Pattern "Overfull \\hbox \((.+?)pt too wide" -ErrorAction SilentlyContinue
    if ($over) {
        "WARNING: $($over.Count) overfull box(es) - content sticks out of the column:"
        $over | ForEach-Object { "  " + $_.Line.Trim() }
    }
} else {
    Write-Error "build reported success but $Name.pdf is missing"
    exit 1
}
