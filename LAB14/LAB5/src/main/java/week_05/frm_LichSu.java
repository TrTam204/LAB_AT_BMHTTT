package week_05;

import javax.swing.*;
import java.nio.file.*;

public class frm_LichSu extends JFrame {
    
    public frm_LichSu() {
        initComponents();
        setLocationRelativeTo(null);
        tbl_history.setModel(HistoryDao.emptyModel()); btn_refresh.doClick();
    }

    private void initComponents() {//GEN-BEGIN:initComponents
        lbl_student = new javax.swing.JLabel("Nguyễn Hồ Trường Tam  •  MSSV 1150080156");
        lbl_student.setFont(new java.awt.Font("Dialog", java.awt.Font.BOLD, 16));
        lbl_1 = new javax.swing.JLabel();
        lbl_1.setText("50 bản ghi mới nhất");
        scroll_history = new javax.swing.JScrollPane();
        tbl_history = new javax.swing.JTable();
        scroll_history.setViewportView(tbl_history);
        btn_refresh = new javax.swing.JButton();
        btn_refresh.setText("Tải lại");
        btn_refresh.addActionListener(this::btn_refreshActionPerformed);
        lbl_status = new javax.swing.JLabel();
        lbl_status.setText("Sẵn sàng.");
        setDefaultCloseOperation(2);
        setTitle("Lịch sử băm");
        var layout = new GroupLayout(getContentPane());
        getContentPane().setLayout(layout);
        layout.setHorizontalGroup(layout.createSequentialGroup().addContainerGap().addGroup(layout.createParallelGroup()
                .addComponent(lbl_student, -2, -1, 32767)
                .addGroup(layout.createSequentialGroup().addComponent(lbl_1, -2, -1, 32767))
                .addGroup(layout.createSequentialGroup().addComponent(scroll_history, -2, 620, 32767))
                .addGroup(layout.createSequentialGroup().addComponent(btn_refresh, -2, -1, 32767))
                .addGroup(layout.createSequentialGroup().addComponent(lbl_status, -2, 620, 32767))).addContainerGap());
        layout.setVerticalGroup(layout.createSequentialGroup().addContainerGap()
                .addComponent(lbl_student, -2, -1, -2).addGap(8)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(lbl_1, -2, -1, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(scroll_history, -2, 190, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(btn_refresh, -2, -1, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(lbl_status, -2, -1, -2)).addGap(6).addContainerGap());
        pack();
    }//GEN-END:initComponents

    private void btn_refreshActionPerformed(java.awt.event.ActionEvent evt) {//GEN-FIRST:event_btn_refreshActionPerformed
        
        FormTask.run(this, lbl_status, () -> {
            var model = HistoryDao.loadLatest(50);
            return () -> {
                tbl_history.setModel(model);
                tbl_history.setAutoResizeMode(JTable.AUTO_RESIZE_OFF);
                int[] widths = {45, 170, 75, 50, 105, 0};
                var metrics = tbl_history.getFontMetrics(tbl_history.getFont());
                for (int row = 0; row < model.getRowCount(); row++) {
                    String digest = model.getValueAt(row, 5).toString();
                    widths[5] = Math.max(widths[5], metrics.stringWidth(digest) + 16);
                }
                for (int col = 0; col < widths.length; col++) {
                    tbl_history.getColumnModel().getColumn(col).setPreferredWidth(Math.max(widths[col], 45));
                }
                lbl_status.setText("Đã tải " + model.getRowCount() + " dòng mới nhất.");
            };
        });
    }//GEN-LAST:event_btn_refreshActionPerformed

    public static void main(String[] args) {
        SwingUtilities.invokeLater(() -> new frm_LichSu().setVisible(true));
    }
    // Variables declaration - do not modify//GEN-BEGIN:variables
    private javax.swing.JLabel lbl_student;
    private javax.swing.JLabel lbl_1;
    private javax.swing.JScrollPane scroll_history;
    private javax.swing.JTable tbl_history;
    private javax.swing.JButton btn_refresh;
    private javax.swing.JLabel lbl_status;
    // End of variables declaration//GEN-END:variables
}
