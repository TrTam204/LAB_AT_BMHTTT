package week_04;

public class frm_DESCS extends javax.swing.JFrame {
    public frm_DESCS() {
        initComponents();
        setLocationRelativeTo(null);
    }

    private void loadKey(String name) {
        try {
            String key = LocalExchange.loadText(name);
            if (CryptoUtil.fromHex(key).length != 8) {
                throw new IllegalArgumentException("Khóa DES phải gồm 16 ký tự HEX.");
            }
            txt_key.setText(key);
            lbl_status.setText("Đã mở khóa DES từ data_lab4\\" + name + ".");
        } catch (Exception ex) {
            txt_key.setText("");
            SwingTask.error(this, ex.getMessage());
        }
    }

    @SuppressWarnings("unchecked")
    private void initComponents() {//GEN-BEGIN:initComponents
        java.awt.GridBagConstraints constraints;

        jLabelTitle = new javax.swing.JLabel();
        jLabelKey = new javax.swing.JLabel();
        txt_key = new javax.swing.JTextField();
        btn_alicekey = new javax.swing.JButton();
        btn_bobkey = new javax.swing.JButton();
        jLabelPlain = new javax.swing.JLabel();
        txt_plaintext_scroll = new javax.swing.JScrollPane();
        txt_plaintext = new javax.swing.JTextArea();
        jLabelCipher = new javax.swing.JLabel();
        txt_ciphertext_scroll = new javax.swing.JScrollPane();
        txt_ciphertext = new javax.swing.JTextArea();
        btn_encrypt = new javax.swing.JButton();
        btn_decrypt = new javax.swing.JButton();
        btn_save = new javax.swing.JButton();
        btn_open = new javax.swing.JButton();
        lbl_status = new javax.swing.JLabel();

        setDefaultCloseOperation(javax.swing.WindowConstants.DISPOSE_ON_CLOSE);
        setTitle("DESCS - DES với khóa chung");
        getContentPane().setLayout(new java.awt.GridBagLayout());

        jLabelTitle.setText("MÃ HÓA DES BẰNG KHÓA CHUNG DIFFIE-HELLMAN");
        jLabelTitle.setFont(new java.awt.Font("Segoe UI", java.awt.Font.BOLD, 18));
        jLabelTitle.setPreferredSize(new java.awt.Dimension(625, 34));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 0;
        constraints.gridy = 0;
        constraints.gridwidth = 5;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(10, 14, 3, 9);
        getContentPane().add(jLabelTitle, constraints);

        jLabelKey.setText("Key (HEX):");
        jLabelKey.setPreferredSize(new java.awt.Dimension(100, 22));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 0;
        constraints.gridy = 1;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 14, 3, 9);
        getContentPane().add(jLabelKey, constraints);

