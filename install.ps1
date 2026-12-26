param([Parameter(Mandatory=$true)][string]$Cli,[switch]$Remove)
$ErrorActionPreference='Stop'
$cmd=Get-Item -LiteralPath $Cli
if ($cmd.PSIsContainer -or $cmd.Extension -notin '.exe','.cmd','.bat') { throw 'Invalid CLI path' }
$id='MS-CEINTL.vscode-language-pack-ko'
if ($Remove) { & $cmd.FullName --uninstall-extension $id } else { & $cmd.FullName --install-extension $id }
if ($LASTEXITCODE -ne 0) { throw "CLI failed: $LASTEXITCODE" }
