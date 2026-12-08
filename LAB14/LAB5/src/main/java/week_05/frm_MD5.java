package week_05;

import javax.swing.*;
import java.nio.file.*;

public class frm_MD5 extends JFrame {
    
    public frm_MD5() {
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
        txt_plaintext.setRows(4);
        txt_plaintext.setLineWrap(true);
        scroll_plaintext.setViewportView(txt_plaintext);
        btn_md5 = new javax.swing.JButton();
        btn_md5.setText("MD5 Hash");
        btn_md5.addActionListener(this::btn_md5ActionPerformed);
        lbl_4 = new javax.swing.JLabel();
        lbl_4.setText("MD5 · 128 bit (32 ký tự HEX)");
        txt_hash = new javax.swing.JTextField();
        txt_hash.setEditable(false);
        lbl_status = new javax.swing.JLabel();
        lbl_status.setText("Sẵn sàng.");
        setDefaultCloseOperation(2);
        setTitle("MD5 Hash");
        var layout = new GroupLayout(getContentPane());
        getContentPane().setLayout(layout);
        layout.setHorizontalGroup(layout.createSequentialGroup().addContainerGap().addGroup(layout.createParallelGroup()
                .addComponent(lbl_student, -2, -1, 32767)
                .addGroup(layout.createSequentialGroup().addComponent(lbl_1, -2, -1, 32767))
                .addGroup(layout.createSequentialGroup().addComponent(scroll_plaintext, -2, 620, 32767))
                .addGroup(layout.createSequentialGroup().addComponent(btn_md5, -2, -1, 32767))
                .addGroup(layout.createSequentialGroup().addComponent(lbl_4, -2, -1, 32767))
                .addGroup(layout.createSequentialGroup().addComponent(txt_hash, -2, 620, 32767))
                .addGroup(layout.createSequentialGroup().addComponent(lbl_status, -2, 620, 32767))).addContainerGap());
        layout.setVerticalGroup(layout.createSequentialGroup().addContainerGap()
                .addComponent(lbl_student, -2, -1, -2).addGap(8)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(lbl_1, -2, -1, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(scroll_plaintext, -2, -1, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(btn_md5, -2, -1, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(lbl_4, -2, -1, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(txt_hash, -2, -1, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(lbl_status, -2, -1, -2)).addGap(6).addContainerGap());
        pack();
    }//GEN-END:initComponents

    private void btn_md5ActionPerformed(java.awt.event.ActionEvent evt) {//GEN-FIRST:event_btn_md5ActionPerformed
        String input = txt_plaintext.getText();
        FormTask.run(this, lbl_status, () -> {
            String h = MD5Util.md5(input);
            String msg = HistoryDao.tryInsertDigest("MD5","TEXT",null,h);
            return () -> { txt_hash.setText(h); lbl_status.setText("128 bit · 32 HEX " + msg); };
        });
    }//GEN-LAST:event_btn_md5ActionPerformed

    public static void main(String[] args) {
        SwingUtilities.invokeLater(() -> new frm_MD5().setVisible(true));
    }
    // Variables declaration - do not modify//GEN-BEGIN:variables
    private javax.swing.JLabel lbl_student;
    private javax.swing.JLabel lbl_1;
    private javax.swing.JScrollPane scroll_plaintext;
    private javax.swing.JTextArea txt_plaintext;
    private javax.swing.JButton btn_md5;
    private javax.swing.JLabel lbl_4;
    private javax.swing.JTextField txt_hash;
    private javax.swing.JLabel lbl_status;
    // End of variables declaration//GEN-END:variables
}
