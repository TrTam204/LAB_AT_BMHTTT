package week_03;
import java.sql.*;
import java.util.*;
public final class DbConfig {
    private static String url,user; private static char[] password;
    public static synchronized void clear(){if(password!=null)Arrays.fill(password,'\0');password=null;url=null;user=null;}
    public static synchronized boolean isReady(){return url!=null;}
    public static synchronized String test(String host,int port,String db,String login,char[] pass,boolean trust) throws SQLException {clear();if(!host.matches("[A-Za-z0-9.\\-]+")||!db.matches("[A-Za-z0-9_]+")||port<1||port>65535||login.isBlank())throw new IllegalArgumentException("Thông tin kết nối không hợp lệ");String u="jdbc:sqlserver://"+host+":"+port+";databaseName="+db+";encrypt=true;trustServerCertificate="+trust+";loginTimeout=5;socketTimeout=10000";try(Connection c=DriverManager.getConnection(u,login,new String(pass));Statement s=c.createStatement();ResultSet r=s.executeQuery("SELECT HAS_PERMS_BY_NAME('dbo.History','OBJECT','SELECT'), HAS_PERMS_BY_NAME('dbo.History','OBJECT','INSERT')")){if(!r.next()||r.getInt(1)!=1||r.getInt(2)!=1)throw new SQLException("Thiếu bảng History hoặc quyền SELECT/INSERT");url=u;user=login;password=pass.clone();return "Kết nối thành công: "+c.getCatalog();}}
    public static synchronized Connection open() throws SQLException {if(!isReady())throw new SQLException("Chưa kết nối SQL Server");return DriverManager.getConnection(url,user,new String(password));}
}
