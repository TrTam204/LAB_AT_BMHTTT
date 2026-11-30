USE LAB3_MaHoaKhoaCongKhai;
GO
SELECT TOP (100) Id, CreatedAt, Algorithm, Operation, InputLength, Success
FROM dbo.History ORDER BY Id DESC;
SELECT Algorithm, Operation, COUNT(*) AS Total,
       SUM(CASE WHEN Success=1 THEN 1 ELSE 0 END) AS Successful,
       SUM(CASE WHEN Success=0 THEN 1 ELSE 0 END) AS Failed
FROM dbo.History GROUP BY Algorithm, Operation ORDER BY Algorithm, Operation;
