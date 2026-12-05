package week_04;

import java.util.Arrays;

public class frm_KetNoiSQL extends javax.swing.JFrame {
    public frm_KetNoiSQL() {
        initComponents();
        setLocationRelativeTo(null);
    }

    @SuppressWarnings("unchecked")
    private void initComponents() {//GEN-BEGIN:initComponents
        java.awt.GridBagConstraints constraints;

        jLabelTitle = new javax.swing.JLabel();
        jLabelServer = new javax.swing.JLabel();
        txt_server = new javax.swing.JTextField();
        jLabelPort = new javax.swing.JLabel();
        txt_port = new javax.swing.JTextField();
        jLabelDatabase = new javax.swing.JLabel();
        txt_database = new javax.swing.JTextField();
        jLabelUser = new javax.swing.JLabel();
        txt_user = new javax.swing.JTextField();
        jLabelPassword = new javax.swing.JLabel();
        txt_password = new javax.swing.JPasswordField();
        btn_test = new javax.swing.JButton();
        btn_history = new javax.swing.JButton();
        lbl_status = new javax.swing.JLabel();

        setDefaultCloseOperation(javax.swing.WindowConstants.DISPOSE_ON_CLOSE);
        setTitle("Kết nối Microsoft SQL Server");
        getContentPane().setLayout(new java.awt.GridBagLayout());

        jLabelTitle.setText("KẾT NỐI MICROSOFT SQL SERVER");
        jLabelTitle.setFont(new java.awt.Font("Segoe UI", java.awt.Font.BOLD, 18));
        jLabelTitle.setPreferredSize(new java.awt.Dimension(440, 34));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 0;
        constraints.gridy = 0;
        constraints.gridwidth = 3;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(10, 14, 3, 9);
        getContentPane().add(jLabelTitle, constraints);

        jLabelServer.setText("Server:");
        jLabelServer.setPreferredSize(new java.awt.Dimension(90, 22));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 0;
        constraints.gridy = 1;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 14, 3, 9);
        getContentPane().add(jLabelServer, constraints);

