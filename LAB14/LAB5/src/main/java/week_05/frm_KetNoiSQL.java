package week_05;

import javax.swing.*;
import java.nio.file.*;

public class frm_KetNoiSQL extends JFrame {
    
    public frm_KetNoiSQL() {
        initComponents();
        setLocationRelativeTo(null);
        
    }

    private void initComponents() {//GEN-BEGIN:initComponents
        lbl_student = new javax.swing.JLabel("Nguyễn Hồ Trường Tam  •  MSSV 1150080156");
        lbl_student.setFont(new java.awt.Font("Dialog", java.awt.Font.BOLD, 16));
        lbl_1 = new javax.swing.JLabel();
        lbl_1.setText("Server");
        txt_server = new javax.swing.JTextField();
        txt_server.setText("127.0.0.1");
        lbl_3 = new javax.swing.JLabel();
        lbl_3.setText("Port");
        txt_port = new javax.swing.JTextField();
        txt_port.setText("14333");
        lbl_5 = new javax.swing.JLabel();
        lbl_5.setText("Database");
        txt_database = new javax.swing.JTextField();
        txt_database.setText("LAB5_HamBam");
        lbl_7 = new javax.swing.JLabel();
        lbl_7.setText("User");
        txt_user = new javax.swing.JTextField();
        txt_user.setText("lab5_user");
        lbl_9 = new javax.swing.JLabel();
        lbl_9.setText("Password");
        txt_password = new javax.swing.JPasswordField();
        btn_test = new javax.swing.JButton();
        btn_test.setText("Test Connection");
        btn_test.addActionListener(this::btn_testActionPerformed);
        btn_history = new javax.swing.JButton();
        btn_history.setText("Xem lịch sử");
        btn_history.addActionListener(this::btn_historyActionPerformed);
        lbl_status = new javax.swing.JLabel();
        lbl_status.setText("Sẵn sàng.");
        setDefaultCloseOperation(2);
        setTitle("Kết nối Microsoft SQL Server");
        var layout = new GroupLayout(getContentPane());
        getContentPane().setLayout(layout);
        layout.setHorizontalGroup(layout.createSequentialGroup().addContainerGap().addGroup(layout.createParallelGroup()
                .addComponent(lbl_student, -2, -1, 32767)
                .addGroup(layout.createSequentialGroup().addComponent(lbl_1, -2, -1, -2).addGap(8).addComponent(txt_server, -2, 150, 32767))
                .addGroup(layout.createSequentialGroup().addComponent(lbl_3, -2, -1, -2).addGap(8).addComponent(txt_port, -2, 150, 32767))
                .addGroup(layout.createSequentialGroup().addComponent(lbl_5, -2, -1, -2).addGap(8).addComponent(txt_database, -2, 150, 32767))
                .addGroup(layout.createSequentialGroup().addComponent(lbl_7, -2, -1, -2).addGap(8).addComponent(txt_user, -2, 150, 32767))
                .addGroup(layout.createSequentialGroup().addComponent(lbl_9, -2, -1, -2).addGap(8).addComponent(txt_password, -2, 150, 32767))
                .addGroup(layout.createSequentialGroup().addComponent(btn_test, -2, -1, -2).addGap(8).addComponent(btn_history, -2, -1, -2))
                .addGroup(layout.createSequentialGroup().addComponent(lbl_status, -2, 620, 32767))).addContainerGap());
        layout.setVerticalGroup(layout.createSequentialGroup().addContainerGap()
                .addComponent(lbl_student, -2, -1, -2).addGap(8)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(lbl_1, -2, -1, -2).addComponent(txt_server, -2, -1, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(lbl_3, -2, -1, -2).addComponent(txt_port, -2, -1, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(lbl_5, -2, -1, -2).addComponent(txt_database, -2, -1, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(lbl_7, -2, -1, -2).addComponent(txt_user, -2, -1, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(lbl_9, -2, -1, -2).addComponent(txt_password, -2, -1, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(btn_test, -2, -1, -2).addComponent(btn_history, -2, -1, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(lbl_status, -2, -1, -2)).addGap(6).addContainerGap());
        pack();
    }//GEN-END:initComponents

    private void btn_testActionPerformed(java.awt.event.ActionEvent evt) {//GEN-FIRST:event_btn_testActionPerformed
        String server=txt_server.getText(), port=txt_port.getText(), db=txt_database.getText(), user=txt_user.getText();
        char[] pw=txt_password.getPassword();
        FormTask.run(this, lbl_status, () -> {
            String msg;
            try { DbConfig.set(server,Integer.parseInt(port.trim()),db,user,pw); msg=DbConfig.test(); }
            catch (Exception e) { DbConfig.clear(); throw e; }
            finally { java.util.Arrays.fill(pw, (char)0); }
            return () -> { lbl_status.setText(msg); };
        });
    }//GEN-LAST:event_btn_testActionPerformed

    private void btn_historyActionPerformed(java.awt.event.ActionEvent evt) {//GEN-FIRST:event_btn_historyActionPerformed
        new frm_LichSu().setVisible(true);
    }//GEN-LAST:event_btn_historyActionPerformed

    public static void main(String[] args) {
        SwingUtilities.invokeLater(() -> new frm_KetNoiSQL().setVisible(true));
    }
    // Variables declaration - do not modify//GEN-BEGIN:variables
    private javax.swing.JLabel lbl_student;
    private javax.swing.JLabel lbl_1;
    private javax.swing.JTextField txt_server;
    private javax.swing.JLabel lbl_3;
    private javax.swing.JTextField txt_port;
    private javax.swing.JLabel lbl_5;
    private javax.swing.JTextField txt_database;
    private javax.swing.JLabel lbl_7;
    private javax.swing.JTextField txt_user;
    private javax.swing.JLabel lbl_9;
    private javax.swing.JPasswordField txt_password;
    private javax.swing.JButton btn_test;
    private javax.swing.JButton btn_history;
    private javax.swing.JLabel lbl_status;
    // End of variables declaration//GEN-END:variables
}
