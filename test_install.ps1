$ErrorActionPreference = 'Stop'
$temp = Join-Path $PSScriptRoot ('devin-kr-test-' + [guid]::NewGuid().ToString('N'))
$null = New-Item -ItemType Directory -Path $temp
$cli = Join-Path $temp 'mock cli.cmd'
$vsix = Join-Path $temp 'mock pack.vsix'
$installer = Join-Path $PSScriptRoot 'install.ps1'
try {
    Set-Content -LiteralPath $cli -Encoding Ascii -Value @('@echo off', 'echo %~1', 'echo %~2', 'exit /b 0')
    Set-Content -LiteralPath $vsix -Value 'test placeholder'
    $result = @(& $installer -Cli $cli)
    if ($result[0] -ne '--install-extension' -or $result[1] -ne 'MS-CEINTL.vscode-language-pack-ko') {
        throw 'Official language pack installation arguments incorrect'
    }
    $result = @(& $installer -Cli $cli -Remove)
    if ($result[0] -ne '--uninstall-extension' -or $result[1] -ne 'MS-CEINTL.vscode-language-pack-ko') {
        throw 'Official language pack removal arguments incorrect'
    }
    $result = @(& $installer -Cli $cli -Vsix $vsix)
    if ($result[0] -ne '--install-extension' -or $result[1] -ne $vsix) {
        throw 'VSIX installation arguments incorrect'
    }
    $result = @(& $installer -Cli $cli -Custom -Remove)
    if ($result[0] -ne '--uninstall-extension' -or $result[1] -ne 'homesweetlove.devin-kr') {
        throw 'Custom language pack removal arguments incorrect'
    }
    Set-Content -LiteralPath $cli -Encoding Ascii -Value @('@echo off', 'exit /b 7')
    $failed = $false
    try { & $installer -Cli $cli } catch { $failed = $true }
    if (-not $failed) { throw 'Expected nonzero CLI exit to fail' }
    Write-Output 'All five mock CLI checks passed.'
} finally {
    if (Test-Path -LiteralPath $cli) { Remove-Item -LiteralPath $cli }
    if (Test-Path -LiteralPath $vsix) { Remove-Item -LiteralPath $vsix }
    Remove-Item -LiteralPath $temp
}
