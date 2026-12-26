# Proves PowerShell treats HOME, home, and Home as the same automatic variable.
# This script never assigns to HOME and never expands $home.
$ErrorActionPreference = 'Stop'
$upper = Get-Variable -Name HOME
$lower = Get-Variable -Name home
$mixed = Get-Variable -Name Home
if ($null -eq $upper -or $null -eq $lower -or $null -eq $mixed) {
    Write-Error 'HOME variable was not found'
    exit 1
}
if ($upper.Value -ne $lower.Value -or $upper.Value -ne $mixed.Value) {
    Write-Error 'HOME aliases did not resolve to the same value'
    exit 1
}
Write-Output 'HOME_ALIASES_EQUAL'
Write-Output ('HOME_OPTIONS=' + $upper.Options)
