package week_04;

public class frm_LichSu extends javax.swing.JFrame {
    public frm_LichSu() {
        initComponents();
        setLocationRelativeTo(null);
        tbl_history.setModel(HistoryDao.emptyModel());
        btn_refreshActionPerformed(null);
    }

    @SuppressWarnings("unchecked")
    private void initComponents() {//GEN-BEGIN:initComponents
        java.awt.GridBagConstraints constraints;

        jLabelTitle = new javax.swing.JLabel();
        tbl_history_scroll = new javax.swing.JScrollPane();
        tbl_history = new javax.swing.JTable();
        btn_refresh = new javax.swing.JButton();
        lbl_status = new javax.swing.JLabel();

        setDefaultCloseOperation(javax.swing.WindowConstants.DISPOSE_ON_CLOSE);
        setTitle("Lịch sử thao tác - SQL Server");
        getContentPane().setLayout(new java.awt.GridBagLayout());

        jLabelTitle.setText("LỊCH SỬ THAO TÁC - BẢNG dbo.EventHistory");
        jLabelTitle.setFont(new java.awt.Font("Segoe UI", java.awt.Font.BOLD, 18));
        jLabelTitle.setPreferredSize(new java.awt.Dimension(750, 34));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 0;
        constraints.gridy = 0;
        constraints.gridwidth = 2;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(10, 14, 3, 9);
        getContentPane().add(jLabelTitle, constraints);

        tbl_history_scroll.setViewportView(tbl_history);
        tbl_history_scroll.setPreferredSize(new java.awt.Dimension(760, 260));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 0;
        constraints.gridy = 1;
        constraints.gridwidth = 2;
        constraints.weightx = 1.0;
        constraints.fill = java.awt.GridBagConstraints.BOTH;
        constraints.weighty = 1.0;
        constraints.anchor = java.awt.GridBagConstraints.NORTHWEST;
        constraints.insets = new java.awt.Insets(3, 14, 3, 9);
        getContentPane().add(tbl_history_scroll, constraints);

        btn_refresh.setText("Tải lại");
        btn_refresh.setPreferredSize(new java.awt.Dimension(110, 30));
        btn_refresh.addActionListener(this::btn_refreshActionPerformed);
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 0;
        constraints.gridy = 2;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 14, 3, 9);
        getContentPane().add(btn_refresh, constraints);

        lbl_status.setText("Đang tải...");
        lbl_status.setPreferredSize(new java.awt.Dimension(640, 28));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 1;
        constraints.gridy = 2;
        constraints.weightx = 1.0;
        constraints.fill = java.awt.GridBagConstraints.HORIZONTAL;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 4, 3, 9);
        getContentPane().add(lbl_status, constraints);

        pack();
    }//GEN-END:initComponents

    private void btn_refreshActionPerformed(java.awt.event.ActionEvent evt) {//GEN-FIRST:event_btn_refreshActionPerformed
        if (!DbConfig.isReady()) {
            lbl_status.setText("Chưa kết nối SQL Server.");
            return;
        }
        btn_refresh.setEnabled(false);
        lbl_status.setText("Đang tải...");
        SwingTask.run(() -> HistoryDao.loadLatest(200), model -> {
            tbl_history.setModel(model);
            btn_refresh.setEnabled(true);
            lbl_status.setText("Đã tải " + model.getRowCount() + " sự kiện.");
        }, error -> {
            btn_refresh.setEnabled(true);
            lbl_status.setText("Không tải được lịch sử.");
            if (isDisplayable()) {
                SwingTask.error(this, error.getMessage());
            }
        });
    }//GEN-LAST:event_btn_refreshActionPerformed

    public static void main(String[] args) {
        SwingTask.show(frm_LichSu::new);
    }

    // Variables declaration - do not modify//GEN-BEGIN:variables
    private javax.swing.JLabel jLabelTitle;
    private javax.swing.JScrollPane tbl_history_scroll;
    private javax.swing.JTable tbl_history;
    private javax.swing.JButton btn_refresh;
    private javax.swing.JLabel lbl_status;
    // End of variables declaration//GEN-END:variables
}
