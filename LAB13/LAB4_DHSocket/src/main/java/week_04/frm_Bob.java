package week_04;

import java.security.KeyPair;
import java.security.PublicKey;
import java.util.Arrays;

public class frm_Bob extends javax.swing.JFrame {
    public frm_Bob() {
        initComponents();
        setLocationRelativeTo(null);
    }

    private KeyPair myKeyPair;
    private PublicKey peerKey;
    private byte[] secret;

    private void resetSecret() {
        if (secret != null) {
            Arrays.fill(secret, (byte) 0);
            secret = null;
        }
        txt_secret.setText("");
        txt_fingerprint.setText("");
        txt_deskey.setText("");
    }

    @Override
    public void dispose() {
        resetSecret();
        myKeyPair = null;
        peerKey = null;
        super.dispose();
    }

    private void report(String action, String status) {
        SwingTask.event(lbl_status, status, "Bob", action, true);
    }

    private void error(String action, Exception ex) {
        SwingTask.event(lbl_status, "Thao tác thất bại.", "Bob", action, false);
        SwingTask.error(this, ex.getMessage());
    }

    @SuppressWarnings("unchecked")
    private void initComponents() {//GEN-BEGIN:initComponents
        java.awt.GridBagConstraints constraints;

        jLabelTitle = new javax.swing.JLabel();
        btn_generate = new javax.swing.JButton();
        jLabelSavePub = new javax.swing.JLabel();
        jLabelMy = new javax.swing.JLabel();
        txt_mykey_scroll = new javax.swing.JScrollPane();
        txt_mykey = new javax.swing.JTextArea();
        btn_display = new javax.swing.JButton();
        jLabelReadPub = new javax.swing.JLabel();
        jLabelPeer = new javax.swing.JLabel();
        txt_peerkey_scroll = new javax.swing.JScrollPane();
        txt_peerkey = new javax.swing.JTextArea();
        btn_secret = new javax.swing.JButton();
        jLabelSecret = new javax.swing.JLabel();
        txt_secret_scroll = new javax.swing.JScrollPane();
        txt_secret = new javax.swing.JTextArea();
        jLabelFingerprint = new javax.swing.JLabel();
        txt_fingerprint = new javax.swing.JTextField();
        jLabelCompare = new javax.swing.JLabel();
        btn_encryptkey = new javax.swing.JButton();
        jLabelSaveDes = new javax.swing.JLabel();
        jLabelDes = new javax.swing.JLabel();
        txt_deskey = new javax.swing.JTextField();
        lbl_status = new javax.swing.JLabel();

        setDefaultCloseOperation(javax.swing.WindowConstants.DISPOSE_ON_CLOSE);
        setTitle("Bob - Diffie-Hellman");
        getContentPane().setLayout(new java.awt.GridBagLayout());

        jLabelTitle.setText("BOB - TRAO ĐỔI KHÓA DIFFIE-HELLMAN");
        jLabelTitle.setFont(new java.awt.Font("Segoe UI", java.awt.Font.BOLD, 18));
        jLabelTitle.setPreferredSize(new java.awt.Dimension(625, 34));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 0;
        constraints.gridy = 0;
        constraints.gridwidth = 3;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(10, 14, 3, 9);
        getContentPane().add(jLabelTitle, constraints);

        btn_generate.setText("Bob's Key Generate");
        btn_generate.setPreferredSize(new java.awt.Dimension(200, 30));
        btn_generate.addActionListener(this::btn_generateActionPerformed);
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 1;
        constraints.gridy = 1;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 4, 3, 9);
        getContentPane().add(btn_generate, constraints);

