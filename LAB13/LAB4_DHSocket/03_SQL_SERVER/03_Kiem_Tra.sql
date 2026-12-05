USE LAB4_DHSocket;
GO
SELECT TOP (20) id, event_time, actor, action_name, result_status
FROM dbo.EventHistory
ORDER BY id DESC;
SELECT COUNT_BIG(*) AS TotalEvents FROM dbo.EventHistory;
SELECT COUNT_BIG(*) AS UnexpectedMetadataRows
FROM dbo.EventHistory
WHERE actor NOT IN (N'Alice', N'Bob', N'DESCS', N'Client', N'Server')
   OR action_name NOT IN (N'GENERATE_KEY', N'READ_A.PUB', N'READ_B.PUB', N'MAKE_SECRET',
                          N'SAVE_A.TXT', N'SAVE_B.TXT', N'ENCRYPT', N'DECRYPT', N'START',
                          N'STOP', N'ACCEPT', N'RECEIVE', N'CLIENT_DISCONNECT', N'SESSION',
                          N'CONNECT', N'SEND', N'DISCONNECT')
   OR result_status NOT IN (N'SUCCESS', N'FAIL');
GO
SELECT c.column_id, c.name, TYPE_NAME(c.user_type_id) AS type_name, c.max_length,
       c.scale, c.is_nullable, c.is_identity, dc.definition AS default_value
FROM sys.columns AS c
LEFT JOIN sys.default_constraints AS dc ON dc.object_id = c.default_object_id
WHERE c.object_id = OBJECT_ID(N'dbo.EventHistory')
ORDER BY c.column_id;
SELECT p.state_desc, p.permission_name
FROM sys.database_permissions AS p
WHERE p.grantee_principal_id = DATABASE_PRINCIPAL_ID(N'lab4_user')
  AND p.major_id = OBJECT_ID(N'dbo.EventHistory');
GO
