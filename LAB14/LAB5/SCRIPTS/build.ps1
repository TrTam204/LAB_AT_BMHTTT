$ErrorActionPreference='Stop'
Push-Location (Join-Path $PSScriptRoot '..')
try {
    $maven=(Get-Command mvn -ErrorAction SilentlyContinue).Source
    if (!$maven) { $maven='D:\maven\apache-maven-3.9.9\bin\mvn.cmd' }
    & $maven clean package
    if ($LASTEXITCODE) { throw 'Maven build failed' }
    Copy-Item target\LAB5_HamBam-1.0-SNAPSHOT.jar 08_RELEASE\LAB5_HamBam.jar -Force
    Copy-Item target\lib 08_RELEASE -Recurse -Force
} finally { Pop-Location }