        jLabelSavePub.setText("→ lưu data_lab4\\B.pub");
        jLabelSavePub.setPreferredSize(new java.awt.Dimension(205, 22));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 2;
        constraints.gridy = 1;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 4, 3, 9);
        getContentPane().add(jLabelSavePub, constraints);

        jLabelMy.setText("Bob public key:");
        jLabelMy.setPreferredSize(new java.awt.Dimension(125, 22));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 0;
        constraints.gridy = 2;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 14, 3, 9);
        getContentPane().add(jLabelMy, constraints);

        txt_mykey.setEditable(false);
        txt_mykey.setLineWrap(true);
        txt_mykey.setWrapStyleWord(false);
        txt_mykey_scroll.setViewportView(txt_mykey);
        txt_mykey_scroll.setPreferredSize(new java.awt.Dimension(490, 63));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 1;
        constraints.gridy = 2;
        constraints.gridwidth = 2;
        constraints.weightx = 1.0;
        constraints.fill = java.awt.GridBagConstraints.BOTH;
        constraints.weighty = 1.0;
        constraints.anchor = java.awt.GridBagConstraints.NORTHWEST;
        constraints.insets = new java.awt.Insets(3, 4, 3, 9);
        getContentPane().add(txt_mykey_scroll, constraints);

        btn_display.setText("Alice's Key Display");
        btn_display.setPreferredSize(new java.awt.Dimension(200, 30));
        btn_display.addActionListener(this::btn_displayActionPerformed);
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 1;
        constraints.gridy = 3;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 4, 3, 9);
        getContentPane().add(btn_display, constraints);

        jLabelReadPub.setText("← đọc data_lab4\\A.pub");
        jLabelReadPub.setPreferredSize(new java.awt.Dimension(205, 22));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 2;
        constraints.gridy = 3;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 4, 3, 9);
        getContentPane().add(jLabelReadPub, constraints);

        jLabelPeer.setText("Alice public key:");
        jLabelPeer.setPreferredSize(new java.awt.Dimension(125, 22));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 0;
        constraints.gridy = 4;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 14, 3, 9);
        getContentPane().add(jLabelPeer, constraints);

        txt_peerkey.setEditable(false);
        txt_peerkey.setLineWrap(true);
        txt_peerkey.setWrapStyleWord(false);
        txt_peerkey_scroll.setViewportView(txt_peerkey);
        txt_peerkey_scroll.setPreferredSize(new java.awt.Dimension(490, 63));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 1;
        constraints.gridy = 4;
        constraints.gridwidth = 2;
        constraints.weightx = 1.0;
        constraints.fill = java.awt.GridBagConstraints.BOTH;
        constraints.weighty = 1.0;
        constraints.anchor = java.awt.GridBagConstraints.NORTHWEST;
        constraints.insets = new java.awt.Insets(3, 4, 3, 9);
        getContentPane().add(txt_peerkey_scroll, constraints);

        btn_secret.setText("Make Secret Key");
        btn_secret.setPreferredSize(new java.awt.Dimension(200, 30));
        btn_secret.addActionListener(this::btn_secretActionPerformed);
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 1;
        constraints.gridy = 5;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 4, 3, 9);
        getContentPane().add(btn_secret, constraints);

        jLabelSecret.setText("Shared secret:");
        jLabelSecret.setPreferredSize(new java.awt.Dimension(125, 22));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 0;
        constraints.gridy = 6;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 14, 3, 9);
        getContentPane().add(jLabelSecret, constraints);

        txt_secret.setEditable(false);
        txt_secret.setLineWrap(true);
        txt_secret.setWrapStyleWord(false);
        txt_secret_scroll.setViewportView(txt_secret);
        txt_secret_scroll.setPreferredSize(new java.awt.Dimension(490, 63));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 1;
        constraints.gridy = 6;
        constraints.gridwidth = 2;
        constraints.weightx = 1.0;
        constraints.fill = java.awt.GridBagConstraints.BOTH;
        constraints.weighty = 1.0;
        constraints.anchor = java.awt.GridBagConstraints.NORTHWEST;
        constraints.insets = new java.awt.Insets(3, 4, 3, 9);
        getContentPane().add(txt_secret_scroll, constraints);

        jLabelFingerprint.setText("Vân tay SHA-256:");
        jLabelFingerprint.setPreferredSize(new java.awt.Dimension(125, 22));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 0;
        constraints.gridy = 7;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 14, 3, 9);
        getContentPane().add(jLabelFingerprint, constraints);

        txt_fingerprint.setEditable(false);
        txt_fingerprint.setPreferredSize(new java.awt.Dimension(192, 28));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 1;
        constraints.gridy = 7;
        constraints.weightx = 1.0;
        constraints.fill = java.awt.GridBagConstraints.HORIZONTAL;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 4, 3, 9);
        getContentPane().add(txt_fingerprint, constraints);

        jLabelCompare.setText("(so sánh với form bên kia)");
        jLabelCompare.setPreferredSize(new java.awt.Dimension(205, 22));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 2;
        constraints.gridy = 7;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 4, 3, 9);
        getContentPane().add(jLabelCompare, constraints);

        btn_encryptkey.setText("Encrypt Secret Key");
        btn_encryptkey.setPreferredSize(new java.awt.Dimension(200, 30));
        btn_encryptkey.addActionListener(this::btn_encryptkeyActionPerformed);
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 1;
        constraints.gridy = 8;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 4, 3, 9);
        getContentPane().add(btn_encryptkey, constraints);

        jLabelSaveDes.setText("→ lưu data_lab4\\B.txt");
        jLabelSaveDes.setPreferredSize(new java.awt.Dimension(205, 22));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 2;
        constraints.gridy = 8;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 4, 3, 9);
        getContentPane().add(jLabelSaveDes, constraints);

        jLabelDes.setText("Khóa DES (HEX):");
        jLabelDes.setPreferredSize(new java.awt.Dimension(125, 22));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 0;
        constraints.gridy = 9;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 14, 3, 9);
        getContentPane().add(jLabelDes, constraints);

        txt_deskey.setEditable(false);
        txt_deskey.setPreferredSize(new java.awt.Dimension(192, 28));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 1;
        constraints.gridy = 9;
        constraints.weightx = 1.0;
        constraints.fill = java.awt.GridBagConstraints.HORIZONTAL;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 4, 3, 9);
        getContentPane().add(txt_deskey, constraints);

        lbl_status.setText("Sẵn sàng.");
        lbl_status.setPreferredSize(new java.awt.Dimension(630, 28));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 0;
        constraints.gridy = 10;
        constraints.gridwidth = 3;
        constraints.weightx = 1.0;
        constraints.fill = java.awt.GridBagConstraints.HORIZONTAL;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 14, 3, 9);
        getContentPane().add(lbl_status, constraints);

        pack();
    }//GEN-END:initComponents

    private void btn_generateActionPerformed(java.awt.event.ActionEvent evt) {//GEN-FIRST:event_btn_generateActionPerformed
        try {
            KeyPair generated = CryptoUtil.generateDhKeyPair(LocalExchange.loadPublicKey("A.pub"));
            LocalExchange.savePublicKey("B.pub", generated.getPublic());
            myKeyPair = generated;
            peerKey = null;
            resetSecret();
            txt_peerkey.setText("");
            txt_mykey.setText(CryptoUtil.toBase64(generated.getPublic().getEncoded()));
            report("GENERATE_KEY", "Đã lưu data_lab4\\B.pub.");
        } catch (Exception ex) {
            error("GENERATE_KEY", ex);
        }
    }//GEN-LAST:event_btn_generateActionPerformed

    private void btn_displayActionPerformed(java.awt.event.ActionEvent evt) {//GEN-FIRST:event_btn_displayActionPerformed
        try {
            PublicKey imported = LocalExchange.loadPublicKey("A.pub");
            resetSecret();
            peerKey = imported;
            txt_peerkey.setText(CryptoUtil.toBase64(imported.getEncoded()));
            report("READ_A.PUB", "Đã đọc khóa công khai của Alice.");
        } catch (Exception ex) {
            error("READ_A.PUB", ex);
        }
    }//GEN-LAST:event_btn_displayActionPerformed

    private void btn_secretActionPerformed(java.awt.event.ActionEvent evt) {//GEN-FIRST:event_btn_secretActionPerformed
        try {
            if (myKeyPair == null || peerKey == null) {
                throw new IllegalStateException("Bấm Generate và Display trước.");
            }
            resetSecret();
            secret = CryptoUtil.sharedSecret(myKeyPair.getPrivate(), peerKey);
            txt_secret.setText(CryptoUtil.toHex(secret));
            txt_fingerprint.setText(CryptoUtil.fingerprint(secret));
            report("MAKE_SECRET", "Bí mật chung " + secret.length + " byte.");
        } catch (Exception ex) {
            error("MAKE_SECRET", ex);
        }
    }//GEN-LAST:event_btn_secretActionPerformed

    private void btn_encryptkeyActionPerformed(java.awt.event.ActionEvent evt) {//GEN-FIRST:event_btn_encryptkeyActionPerformed
        try {
            if (secret == null) {
                throw new IllegalStateException("Bấm Make Secret Key trước.");
            }
            String key = CryptoUtil.toHex(CryptoUtil.deriveDesKey(secret));
            LocalExchange.saveText("B.txt", key);
            txt_deskey.setText(key);
            report("SAVE_B.TXT", "Đã lưu khóa DES vào data_lab4\\B.txt.");
        } catch (Exception ex) {
            error("SAVE_B.TXT", ex);
        }
    }//GEN-LAST:event_btn_encryptkeyActionPerformed

    public static void main(String[] args) {
        SwingTask.show(frm_Bob::new);
    }

    // Variables declaration - do not modify//GEN-BEGIN:variables
    private javax.swing.JLabel jLabelTitle;
    private javax.swing.JButton btn_generate;
    private javax.swing.JLabel jLabelSavePub;
    private javax.swing.JLabel jLabelMy;
    private javax.swing.JScrollPane txt_mykey_scroll;
    private javax.swing.JTextArea txt_mykey;
    private javax.swing.JButton btn_display;
    private javax.swing.JLabel jLabelReadPub;
    private javax.swing.JLabel jLabelPeer;
    private javax.swing.JScrollPane txt_peerkey_scroll;
    private javax.swing.JTextArea txt_peerkey;
    private javax.swing.JButton btn_secret;
    private javax.swing.JLabel jLabelSecret;
    private javax.swing.JScrollPane txt_secret_scroll;
    private javax.swing.JTextArea txt_secret;
    private javax.swing.JLabel jLabelFingerprint;
    private javax.swing.JTextField txt_fingerprint;
    private javax.swing.JLabel jLabelCompare;
    private javax.swing.JButton btn_encryptkey;
    private javax.swing.JLabel jLabelSaveDes;
    private javax.swing.JLabel jLabelDes;
    private javax.swing.JTextField txt_deskey;
    private javax.swing.JLabel lbl_status;
    // End of variables declaration//GEN-END:variables
}
