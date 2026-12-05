-- Chạy bằng tài khoản quản trị sau script 01.
-- Khi tạo login lần đầu, nhập mật khẩu vào biến trong cửa sổ truy vấn.
-- Với dấu nháy đơn trong mật khẩu, gõ hai dấu nháy đơn liền nhau.
USE master;
GO
IF SUSER_ID(N'lab4_user') IS NULL
BEGIN
    DECLARE @LabPassword NVARCHAR(128) = N'';
    IF LEN(@LabPassword) < 12
        THROW 50001, N'Nhập mật khẩu dành riêng cho lab4_user (từ 12 ký tự).', 1;
    DECLARE @CreateLogin NVARCHAR(512) =
        N'CREATE LOGIN lab4_user WITH PASSWORD = ' + QUOTENAME(@LabPassword, N'''')
        + N', CHECK_POLICY = ON, DEFAULT_DATABASE = LAB4_DHSocket;';
    EXEC sys.sp_executesql @CreateLogin;
END;
GO
USE LAB4_DHSocket;
GO
IF SUSER_ID(N'lab4_user') IS NULL
    THROW 50002, N'Cần tạo login lab4_user trước khi cấp quyền.', 1;
IF DATABASE_PRINCIPAL_ID(N'lab4_user') IS NULL
    CREATE USER lab4_user FOR LOGIN lab4_user;
IF EXISTS (SELECT 1 FROM sys.database_principals
           WHERE name = N'lab4_user' AND sid <> SUSER_SID(N'lab4_user'))
    THROW 50003, N'Database user lab4_user đang dùng SID khác với login.', 1;
GRANT SELECT, INSERT ON dbo.EventHistory TO lab4_user;
GO
