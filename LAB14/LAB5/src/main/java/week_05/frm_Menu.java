package week_05;

import javax.swing.*;
import java.nio.file.*;

public class frm_Menu extends JFrame {
    
    public frm_Menu() {
        initComponents();
        setLocationRelativeTo(null);
        
    }

    private void initComponents() {//GEN-BEGIN:initComponents
        lbl_student = new javax.swing.JLabel("Nguyễn Hồ Trường Tam  •  MSSV 1150080156");
        lbl_student.setFont(new java.awt.Font("Dialog", java.awt.Font.BOLD, 16));
        lbl_1 = new javax.swing.JLabel();
        lbl_1.setText("LAB 5 – Hàm băm, chứng chỉ số và BCrypt");
        btn_md5 = new javax.swing.JButton();
        btn_md5.setText("5.1 MD5");
        btn_md5.addActionListener(this::btn_md5ActionPerformed);
        btn_sha = new javax.swing.JButton();
        btn_sha.setText("5.2 SHA");
        btn_sha.addActionListener(this::btn_shaActionPerformed);
        btn_file = new javax.swing.JButton();
        btn_file.setText("5.3 File Hash");
        btn_file.addActionListener(this::btn_fileActionPerformed);
        btn_ssl = new javax.swing.JButton();
        btn_ssl.setText("5.4 Chứng chỉ X.509");
        btn_ssl.addActionListener(this::btn_sslActionPerformed);
        btn_bcrypt = new javax.swing.JButton();
        btn_bcrypt.setText("5.5 BCrypt");
        btn_bcrypt.addActionListener(this::btn_bcryptActionPerformed);
        btn_sql = new javax.swing.JButton();
        btn_sql.setText("Kết nối SQL Server");
        btn_sql.addActionListener(this::btn_sqlActionPerformed);
        btn_history = new javax.swing.JButton();
        btn_history.setText("Xem lịch sử băm");
        btn_history.addActionListener(this::btn_historyActionPerformed);
        setDefaultCloseOperation(3);
        setTitle("LAB 5 – Hàm băm, chứng chỉ số và BCrypt");
        var layout = new GroupLayout(getContentPane());
        getContentPane().setLayout(layout);
        layout.setHorizontalGroup(layout.createSequentialGroup().addContainerGap().addGroup(layout.createParallelGroup()
                .addComponent(lbl_student, -2, -1, 32767)
                .addGroup(layout.createSequentialGroup().addComponent(lbl_1, -2, -1, 32767))
                .addGroup(layout.createSequentialGroup().addComponent(btn_md5, -2, -1, 32767))
                .addGroup(layout.createSequentialGroup().addComponent(btn_sha, -2, -1, 32767))
                .addGroup(layout.createSequentialGroup().addComponent(btn_file, -2, -1, 32767))
                .addGroup(layout.createSequentialGroup().addComponent(btn_ssl, -2, -1, 32767))
                .addGroup(layout.createSequentialGroup().addComponent(btn_bcrypt, -2, -1, 32767))
                .addGroup(layout.createSequentialGroup().addComponent(btn_sql, -2, -1, 32767))
                .addGroup(layout.createSequentialGroup().addComponent(btn_history, -2, -1, 32767))).addContainerGap());
        layout.setVerticalGroup(layout.createSequentialGroup().addContainerGap()
                .addComponent(lbl_student, -2, -1, -2).addGap(8)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(lbl_1, -2, -1, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(btn_md5, -2, -1, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(btn_sha, -2, -1, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(btn_file, -2, -1, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(btn_ssl, -2, -1, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(btn_bcrypt, -2, -1, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(btn_sql, -2, -1, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(btn_history, -2, -1, -2)).addGap(6).addContainerGap());
        pack();
    }//GEN-END:initComponents

    private void btn_md5ActionPerformed(java.awt.event.ActionEvent evt) {//GEN-FIRST:event_btn_md5ActionPerformed
        new frm_MD5().setVisible(true);
    }//GEN-LAST:event_btn_md5ActionPerformed

    private void btn_shaActionPerformed(java.awt.event.ActionEvent evt) {//GEN-FIRST:event_btn_shaActionPerformed
        new frm_SHA().setVisible(true);
    }//GEN-LAST:event_btn_shaActionPerformed

    private void btn_fileActionPerformed(java.awt.event.ActionEvent evt) {//GEN-FIRST:event_btn_fileActionPerformed
        new frm_FileHash().setVisible(true);
    }//GEN-LAST:event_btn_fileActionPerformed

    private void btn_sslActionPerformed(java.awt.event.ActionEvent evt) {//GEN-FIRST:event_btn_sslActionPerformed
        new frm_SSL().setVisible(true);
    }//GEN-LAST:event_btn_sslActionPerformed

    private void btn_bcryptActionPerformed(java.awt.event.ActionEvent evt) {//GEN-FIRST:event_btn_bcryptActionPerformed
        new frm_BCrypt().setVisible(true);
    }//GEN-LAST:event_btn_bcryptActionPerformed

    private void btn_sqlActionPerformed(java.awt.event.ActionEvent evt) {//GEN-FIRST:event_btn_sqlActionPerformed
        new frm_KetNoiSQL().setVisible(true);
    }//GEN-LAST:event_btn_sqlActionPerformed

    private void btn_historyActionPerformed(java.awt.event.ActionEvent evt) {//GEN-FIRST:event_btn_historyActionPerformed
        new frm_LichSu().setVisible(true);
    }//GEN-LAST:event_btn_historyActionPerformed

    public static void main(String[] args) {
        SwingUtilities.invokeLater(() -> new frm_Menu().setVisible(true));
    }
    // Variables declaration - do not modify//GEN-BEGIN:variables
    private javax.swing.JLabel lbl_student;
    private javax.swing.JLabel lbl_1;
    private javax.swing.JButton btn_md5;
    private javax.swing.JButton btn_sha;
    private javax.swing.JButton btn_file;
    private javax.swing.JButton btn_ssl;
    private javax.swing.JButton btn_bcrypt;
    private javax.swing.JButton btn_sql;
    private javax.swing.JButton btn_history;
    // End of variables declaration//GEN-END:variables
}
