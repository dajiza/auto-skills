$ErrorActionPreference = 'Stop'
$installer = Join-Path $PSScriptRoot 'install.py'
if (Get-Command py -ErrorAction SilentlyContinue) {
    & py -3 -B $installer @args
} elseif (Get-Command python3 -ErrorAction SilentlyContinue) {
    & python3 -B $installer @args
} else {
    & python -B $installer @args
}
exit $LASTEXITCODE
