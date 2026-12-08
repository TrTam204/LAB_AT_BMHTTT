USE LAB5_HamBam;
SELECT DB_NAME() AS DatabaseName, ORIGINAL_LOGIN() AS LoginName;
SELECT TOP (50) * FROM dbo.HashHistory ORDER BY Id DESC;
SELECT Id, Username, PasswordHash, CreatedAt FROM dbo.PasswordUsers ORDER BY Id DESC;
SELECT * FROM dbo.CertificateHistory ORDER BY Id DESC;
SELECT t.name,p.permission_name FROM sys.tables t CROSS APPLY sys.fn_my_permissions('dbo.'+t.name,'OBJECT') p;
