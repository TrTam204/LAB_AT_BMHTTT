package week_04;

import java.sql.Connection;
import java.sql.DatabaseMetaData;
import java.sql.DriverManager;
import java.sql.SQLException;
import java.util.Arrays;
import java.util.Properties;

public final class DbConfig {
    private record Settings(String server, int port, String database, String user, char[] password) {}

    private static Settings current;

    private DbConfig() {}

    private static Settings settings(String server, int port, String database, String user, char[] password) {
        if (!server.matches("[A-Za-z0-9_.-]+") || database.isBlank() || user.isBlank()) {
            throw new IllegalArgumentException("Nhập địa chỉ máy chủ, database và tài khoản hợp lệ.");
        }
        if (port < 1 || port > 65535) {
            throw new IllegalArgumentException("Port phải từ 1 đến 65535.");
        }
        return new Settings(server, port, database, user, password.clone());
    }

    private static synchronized void activate(Settings settings) {
        clear();
        current = settings;
    }

    public static synchronized void clear() {
        if (current != null) {
            Arrays.fill(current.password(), '\0');
            current = null;
        }
    }

    public static synchronized boolean isReady() {
        return current != null;
    }

    private static synchronized Settings snapshot() throws SQLException {
        if (current == null) {
            throw new SQLException("Chưa cấu hình SQL Server. Hãy bấm Test Connection.");
        }
        return settings(current.server(), current.port(), current.database(), current.user(), current.password());
    }

    public static Connection open() throws SQLException {
        Settings settings = snapshot();
        try {
            return connect(settings);
        } finally {
            Arrays.fill(settings.password(), '\0');
        }
    }

    public static String test(String server, int port, String database, String user, char[] password)
            throws SQLException {
        Settings candidate = settings(server, port, database, user, password);
        boolean success = false;
        try {
            String result;
            try (Connection connection = connect(candidate)) {
                DatabaseMetaData metadata = connection.getMetaData();
                result = "Kết nối thành công: " + metadata.getDatabaseProductName()
                        + " " + metadata.getDatabaseProductVersion() + " — " + connection.getCatalog();
            }
            activate(candidate);
            success = true;
            return result;
        } finally {
            if (!success) {
                Arrays.fill(candidate.password(), '\0');
            }
        }
    }

    private static Connection connect(Settings settings) throws SQLException {
        Properties properties = new Properties();
        properties.setProperty("databaseName", settings.database());
        properties.setProperty("user", settings.user());
        properties.setProperty("password", new String(settings.password()));
        properties.setProperty("encrypt", "true");
        properties.setProperty("trustServerCertificate", "true");
        properties.setProperty("loginTimeout", "5");
        properties.setProperty("socketTimeout", "5000");
        return DriverManager.getConnection("jdbc:sqlserver://" + settings.server() + ":" + settings.port(), properties);
    }
}