        txt_server.setText("127.0.0.1");
        txt_server.setPreferredSize(new java.awt.Dimension(320, 28));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 1;
        constraints.gridy = 1;
        constraints.gridwidth = 2;
        constraints.weightx = 1.0;
        constraints.fill = java.awt.GridBagConstraints.HORIZONTAL;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 4, 3, 9);
        getContentPane().add(txt_server, constraints);

        jLabelPort.setText("Port:");
        jLabelPort.setPreferredSize(new java.awt.Dimension(90, 22));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 0;
        constraints.gridy = 2;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 14, 3, 9);
        getContentPane().add(jLabelPort, constraints);

        txt_port.setText("14333");
        txt_port.setPreferredSize(new java.awt.Dimension(320, 28));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 1;
        constraints.gridy = 2;
        constraints.gridwidth = 2;
        constraints.weightx = 1.0;
        constraints.fill = java.awt.GridBagConstraints.HORIZONTAL;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 4, 3, 9);
        getContentPane().add(txt_port, constraints);

        jLabelDatabase.setText("Database:");
        jLabelDatabase.setPreferredSize(new java.awt.Dimension(90, 22));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 0;
        constraints.gridy = 3;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 14, 3, 9);
        getContentPane().add(jLabelDatabase, constraints);

        txt_database.setText("LAB4_DHSocket");
        txt_database.setPreferredSize(new java.awt.Dimension(320, 28));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 1;
        constraints.gridy = 3;
        constraints.gridwidth = 2;
        constraints.weightx = 1.0;
        constraints.fill = java.awt.GridBagConstraints.HORIZONTAL;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 4, 3, 9);
        getContentPane().add(txt_database, constraints);

        jLabelUser.setText("User:");
        jLabelUser.setPreferredSize(new java.awt.Dimension(90, 22));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 0;
        constraints.gridy = 4;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 14, 3, 9);
        getContentPane().add(jLabelUser, constraints);

        txt_user.setText("lab4_user");
        txt_user.setPreferredSize(new java.awt.Dimension(320, 28));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 1;
        constraints.gridy = 4;
        constraints.gridwidth = 2;
        constraints.weightx = 1.0;
        constraints.fill = java.awt.GridBagConstraints.HORIZONTAL;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 4, 3, 9);
        getContentPane().add(txt_user, constraints);

        jLabelPassword.setText("Password:");
        jLabelPassword.setPreferredSize(new java.awt.Dimension(90, 22));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 0;
        constraints.gridy = 5;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 14, 3, 9);
        getContentPane().add(jLabelPassword, constraints);

        txt_password.setPreferredSize(new java.awt.Dimension(320, 28));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 1;
        constraints.gridy = 5;
        constraints.gridwidth = 2;
        constraints.weightx = 1.0;
        constraints.fill = java.awt.GridBagConstraints.HORIZONTAL;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 4, 3, 9);
        getContentPane().add(txt_password, constraints);

        btn_test.setText("Test Connection");
        btn_test.setPreferredSize(new java.awt.Dimension(155, 30));
        btn_test.addActionListener(this::btn_testActionPerformed);
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 1;
        constraints.gridy = 6;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 4, 3, 9);
        getContentPane().add(btn_test, constraints);

        btn_history.setText("Xem lịch sử");
        btn_history.setPreferredSize(new java.awt.Dimension(140, 30));
        btn_history.addActionListener(this::btn_historyActionPerformed);
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 2;
        constraints.gridy = 6;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 4, 3, 9);
        getContentPane().add(btn_history, constraints);

        lbl_status.setText("Chưa kết nối.");
        lbl_status.setPreferredSize(new java.awt.Dimension(530, 28));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 0;
        constraints.gridy = 7;
        constraints.gridwidth = 3;
        constraints.weightx = 1.0;
        constraints.fill = java.awt.GridBagConstraints.HORIZONTAL;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 14, 3, 9);
        getContentPane().add(lbl_status, constraints);

        pack();
    }//GEN-END:initComponents

    private void btn_historyActionPerformed(java.awt.event.ActionEvent evt) {//GEN-FIRST:event_btn_historyActionPerformed
        new frm_LichSu().setVisible(true);
    }//GEN-LAST:event_btn_historyActionPerformed

    private void btn_testActionPerformed(java.awt.event.ActionEvent evt) {//GEN-FIRST:event_btn_testActionPerformed
        int port;
        try {
            port = SocketProtocol.parsePort(txt_port.getText());
        } catch (IllegalArgumentException ex) {
            SwingTask.error(this, ex.getMessage());
            return;
        }
        String host = txt_server.getText().trim();
        String database = txt_database.getText().trim();
        String user = txt_user.getText().trim();
        char[] password = txt_password.getPassword();
        txt_password.setText("");
        btn_test.setEnabled(false);
        lbl_status.setText("Đang thử kết nối...");
        SwingTask.run(() -> {
            try {
                return DbConfig.test(host, port, database, user, password);
            } finally {
                Arrays.fill(password, '\0');
            }
        }, result -> {
            btn_test.setEnabled(true);
            lbl_status.setText(result);
        }, error -> {
            btn_test.setEnabled(true);
            lbl_status.setText("Kết nối thử thất bại.");
            if (isDisplayable()) {
                SwingTask.error(this, "Không kết nối được SQL Server: " + error.getMessage());
            }
        });
    }//GEN-LAST:event_btn_testActionPerformed

    public static void main(String[] args) {
        SwingTask.show(frm_KetNoiSQL::new);
    }

    // Variables declaration - do not modify//GEN-BEGIN:variables
    private javax.swing.JLabel jLabelTitle;
    private javax.swing.JLabel jLabelServer;
    private javax.swing.JTextField txt_server;
    private javax.swing.JLabel jLabelPort;
    private javax.swing.JTextField txt_port;
    private javax.swing.JLabel jLabelDatabase;
    private javax.swing.JTextField txt_database;
    private javax.swing.JLabel jLabelUser;
    private javax.swing.JTextField txt_user;
    private javax.swing.JLabel jLabelPassword;
    private javax.swing.JPasswordField txt_password;
    private javax.swing.JButton btn_test;
    private javax.swing.JButton btn_history;
    private javax.swing.JLabel lbl_status;
    // End of variables declaration//GEN-END:variables
}
