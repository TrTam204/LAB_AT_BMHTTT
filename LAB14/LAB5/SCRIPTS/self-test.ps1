param([switch]$Sql)
$ErrorActionPreference='Stop'
Push-Location (Join-Path $PSScriptRoot '..')
try {
    if (!(Test-Path target/test-classes/week_05/SelfTest.class)) { & "$PSScriptRoot/build.ps1" }
    $mode='local'
    if ($Sql) {
        $mode='sql'
        if (!$env:LAB5_SQL_PASSWORD) {
            $cred=[pscredential]::new('lab5_user',(Read-Host 'SQL password' -AsSecureString))
            $env:LAB5_SQL_PASSWORD=$cred.GetNetworkCredential().Password
            $temporary=$true
        }
    }
    java '-Dfile.encoding=UTF-8' -cp 'target/test-classes;08_RELEASE/LAB5_HamBam.jar;08_RELEASE/lib/*' week_05.SelfTest $mode
    if ($LASTEXITCODE) { throw 'SelfTest failed' }
} finally { if($temporary){Remove-Item Env:LAB5_SQL_PASSWORD}; Pop-Location }
