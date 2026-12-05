USE master;
GO
IF DB_ID(N'LAB4_DHSocket') IS NULL
    CREATE DATABASE LAB4_DHSocket;
GO
USE LAB4_DHSocket;
GO
IF OBJECT_ID(N'dbo.EventHistory', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.EventHistory (
        id BIGINT IDENTITY(1,1) NOT NULL PRIMARY KEY,
        event_time DATETIME2(0) NOT NULL CONSTRAINT DF_EventHistory_EventTime DEFAULT SYSDATETIME(),
        actor NVARCHAR(80) NOT NULL,
        action_name NVARCHAR(100) NOT NULL,
        result_status NVARCHAR(50) NOT NULL
    );
END;
GO
