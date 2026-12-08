package week_05;

import javax.swing.*;
import java.nio.file.*;

public class frm_FileHash extends JFrame {
    
    public frm_FileHash() {
        initComponents();
        setLocationRelativeTo(null);
        
    }

    private void initComponents() {//GEN-BEGIN:initComponents
        lbl_student = new javax.swing.JLabel("Nguyễn Hồ Trường Tam  •  MSSV 1150080156");
        lbl_student.setFont(new java.awt.Font("Dialog", java.awt.Font.BOLD, 16));
        lbl_1 = new javax.swing.JLabel();
        lbl_1.setText("Đường dẫn tệp");
        txt_path = new javax.swing.JTextField();
        btn_choose = new javax.swing.JButton();
        btn_choose.setText("Choose File");
        btn_choose.addActionListener(this::btn_chooseActionPerformed);
        btn_hash = new javax.swing.JButton();
        btn_hash.setText("File Hash");
        btn_hash.addActionListener(this::btn_hashActionPerformed);
        btn_save = new javax.swing.JButton();
        btn_save.setText("Save Hash");
        btn_save.addActionListener(this::btn_saveActionPerformed);
        btn_verify = new javax.swing.JButton();
        btn_verify.setText("Verify Hash");
        btn_verify.addActionListener(this::btn_verifyActionPerformed);
        lbl_7 = new javax.swing.JLabel();
        lbl_7.setText("SHA-256 (64 ký tự HEX)");
        txt_hash = new javax.swing.JTextField();
        txt_hash.setEditable(false);
        lbl_status = new javax.swing.JLabel();
        lbl_status.setText("Sẵn sàng.");
        setDefaultCloseOperation(2);
        setTitle("File Hash · SHA-256");
        var layout = new GroupLayout(getContentPane());
        getContentPane().setLayout(layout);
        layout.setHorizontalGroup(layout.createSequentialGroup().addContainerGap().addGroup(layout.createParallelGroup()
                .addComponent(lbl_student, -2, -1, 32767)
                .addGroup(layout.createSequentialGroup().addComponent(lbl_1, -2, -1, 32767))
                .addGroup(layout.createSequentialGroup().addComponent(txt_path, -2, 620, 32767))
                .addGroup(layout.createSequentialGroup().addComponent(btn_choose, -2, -1, -2).addGap(8).addComponent(btn_hash, -2, -1, -2).addGap(8).addComponent(btn_save, -2, -1, -2).addGap(8).addComponent(btn_verify, -2, -1, -2))
                .addGroup(layout.createSequentialGroup().addComponent(lbl_7, -2, -1, 32767))
                .addGroup(layout.createSequentialGroup().addComponent(txt_hash, -2, 620, 32767))
                .addGroup(layout.createSequentialGroup().addComponent(lbl_status, -2, 620, 32767))).addContainerGap());
        layout.setVerticalGroup(layout.createSequentialGroup().addContainerGap()
                .addComponent(lbl_student, -2, -1, -2).addGap(8)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(lbl_1, -2, -1, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(txt_path, -2, -1, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(btn_choose, -2, -1, -2).addComponent(btn_hash, -2, -1, -2).addComponent(btn_save, -2, -1, -2).addComponent(btn_verify, -2, -1, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(lbl_7, -2, -1, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(txt_hash, -2, -1, -2)).addGap(6)
                .addGroup(layout.createParallelGroup(javax.swing.GroupLayout.Alignment.CENTER).addComponent(lbl_status, -2, -1, -2)).addGap(6).addContainerGap());
        pack();
    }//GEN-END:initComponents

    private void btn_chooseActionPerformed(java.awt.event.ActionEvent evt) {//GEN-FIRST:event_btn_chooseActionPerformed
        var fc = new JFileChooser();
        if (fc.showOpenDialog(this)==JFileChooser.APPROVE_OPTION) { txt_path.setText(fc.getSelectedFile().getPath()); txt_hash.setText(""); lbl_status.setText("Đã chọn tệp."); }
    }//GEN-LAST:event_btn_chooseActionPerformed

    private void btn_hashActionPerformed(java.awt.event.ActionEvent evt) {//GEN-FIRST:event_btn_hashActionPerformed
        String path = txt_path.getText();
        FormTask.run(this, lbl_status, () -> {
            if (path.isBlank()) throw new IllegalArgumentException("Hãy chọn tệp.");
            Path file = Path.of(path);
            String h = FileHashUtil.sha256(file);
            String msg = HistoryDao.tryInsertDigest("SHA-256","FILE",file.getFileName().toString(),h);
            return () -> { txt_hash.setText(h); lbl_status.setText(msg); };
        });
    }//GEN-LAST:event_btn_hashActionPerformed

    private void btn_saveActionPerformed(java.awt.event.ActionEvent evt) {//GEN-FIRST:event_btn_saveActionPerformed
        String path = txt_path.getText();
        FormTask.run(this, lbl_status, () -> {
            if (path.isBlank()) throw new IllegalArgumentException("Hãy chọn tệp.");
            Path file = Path.of(path);
            Path side = FileHashUtil.saveHash(file);
            return () -> { lbl_status.setText("Đã lưu " + side.getFileName()); };
        });
    }//GEN-LAST:event_btn_saveActionPerformed

    private void btn_verifyActionPerformed(java.awt.event.ActionEvent evt) {//GEN-FIRST:event_btn_verifyActionPerformed
        String path = txt_path.getText();
        FormTask.run(this, lbl_status, () -> {
            if (path.isBlank()) throw new IllegalArgumentException("Hãy chọn tệp.");
            Path file = Path.of(path);
            boolean match = FileHashUtil.verify(file);
            return () -> { lbl_status.setText(match ? "MATCH · Tệp khớp với SHA-256 đã lưu." : "MISMATCH · Nội dung tệp đã thay đổi."); };
        });
    }//GEN-LAST:event_btn_verifyActionPerformed

    public static void main(String[] args) {
        SwingUtilities.invokeLater(() -> new frm_FileHash().setVisible(true));
    }
    // Variables declaration - do not modify//GEN-BEGIN:variables
    private javax.swing.JLabel lbl_student;
    private javax.swing.JLabel lbl_1;
    private javax.swing.JTextField txt_path;
    private javax.swing.JButton btn_choose;
    private javax.swing.JButton btn_hash;
    private javax.swing.JButton btn_save;
    private javax.swing.JButton btn_verify;
    private javax.swing.JLabel lbl_7;
    private javax.swing.JTextField txt_hash;
    private javax.swing.JLabel lbl_status;
    // End of variables declaration//GEN-END:variables
}
