param(
    [Parameter(Mandatory=$true)]
    [string]$Version,

    [string]$Notes = "Nueva versión de Halcones Dorados PCB"
)

$ErrorActionPreference = "Stop"
$proj = $PSScriptRoot
$setup = Join-Path $proj "dist\Halcones_Dorados_PCB_Setup.exe"

if (-not (Test-Path $setup)) {
    throw "No se encontró el instalador en: $setup"
}

# 1. Actualizar version.json y assets/update_config.json
$verObj = [ordered]@{
    version = $Version
    url     = "https://github.com/VHHugo/Halcones-Dorados-PCB/releases/latest/download/Halcones_Dorados_PCB_Setup.exe"
    notes   = $Notes
}
$verObj | ConvertTo-Json -Depth 3 | Set-Content (Join-Path $proj "version.json") -Encoding UTF8

$cfgObj = [ordered]@{
    current_version     = $Version
    update_manifest_url = "https://raw.githubusercontent.com/VHHugo/Halcones-Dorados-PCB/main/version.json"
}
$cfgObj | ConvertTo-Json -Depth 3 | Set-Content (Join-Path $proj "assets\update_config.json") -Encoding UTF8

# 2. Subir cambios a GitHub
Set-Location $proj
git add version.json assets/update_config.json
git commit -m "Release v$Version"
git push origin main

# 3. Crear el Release y subir Halcones_Dorados_PCB_Setup.exe con GitHub CLI
gh release create "v$Version" $setup --title "Halcones Dorados PCB v$Version" --notes $Notes
Write-Host "Release v$Version publicado correctamente."
