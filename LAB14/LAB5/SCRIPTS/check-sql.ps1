sqlcmd -S tcp:127.0.0.1,14333 -C -d LAB5_HamBam -U lab5_user -b -i (Join-Path $PSScriptRoot '..\03_SQL_SERVER\03_KIEM_TRA.sql')
exit $LASTEXITCODE
