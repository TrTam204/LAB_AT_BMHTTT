-- Run as administrator. First create SQL login lab3_user in SSMS:
-- Security > Logins > New Login > SQL Server authentication.
-- Choose your own strong lab password; do not commit it to Git.
USE LAB3_MaHoaKhoaCongKhai;
GO
IF SUSER_ID(N'lab3_user') IS NULL
    THROW 50001, 'Create lab3_user login in SSMS before running this script.', 1;
GO
IF DATABASE_PRINCIPAL_ID(N'lab3_user') IS NULL
    CREATE USER lab3_user FOR LOGIN lab3_user;
GO
GRANT SELECT, INSERT ON OBJECT::dbo.History TO lab3_user;
GO
