package week_05;

import javax.swing.*;
import java.nio.file.*;

public class frm_BCrypt extends JFrame {
    
    public frm_BCrypt() {
        initComponents();
        setLocationRelativeTo(null);
        
    }

    private void initComponents() {//GEN-BEGIN:initComponents
        lbl_student = new javax.swing.JLabel("Nguyễn Hồ Trường Tam  •  MSSV 1150080156");
        lbl_student.setFont(new java.awt.Font("Dialog", java.awt.Font.BOLD, 16));
        lbl_1 = new javax.swing.JLabel();
        lbl_1.setText("Username");
        txt_user = new javax.swing.JTextField();
        txt_user.setText("sinhvien01");
        lbl_3 = new javax.swing.JLabel();
        lbl_3.setText("Password");
        txt_password = new javax.swing.JPasswordField();
        btn_hash = new javax.swing.JButton();
        btn_hash.setText("Hash Password");
        btn_hash.addActionListener(this::btn_hashActionPerformed);
        btn_verify = new javax.swing.JButton();
        btn_verify.setText("Verify Password");
        btn_verify.addActionListener(this::btn_verifyActionPerformed);
        lbl_7 = new javax.swing.JLabel();
        lbl_7.setText("BCrypt (cost 12)");
        scroll_hash = new javax.swing.JScrollPane();
        txt_hash = new javax.swing.JTextArea();
        txt_hash.setRows(3);
        txt_hash.setLineWrap(true);
        scroll_hash.setViewportView(txt_hash);
        btn_register = new javax.swing.JButton();
        btn_register.setText("Register SQL");
        btn_register.addActionListener(this::btn_registerActionPerformed);
        btn_login = new javax.swing.JButton();
        btn_login.setText("Login SQL");
        btn_login.addActionListener(this::btn_loginActionPerformed);
        lbl_status = new javax.swing.JLabel();
        lbl_status.setText("Sẵn sàng.");
        setDefaultCloseOperation(2);
        setTitle("BCrypt Password");
        var layout = new GroupLayout(getContentPane());
        getContentPane().setLayout(layout);
        layout.setHorizontalGroup(layout.createSequentialGroup().addContainerGap().addGroup(layout.createParallelGroup()
                .addComponent(lbl_student, -2, -1, 32767)
                .addGroup(layout.createSequentialGroup().addComponent(lbl_1, -2, -1, -2).addGap(8).addComponent(txt_user, -2, 150, 32767))
                .addGroup(layout.createSequentialGroup().addComponent(lbl_3, -2, -1, -2).addGap(8).addComponent(txt_password, -2, 150, 32767))
                .addGroup(layout.createSequentialGroup().addComponent(btn_hash, -2, -1, -2).addGap(8).addComponent(btn_verify, -2, -1, -2))
                .addGroup(layout.createSequentialGroup().addComponent(lbl_7, -2, -1, 32767))
                .addGroup(layout.createSequentialGroup().addComponent(scroll_hash, -2, 620, 32767))
                .addGroup(layout.createSequentialGroup().addComponent(btn_register, -2, -1, -2).addGap(8).addComponent(btn_login, -2, -1, -2))
                .addGroup(layout.createSequentialGroup().addComponent(lbl_status, -2, 620, 32767))).addContainerGap());
        layout.setVerticalGroup(layout.createSequentialGroup().addContainerGap()
                .addComponent(lbl_student, -2, -1, -2).addGap(8)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(lbl_1, -2, -1, -2).addComponent(txt_user, -2, -1, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(lbl_3, -2, -1, -2).addComponent(txt_password, -2, -1, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(btn_hash, -2, -1, -2).addComponent(btn_verify, -2, -1, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(lbl_7, -2, -1, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(scroll_hash, -2, -1, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(btn_register, -2, -1, -2).addComponent(btn_login, -2, -1, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(lbl_status, -2, -1, -2)).addGap(6).addContainerGap());
        pack();
    }//GEN-END:initComponents

    private void btn_hashActionPerformed(java.awt.event.ActionEvent evt) {//GEN-FIRST:event_btn_hashActionPerformed
        String password = new String(txt_password.getPassword());
        FormTask.run(this, lbl_status, () -> {
            long start = System.nanoTime();
            String h = BCryptUtil.hash(password);
            long ms = (System.nanoTime()-start)/1_000_000;
            return () -> { txt_hash.setText(h); lbl_status.setText("Cost 12 · 60 ký tự · " + ms + " ms"); };
        });
    }//GEN-LAST:event_btn_hashActionPerformed

    private void btn_verifyActionPerformed(java.awt.event.ActionEvent evt) {//GEN-FIRST:event_btn_verifyActionPerformed
        String password = new String(txt_password.getPassword());
        String hash = txt_hash.getText().trim();
        FormTask.run(this, lbl_status, () -> {
            boolean ok = BCryptUtil.verify(password,hash);
            return () -> { lbl_status.setText(ok ? "Đúng mật khẩu." : "Sai mật khẩu."); };
        });
    }//GEN-LAST:event_btn_verifyActionPerformed

    private void btn_registerActionPerformed(java.awt.event.ActionEvent evt) {//GEN-FIRST:event_btn_registerActionPerformed
        String password = new String(txt_password.getPassword());
        String user = txt_user.getText();
        FormTask.run(this, lbl_status, () -> {
            UserDao.register(user,password);
            return () -> { lbl_status.setText("Đăng ký thành công."); };
        });
    }//GEN-LAST:event_btn_registerActionPerformed

    private void btn_loginActionPerformed(java.awt.event.ActionEvent evt) {//GEN-FIRST:event_btn_loginActionPerformed
        String password = new String(txt_password.getPassword());
        String user = txt_user.getText();
        FormTask.run(this, lbl_status, () -> {
            boolean ok = UserDao.login(user,password);
            return () -> { lbl_status.setText(ok ? "Đăng nhập thành công." : "Sai tên đăng nhập hoặc mật khẩu."); };
        });
    }//GEN-LAST:event_btn_loginActionPerformed

    public static void main(String[] args) {
        SwingUtilities.invokeLater(() -> new frm_BCrypt().setVisible(true));
    }
    // Variables declaration - do not modify//GEN-BEGIN:variables
    private javax.swing.JLabel lbl_student;
    private javax.swing.JLabel lbl_1;
    private javax.swing.JTextField txt_user;
    private javax.swing.JLabel lbl_3;
    private javax.swing.JPasswordField txt_password;
    private javax.swing.JButton btn_hash;
    private javax.swing.JButton btn_verify;
    private javax.swing.JLabel lbl_7;
    private javax.swing.JScrollPane scroll_hash;
    private javax.swing.JTextArea txt_hash;
    private javax.swing.JButton btn_register;
    private javax.swing.JButton btn_login;
    private javax.swing.JLabel lbl_status;
    // End of variables declaration//GEN-END:variables
}
