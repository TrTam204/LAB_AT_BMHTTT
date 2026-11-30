package week_03;
import java.sql.*;
import javax.swing.table.DefaultTableModel;
public final class HistoryDao {
    public static String record(String alg,String op,int len,boolean ok){if(!DbConfig.isReady())return "Chưa kết nối SQL Server - chưa ghi lịch sử.";try(Connection c=DbConfig.open();PreparedStatement p=c.prepareStatement("INSERT INTO dbo.History(Algorithm,Operation,InputLength,Success) VALUES (?,?,?,?)")){p.setString(1,alg);p.setString(2,op);p.setInt(3,len);p.setBoolean(4,ok);p.executeUpdate();return "Đã ghi lịch sử SQL Server.";}catch(SQLException e){return "Không ghi được lịch sử SQL Server (SQLState: "+e.getSQLState()+").";}}
    public static DefaultTableModel model(){return new DefaultTableModel(new Object[]{"Id","Thời gian","Thuật toán","Thao tác","Byte đầu vào","Thành công"},0){public boolean isCellEditable(int r,int c){return false;}};}
    public static DefaultTableModel load(String alg,String op) throws SQLException {DefaultTableModel m=model();try(Connection c=DbConfig.open();PreparedStatement p=c.prepareStatement("SELECT TOP (500) Id,CreatedAt,Algorithm,Operation,InputLength,Success FROM dbo.History WHERE (?='' OR Algorithm=?) AND (?='' OR Operation=?) ORDER BY Id DESC")){p.setString(1,alg);p.setString(2,alg);p.setString(3,op);p.setString(4,op);try(ResultSet r=p.executeQuery()){while(r.next())m.addRow(new Object[]{r.getLong(1),r.getTimestamp(2),r.getString(3),r.getString(4),r.getInt(5),r.getBoolean(6)?"Có":"Không"});}}return m;}
}
