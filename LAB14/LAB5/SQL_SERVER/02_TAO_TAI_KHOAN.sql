USE master;
GO
IF SUSER_ID(N'lab5_user') IS NULL
BEGIN
    DECLARE @pw nvarchar(128) = N'$(LabPassword)';
    IF @pw = N'' THROW 50001, 'Set LabPassword in SQLCMD mode', 1;
    DECLARE @cmd nvarchar(max) = N'CREATE LOGIN lab5_user WITH PASSWORD=' + QUOTENAME(@pw,'''') + N', CHECK_POLICY=ON';
    EXEC sys.sp_executesql @cmd;
END;
GO
USE LAB5_HamBam;
GO
IF USER_ID('lab5_user') IS NULL CREATE USER lab5_user FOR LOGIN lab5_user;
GRANT SELECT, INSERT ON dbo.HashHistory TO lab5_user;
GRANT SELECT, INSERT ON dbo.PasswordUsers TO lab5_user;
GRANT SELECT, INSERT ON dbo.CertificateHistory TO lab5_user;
