package week_05;

import javax.swing.*;
import java.nio.file.*;

public class frm_SSL extends JFrame {
    private java.security.cert.X509Certificate certificate;
    public frm_SSL() {
        initComponents();
        setLocationRelativeTo(null);
        
    }

    private void initComponents() {//GEN-BEGIN:initComponents
        lbl_student = new javax.swing.JLabel("Nguyễn Hồ Trường Tam  •  MSSV 1150080156");
        lbl_student.setFont(new java.awt.Font("Dialog", java.awt.Font.BOLD, 16));
        lbl_1 = new javax.swing.JLabel();
        lbl_1.setText("Common Name (CN)");
        txt_cn = new javax.swing.JTextField();
        txt_cn.setText("lab5.local");
        lbl_3 = new javax.swing.JLabel();
        lbl_3.setText("Organization (O)");
        txt_o = new javax.swing.JTextField();
        txt_o.setText("Truong Dai hoc");
        lbl_5 = new javax.swing.JLabel();
        lbl_5.setText("Unit (OU)");
        txt_ou = new javax.swing.JTextField();
        txt_ou.setText("Khoa CNTT");
        lbl_7 = new javax.swing.JLabel();
        lbl_7.setText("Locality (L)");
        txt_l = new javax.swing.JTextField();
        txt_l.setText("Ho Chi Minh");
        lbl_9 = new javax.swing.JLabel();
        lbl_9.setText("State (ST)");
        txt_st = new javax.swing.JTextField();
        txt_st.setText("Ho Chi Minh");
        lbl_11 = new javax.swing.JLabel();
        lbl_11.setText("Country (C)");
        txt_c = new javax.swing.JTextField();
        txt_c.setText("VN");
        btn_generate = new javax.swing.JButton();
        btn_generate.setText("Generate Certificate");
        btn_generate.addActionListener(this::btn_generateActionPerformed);
        btn_save = new javax.swing.JButton();
        btn_save.setText("Save Certificate");
        btn_save.addActionListener(this::btn_saveActionPerformed);
        lbl_15 = new javax.swing.JLabel();
        lbl_15.setText("Thông tin chứng chỉ");
        scroll_info = new javax.swing.JScrollPane();
        txt_info = new javax.swing.JTextArea();
        txt_info.setRows(9);
        txt_info.setLineWrap(true);
        txt_info.setEditable(false);
        scroll_info.setViewportView(txt_info);
        lbl_17 = new javax.swing.JLabel();
        lbl_17.setText("Chứng chỉ PEM");
        scroll_certificate = new javax.swing.JScrollPane();
        txt_certificate = new javax.swing.JTextArea();
        txt_certificate.setRows(5);
        txt_certificate.setLineWrap(true);
        txt_certificate.setEditable(false);
        scroll_certificate.setViewportView(txt_certificate);
        lbl_status = new javax.swing.JLabel();
        lbl_status.setText("Sẵn sàng.");
        setDefaultCloseOperation(2);
        setTitle("X.509 Certificate");
        var layout = new GroupLayout(getContentPane());
        getContentPane().setLayout(layout);
        layout.setHorizontalGroup(layout.createSequentialGroup().addContainerGap().addGroup(layout.createParallelGroup()
                .addComponent(lbl_student, -2, -1, 32767)
                .addGroup(layout.createSequentialGroup().addComponent(lbl_1, -2, -1, -2).addGap(8).addComponent(txt_cn, -2, 150, 32767).addGap(8).addComponent(lbl_3, -2, -1, -2).addGap(8).addComponent(txt_o, -2, 150, 32767))
                .addGroup(layout.createSequentialGroup().addComponent(lbl_5, -2, -1, -2).addGap(8).addComponent(txt_ou, -2, 150, 32767).addGap(8).addComponent(lbl_7, -2, -1, -2).addGap(8).addComponent(txt_l, -2, 150, 32767))
                .addGroup(layout.createSequentialGroup().addComponent(lbl_9, -2, -1, -2).addGap(8).addComponent(txt_st, -2, 150, 32767).addGap(8).addComponent(lbl_11, -2, -1, -2).addGap(8).addComponent(txt_c, -2, 150, 32767))
                .addGroup(layout.createSequentialGroup().addComponent(btn_generate, -2, -1, -2).addGap(8).addComponent(btn_save, -2, -1, -2))
                .addGroup(layout.createSequentialGroup().addComponent(lbl_15, -2, -1, 32767))
                .addGroup(layout.createSequentialGroup().addComponent(scroll_info, -2, 620, 32767))
                .addGroup(layout.createSequentialGroup().addComponent(lbl_17, -2, -1, 32767))
                .addGroup(layout.createSequentialGroup().addComponent(scroll_certificate, -2, 620, 32767))
                .addGroup(layout.createSequentialGroup().addComponent(lbl_status, -2, 620, 32767))).addContainerGap());
        layout.setVerticalGroup(layout.createSequentialGroup().addContainerGap()
                .addComponent(lbl_student, -2, -1, -2).addGap(8)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(lbl_1, -2, -1, -2).addComponent(txt_cn, -2, -1, -2).addComponent(lbl_3, -2, -1, -2).addComponent(txt_o, -2, -1, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(lbl_5, -2, -1, -2).addComponent(txt_ou, -2, -1, -2).addComponent(lbl_7, -2, -1, -2).addComponent(txt_l, -2, -1, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(lbl_9, -2, -1, -2).addComponent(txt_st, -2, -1, -2).addComponent(lbl_11, -2, -1, -2).addComponent(txt_c, -2, -1, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(btn_generate, -2, -1, -2).addComponent(btn_save, -2, -1, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(lbl_15, -2, -1, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(scroll_info, -2, -1, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(lbl_17, -2, -1, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(scroll_certificate, -2, -1, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(lbl_status, -2, -1, -2)).addGap(6).addContainerGap());
        pack();
    }//GEN-END:initComponents

    private void btn_generateActionPerformed(java.awt.event.ActionEvent evt) {//GEN-FIRST:event_btn_generateActionPerformed
        certificate = null;
        txt_info.setText(""); txt_certificate.setText("");
        String cn=txt_cn.getText(), o=txt_o.getText(), ou=txt_ou.getText(), l=txt_l.getText(), st=txt_st.getText(), c=txt_c.getText();
        FormTask.run(this, lbl_status, () -> {
            var cert = SSLUtil.generate(cn,o,ou,l,st,c);
            String info = SSLUtil.describe(cert), pem = SSLUtil.toPem(cert), msg = HistoryDao.tryInsertCertificate(cert);
            return () -> { certificate=cert; txt_info.setText(info); txt_certificate.setText(pem); txt_info.setCaretPosition(0); txt_certificate.setCaretPosition(0); lbl_status.setText("Chữ ký và thời hạn hợp lệ. " + msg); };
        });
    }//GEN-LAST:event_btn_generateActionPerformed

    private void btn_saveActionPerformed(java.awt.event.ActionEvent evt) {//GEN-FIRST:event_btn_saveActionPerformed
        if (certificate == null) { lbl_status.setText("Hãy tạo chứng chỉ trước."); return; }
        var fc = new JFileChooser();
        fc.setSelectedFile(new java.io.File("lab5_certificate.pem.txt"));
        if (fc.showSaveDialog(this) != JFileChooser.APPROVE_OPTION) return;
        Path target = fc.getSelectedFile().toPath();
        String pem = txt_certificate.getText();
        FormTask.run(this, lbl_status, () -> {
            Files.writeString(target, pem, java.nio.file.StandardOpenOption.CREATE_NEW);
            return () -> lbl_status.setText("Đã lưu " + target.getFileName());
        });
    }//GEN-LAST:event_btn_saveActionPerformed

    public static void main(String[] args) {
        SwingUtilities.invokeLater(() -> new frm_SSL().setVisible(true));
    }
    // Variables declaration - do not modify//GEN-BEGIN:variables
    private javax.swing.JLabel lbl_student;
    private javax.swing.JLabel lbl_1;
    private javax.swing.JTextField txt_cn;
    private javax.swing.JLabel lbl_3;
    private javax.swing.JTextField txt_o;
    private javax.swing.JLabel lbl_5;
    private javax.swing.JTextField txt_ou;
    private javax.swing.JLabel lbl_7;
    private javax.swing.JTextField txt_l;
    private javax.swing.JLabel lbl_9;
    private javax.swing.JTextField txt_st;
    private javax.swing.JLabel lbl_11;
    private javax.swing.JTextField txt_c;
    private javax.swing.JButton btn_generate;
    private javax.swing.JButton btn_save;
    private javax.swing.JLabel lbl_15;
    private javax.swing.JScrollPane scroll_info;
    private javax.swing.JTextArea txt_info;
    private javax.swing.JLabel lbl_17;
    private javax.swing.JScrollPane scroll_certificate;
    private javax.swing.JTextArea txt_certificate;
    private javax.swing.JLabel lbl_status;
    // End of variables declaration//GEN-END:variables
}
