param(
    [Parameter(Mandatory=$true)][string]$Cli,
    [switch]$Remove,
    [switch]$Custom,
    [string]$Vsix
)
$ErrorActionPreference='Stop'
$cmd=Get-Item -LiteralPath $Cli
if ($cmd.PSIsContainer -or $cmd.Extension -notin '.exe','.cmd','.bat') { throw 'Invalid CLI path' }
if ($Remove -and $Vsix) { throw 'Do not specify -Vsix with -Remove' }
$id=if ($Custom -or $Vsix) { 'homesweetlove.devin-kr' } else { 'MS-CEINTL.vscode-language-pack-ko' }
if ($Remove) {
    $cliArgs=@('--uninstall-extension',$id)
} elseif ($Vsix) {
    $package=Get-Item -LiteralPath $Vsix
    if ($package.PSIsContainer -or $package.Extension -ne '.vsix') { throw 'Invalid VSIX path' }
    $cliArgs=@('--install-extension',$package.FullName)
} elseif ($Custom) {
    throw 'Specify -Vsix to install the custom language pack'
} else {
    $cliArgs=@('--install-extension',$id)
}
if ($cmd.Extension -in '.cmd','.bat') {
    foreach ($part in @($cmd.FullName)+$cliArgs) {
        if ($part -match '[&|<>^%!"\r\n]') { throw 'Unsafe character in batch CLI argument; use an .exe CLI or rename the path' }
    }
}
& $cmd.FullName @cliArgs
if ($LASTEXITCODE -ne 0) { throw "CLI failed: $LASTEXITCODE" }
