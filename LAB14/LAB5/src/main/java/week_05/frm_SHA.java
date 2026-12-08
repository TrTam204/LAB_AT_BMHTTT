package week_05;

import javax.swing.*;
import java.nio.file.*;

public class frm_SHA extends JFrame {
    
    public frm_SHA() {
        initComponents();
        setLocationRelativeTo(null);
        
    }

    private void initComponents() {//GEN-BEGIN:initComponents
        lbl_student = new javax.swing.JLabel("Nguyễn Hồ Trường Tam  •  MSSV 1150080156");
        lbl_student.setFont(new java.awt.Font("Dialog", java.awt.Font.BOLD, 16));
        lbl_1 = new javax.swing.JLabel();
        lbl_1.setText("Văn bản đầu vào");
        scroll_plaintext = new javax.swing.JScrollPane();
        txt_plaintext = new javax.swing.JTextArea();
        txt_plaintext.setRows(3);
        txt_plaintext.setLineWrap(true);
        scroll_plaintext.setViewportView(txt_plaintext);
        btn_sha = new javax.swing.JButton();
        btn_sha.setText("SHA Hash");
        btn_sha.addActionListener(this::btn_shaActionPerformed);
        lbl_4 = new javax.swing.JLabel();
        lbl_4.setText("SHA-1 · 160 bit (40 HEX)");
        scroll_sha1 = new javax.swing.JScrollPane();
        txt_sha1 = new javax.swing.JTextArea();
        txt_sha1.setRows(2);
        txt_sha1.setLineWrap(true);
        txt_sha1.setEditable(false);
        scroll_sha1.setViewportView(txt_sha1);
        lbl_6 = new javax.swing.JLabel();
        lbl_6.setText("SHA-256 · 256 bit (64 HEX)");
        scroll_sha256 = new javax.swing.JScrollPane();
        txt_sha256 = new javax.swing.JTextArea();
        txt_sha256.setRows(2);
        txt_sha256.setLineWrap(true);
        txt_sha256.setEditable(false);
        scroll_sha256.setViewportView(txt_sha256);
        lbl_8 = new javax.swing.JLabel();
        lbl_8.setText("SHA-512 · 512 bit (128 HEX)");
        scroll_sha512 = new javax.swing.JScrollPane();
        txt_sha512 = new javax.swing.JTextArea();
        txt_sha512.setRows(3);
        txt_sha512.setLineWrap(true);
        txt_sha512.setEditable(false);
        scroll_sha512.setViewportView(txt_sha512);
        lbl_status = new javax.swing.JLabel();
        lbl_status.setText("Sẵn sàng.");
        setDefaultCloseOperation(2);
        setTitle("SHA Hash");
        var layout = new GroupLayout(getContentPane());
        getContentPane().setLayout(layout);
        layout.setHorizontalGroup(layout.createSequentialGroup().addContainerGap().addGroup(layout.createParallelGroup()
                .addComponent(lbl_student, -2, -1, 32767)
                .addGroup(layout.createSequentialGroup().addComponent(lbl_1, -2, -1, 32767))
                .addGroup(layout.createSequentialGroup().addComponent(scroll_plaintext, -2, 620, 32767))
                .addGroup(layout.createSequentialGroup().addComponent(btn_sha, -2, -1, 32767))
                .addGroup(layout.createSequentialGroup().addComponent(lbl_4, -2, -1, 32767))
                .addGroup(layout.createSequentialGroup().addComponent(scroll_sha1, -2, 620, 32767))
                .addGroup(layout.createSequentialGroup().addComponent(lbl_6, -2, -1, 32767))
                .addGroup(layout.createSequentialGroup().addComponent(scroll_sha256, -2, 620, 32767))
                .addGroup(layout.createSequentialGroup().addComponent(lbl_8, -2, -1, 32767))
                .addGroup(layout.createSequentialGroup().addComponent(scroll_sha512, -2, 620, 32767))
                .addGroup(layout.createSequentialGroup().addComponent(lbl_status, -2, 620, 32767))).addContainerGap());
        layout.setVerticalGroup(layout.createSequentialGroup().addContainerGap()
                .addComponent(lbl_student, -2, -1, -2).addGap(8)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(lbl_1, -2, -1, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(scroll_plaintext, -2, -1, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(btn_sha, -2, -1, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(lbl_4, -2, -1, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(scroll_sha1, -2, -1, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(lbl_6, -2, -1, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(scroll_sha256, -2, -1, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(lbl_8, -2, -1, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(scroll_sha512, -2, -1, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(lbl_status, -2, -1, -2)).addGap(6).addContainerGap());
        pack();
    }//GEN-END:initComponents

    private void btn_shaActionPerformed(java.awt.event.ActionEvent evt) {//GEN-FIRST:event_btn_shaActionPerformed
        String input = txt_plaintext.getText();
        FormTask.run(this, lbl_status, () -> {
            String a = SHAUtil.sha1(input), b = SHAUtil.sha256(input), c = SHAUtil.sha512(input);
            String x = HistoryDao.tryInsertDigest("SHA-1","TEXT",null,a);
            String y = HistoryDao.tryInsertDigest("SHA-256","TEXT",null,b);
            String z = HistoryDao.tryInsertDigest("SHA-512","TEXT",null,c);
            return () -> { txt_sha1.setText(a); txt_sha256.setText(b); txt_sha512.setText(c); lbl_status.setText(x.equals(y) && y.equals(z) ? x : x + " / " + y + " / " + z); };
        });
    }//GEN-LAST:event_btn_shaActionPerformed

    public static void main(String[] args) {
        SwingUtilities.invokeLater(() -> new frm_SHA().setVisible(true));
    }
    // Variables declaration - do not modify//GEN-BEGIN:variables
    private javax.swing.JLabel lbl_student;
    private javax.swing.JLabel lbl_1;
    private javax.swing.JScrollPane scroll_plaintext;
    private javax.swing.JTextArea txt_plaintext;
    private javax.swing.JButton btn_sha;
    private javax.swing.JLabel lbl_4;
    private javax.swing.JScrollPane scroll_sha1;
    private javax.swing.JTextArea txt_sha1;
    private javax.swing.JLabel lbl_6;
    private javax.swing.JScrollPane scroll_sha256;
    private javax.swing.JTextArea txt_sha256;
    private javax.swing.JLabel lbl_8;
    private javax.swing.JScrollPane scroll_sha512;
    private javax.swing.JTextArea txt_sha512;
    private javax.swing.JLabel lbl_status;
    // End of variables declaration//GEN-END:variables
}
