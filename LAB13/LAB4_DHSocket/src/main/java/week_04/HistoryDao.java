package week_04;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import javax.swing.table.DefaultTableModel;

public final class HistoryDao {
    private HistoryDao() {}

    public static void insert(String actor, String action, String result) throws SQLException {
        String sql = "INSERT INTO dbo.EventHistory (actor, action_name, result_status) VALUES (?, ?, ?)";
        try (Connection connection = DbConfig.open(); PreparedStatement statement = connection.prepareStatement(sql)) {
            statement.setNString(1, actor);
            statement.setNString(2, action);
            statement.setNString(3, result);
            statement.executeUpdate();
        }
    }

    public static String tryInsert(String actor, String action, String result) {
        if (!DbConfig.isReady()) {
            return "(Chưa kết nối SQL Server - chưa lưu lịch sử)";
        }
        try {
            insert(actor, action, result);
            return "(Đã lưu lịch sử SQL Server)";
        } catch (SQLException ex) {
            return "(Lỗi lưu lịch sử SQL Server, mã " + ex.getErrorCode() + ")";
        }
    }

    public static DefaultTableModel emptyModel() {
        return new DefaultTableModel(new Object[]{"ID", "Thời gian", "Tác nhân", "Thao tác", "Kết quả"}, 0) {
            @Override
            public boolean isCellEditable(int row, int column) {
                return false;
            }
        };
    }

    public static DefaultTableModel loadLatest(int top) throws SQLException {
        DefaultTableModel model = emptyModel();
        String sql = "SELECT TOP (?) id, event_time, actor, action_name, result_status "
                + "FROM dbo.EventHistory ORDER BY id DESC";
        try (Connection connection = DbConfig.open(); PreparedStatement statement = connection.prepareStatement(sql)) {
            statement.setInt(1, top);
            try (ResultSet rows = statement.executeQuery()) {
                while (rows.next()) {
                    model.addRow(new Object[]{rows.getLong(1), rows.getTimestamp(2),
                        rows.getNString(3), rows.getNString(4), rows.getNString(5)});
                }
            }
        }
        return model;
    }
}