        txt_key.setPreferredSize(new java.awt.Dimension(145, 28));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 1;
        constraints.gridy = 1;
        constraints.gridwidth = 2;
        constraints.weightx = 1.0;
        constraints.fill = java.awt.GridBagConstraints.HORIZONTAL;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 4, 3, 9);
        getContentPane().add(txt_key, constraints);

        btn_alicekey.setText("Open Alice's Key");
        btn_alicekey.setPreferredSize(new java.awt.Dimension(147, 30));
        btn_alicekey.addActionListener(this::btn_alicekeyActionPerformed);
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 3;
        constraints.gridy = 1;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 4, 3, 9);
        getContentPane().add(btn_alicekey, constraints);

        btn_bobkey.setText("Open Bob's Key");
        btn_bobkey.setPreferredSize(new java.awt.Dimension(147, 30));
        btn_bobkey.addActionListener(this::btn_bobkeyActionPerformed);
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 4;
        constraints.gridy = 1;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 4, 3, 9);
        getContentPane().add(btn_bobkey, constraints);

        jLabelPlain.setText("Plaintext:");
        jLabelPlain.setPreferredSize(new java.awt.Dimension(100, 22));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 0;
        constraints.gridy = 2;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 14, 3, 9);
        getContentPane().add(jLabelPlain, constraints);

        txt_plaintext.setLineWrap(true);
        txt_plaintext.setWrapStyleWord(true);
        txt_plaintext_scroll.setViewportView(txt_plaintext);
        txt_plaintext_scroll.setPreferredSize(new java.awt.Dimension(540, 85));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 1;
        constraints.gridy = 2;
        constraints.gridwidth = 4;
        constraints.weightx = 1.0;
        constraints.fill = java.awt.GridBagConstraints.BOTH;
        constraints.weighty = 1.0;
        constraints.anchor = java.awt.GridBagConstraints.NORTHWEST;
        constraints.insets = new java.awt.Insets(3, 4, 3, 9);
        getContentPane().add(txt_plaintext_scroll, constraints);

        jLabelCipher.setText("Ciphertext:");
        jLabelCipher.setPreferredSize(new java.awt.Dimension(100, 22));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 0;
        constraints.gridy = 3;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 14, 3, 9);
        getContentPane().add(jLabelCipher, constraints);

        txt_ciphertext.setLineWrap(true);
        txt_ciphertext.setWrapStyleWord(true);
        txt_ciphertext_scroll.setViewportView(txt_ciphertext);
        txt_ciphertext_scroll.setPreferredSize(new java.awt.Dimension(540, 85));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 1;
        constraints.gridy = 3;
        constraints.gridwidth = 4;
        constraints.weightx = 1.0;
        constraints.fill = java.awt.GridBagConstraints.BOTH;
        constraints.weighty = 1.0;
        constraints.anchor = java.awt.GridBagConstraints.NORTHWEST;
        constraints.insets = new java.awt.Insets(3, 4, 3, 9);
        getContentPane().add(txt_ciphertext_scroll, constraints);

        btn_encrypt.setText("Encrypt");
        btn_encrypt.setPreferredSize(new java.awt.Dimension(100, 30));
        btn_encrypt.addActionListener(this::btn_encryptActionPerformed);
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 1;
        constraints.gridy = 4;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 4, 3, 9);
        getContentPane().add(btn_encrypt, constraints);

        btn_decrypt.setText("Decrypt");
        btn_decrypt.setPreferredSize(new java.awt.Dimension(100, 30));
        btn_decrypt.addActionListener(this::btn_decryptActionPerformed);
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 2;
        constraints.gridy = 4;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 4, 3, 9);
        getContentPane().add(btn_decrypt, constraints);

        btn_save.setText("Save to File");
        btn_save.setPreferredSize(new java.awt.Dimension(130, 30));
        btn_save.addActionListener(this::btn_saveActionPerformed);
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 3;
        constraints.gridy = 4;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 4, 3, 9);
        getContentPane().add(btn_save, constraints);

        btn_open.setText("Open File");
        btn_open.setPreferredSize(new java.awt.Dimension(120, 30));
        btn_open.addActionListener(this::btn_openActionPerformed);
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 4;
        constraints.gridy = 4;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 4, 3, 9);
        getContentPane().add(btn_open, constraints);

        lbl_status.setText("Bấm Open Alice's Key hoặc Open Bob's Key.");
        lbl_status.setPreferredSize(new java.awt.Dimension(630, 28));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 0;
        constraints.gridy = 5;
        constraints.gridwidth = 5;
        constraints.weightx = 1.0;
        constraints.fill = java.awt.GridBagConstraints.HORIZONTAL;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 14, 3, 9);
        getContentPane().add(lbl_status, constraints);

        pack();
    }//GEN-END:initComponents

    private void btn_alicekeyActionPerformed(java.awt.event.ActionEvent evt) {//GEN-FIRST:event_btn_alicekeyActionPerformed
        loadKey("A.txt");
    }//GEN-LAST:event_btn_alicekeyActionPerformed

    private void btn_bobkeyActionPerformed(java.awt.event.ActionEvent evt) {//GEN-FIRST:event_btn_bobkeyActionPerformed
        loadKey("B.txt");
    }//GEN-LAST:event_btn_bobkeyActionPerformed

    private void btn_encryptActionPerformed(java.awt.event.ActionEvent evt) {//GEN-FIRST:event_btn_encryptActionPerformed
        try {
            txt_ciphertext.setText(CryptoUtil.encryptDes(txt_plaintext.getText(), txt_key.getText()));
            SwingTask.event(lbl_status, "Đã mã hóa DES.", "DESCS", "ENCRYPT", true);
        } catch (Exception ex) {
            SwingTask.event(lbl_status, "Mã hóa DES thất bại.", "DESCS", "ENCRYPT", false);
            SwingTask.error(this, ex.getMessage());
        }
    }//GEN-LAST:event_btn_encryptActionPerformed

    private void btn_decryptActionPerformed(java.awt.event.ActionEvent evt) {//GEN-FIRST:event_btn_decryptActionPerformed
        try {
            txt_plaintext.setText(CryptoUtil.decryptDes(txt_ciphertext.getText(), txt_key.getText()));
            SwingTask.event(lbl_status, "Đã giải mã DES.", "DESCS", "DECRYPT", true);
        } catch (Exception ex) {
            SwingTask.event(lbl_status, "Giải mã DES thất bại.", "DESCS", "DECRYPT", false);
            SwingTask.error(this, "Giải mã thất bại (sai khóa hoặc bản mã hỏng): " + ex.getMessage());
        }
    }//GEN-LAST:event_btn_decryptActionPerformed

    private void btn_saveActionPerformed(java.awt.event.ActionEvent evt) {//GEN-FIRST:event_btn_saveActionPerformed
        String path = FileTextIO.saveText(this, txt_ciphertext, "descs_ciphertext.txt");
        if (path != null) {
            lbl_status.setText("Đã lưu: " + path);
        }
    }//GEN-LAST:event_btn_saveActionPerformed

    private void btn_openActionPerformed(java.awt.event.ActionEvent evt) {//GEN-FIRST:event_btn_openActionPerformed
        String path = FileTextIO.openText(this, txt_ciphertext);
        if (path != null) {
            lbl_status.setText("Đã mở: " + path);
        }
    }//GEN-LAST:event_btn_openActionPerformed

    public static void main(String[] args) {
        SwingTask.show(frm_DESCS::new);
    }

    // Variables declaration - do not modify//GEN-BEGIN:variables
    private javax.swing.JLabel jLabelTitle;
    private javax.swing.JLabel jLabelKey;
    private javax.swing.JTextField txt_key;
    private javax.swing.JButton btn_alicekey;
    private javax.swing.JButton btn_bobkey;
    private javax.swing.JLabel jLabelPlain;
    private javax.swing.JScrollPane txt_plaintext_scroll;
    private javax.swing.JTextArea txt_plaintext;
    private javax.swing.JLabel jLabelCipher;
    private javax.swing.JScrollPane txt_ciphertext_scroll;
    private javax.swing.JTextArea txt_ciphertext;
    private javax.swing.JButton btn_encrypt;
    private javax.swing.JButton btn_decrypt;
    private javax.swing.JButton btn_save;
    private javax.swing.JButton btn_open;
    private javax.swing.JLabel lbl_status;
    // End of variables declaration//GEN-END:variables
}
