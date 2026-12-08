java -version
Get-Command java,javac,mvn,sqlcmd,netbeans -ErrorAction SilentlyContinue | Select-Object Name,Source
if(Test-Path 'D:\maven\apache-maven-3.9.9\bin\mvn.cmd') { & 'D:\maven\apache-maven-3.9.9\bin\mvn.cmd' -v }
Get-Service 'MSSQL$SQLEXPRESS'
Test-NetConnection 127.0.0.1 -Port 14333
