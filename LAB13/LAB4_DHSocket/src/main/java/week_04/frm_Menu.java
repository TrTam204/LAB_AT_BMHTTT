package week_04;

public class frm_Menu extends javax.swing.JFrame {
    public frm_Menu() {
        initComponents();
        setLocationRelativeTo(null);
    }

    @SuppressWarnings("unchecked")
    private void initComponents() {//GEN-BEGIN:initComponents
        java.awt.GridBagConstraints constraints;

        jLabelTitle = new javax.swing.JLabel();
        jLabelPrompt = new javax.swing.JLabel();
        btn_alice = new javax.swing.JButton();
        btn_bob = new javax.swing.JButton();
        btn_descs = new javax.swing.JButton();
        btn_server = new javax.swing.JButton();
        btn_client = new javax.swing.JButton();
        btn_sql = new javax.swing.JButton();
        btn_history = new javax.swing.JButton();

        setDefaultCloseOperation(javax.swing.WindowConstants.EXIT_ON_CLOSE);
        setTitle("LAB 4 - Diffie-Hellman và Socket");
        getContentPane().setLayout(new java.awt.GridBagLayout());

        jLabelTitle.setText("LAB 4 - DIFFIE-HELLMAN VÀ TCP SOCKET");
        jLabelTitle.setFont(new java.awt.Font("Segoe UI", java.awt.Font.BOLD, 20));
        jLabelTitle.setPreferredSize(new java.awt.Dimension(625, 34));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 0;
        constraints.gridy = 0;
        constraints.gridwidth = 3;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(10, 14, 3, 9);
        getContentPane().add(jLabelTitle, constraints);

        jLabelPrompt.setText("Chọn form cần mở (có thể mở nhiều form cùng lúc):");
        jLabelPrompt.setPreferredSize(new java.awt.Dimension(600, 22));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 0;
        constraints.gridy = 1;
        constraints.gridwidth = 3;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 14, 3, 9);
        getContentPane().add(jLabelPrompt, constraints);

        btn_alice.setText("4.1 Alice");
        btn_alice.setPreferredSize(new java.awt.Dimension(200, 30));
        btn_alice.addActionListener(this::btn_aliceActionPerformed);
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 0;
        constraints.gridy = 2;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 14, 3, 9);
        getContentPane().add(btn_alice, constraints);

        btn_bob.setText("4.1 Bob");
        btn_bob.setPreferredSize(new java.awt.Dimension(200, 30));
        btn_bob.addActionListener(this::btn_bobActionPerformed);
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 1;
        constraints.gridy = 2;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 4, 3, 9);
        getContentPane().add(btn_bob, constraints);

        btn_descs.setText("4.1 DESCS");
        btn_descs.setPreferredSize(new java.awt.Dimension(200, 30));
        btn_descs.addActionListener(this::btn_descsActionPerformed);
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 2;
        constraints.gridy = 2;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 4, 3, 9);
        getContentPane().add(btn_descs, constraints);

        btn_server.setText("4.2 Socket Server");
        btn_server.setPreferredSize(new java.awt.Dimension(200, 30));
        btn_server.addActionListener(this::btn_serverActionPerformed);
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 0;
        constraints.gridy = 3;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 14, 3, 9);
        getContentPane().add(btn_server, constraints);

        btn_client.setText("4.2 Socket Client");
        btn_client.setPreferredSize(new java.awt.Dimension(200, 30));
        btn_client.addActionListener(this::btn_clientActionPerformed);
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 1;
        constraints.gridy = 3;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 4, 3, 9);
        getContentPane().add(btn_client, constraints);

        btn_sql.setText("Kết nối SQL Server");
        btn_sql.setPreferredSize(new java.awt.Dimension(200, 30));
        btn_sql.addActionListener(this::btn_sqlActionPerformed);
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 2;
        constraints.gridy = 3;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 4, 3, 9);
        getContentPane().add(btn_sql, constraints);

        btn_history.setText("Xem lịch sử");
        btn_history.setPreferredSize(new java.awt.Dimension(200, 30));
        btn_history.addActionListener(this::btn_historyActionPerformed);
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 0;
        constraints.gridy = 4;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 14, 3, 9);
        getContentPane().add(btn_history, constraints);

        pack();
    }//GEN-END:initComponents

    private void btn_aliceActionPerformed(java.awt.event.ActionEvent evt) {//GEN-FIRST:event_btn_aliceActionPerformed
        new frm_Alice().setVisible(true);
    }//GEN-LAST:event_btn_aliceActionPerformed

    private void btn_bobActionPerformed(java.awt.event.ActionEvent evt) {//GEN-FIRST:event_btn_bobActionPerformed
        new frm_Bob().setVisible(true);
    }//GEN-LAST:event_btn_bobActionPerformed

    private void btn_descsActionPerformed(java.awt.event.ActionEvent evt) {//GEN-FIRST:event_btn_descsActionPerformed
        new frm_DESCS().setVisible(true);
    }//GEN-LAST:event_btn_descsActionPerformed

    private void btn_serverActionPerformed(java.awt.event.ActionEvent evt) {//GEN-FIRST:event_btn_serverActionPerformed
        new frm_socket_Server().setVisible(true);
    }//GEN-LAST:event_btn_serverActionPerformed

    private void btn_clientActionPerformed(java.awt.event.ActionEvent evt) {//GEN-FIRST:event_btn_clientActionPerformed
        new frm_socket_Client().setVisible(true);
    }//GEN-LAST:event_btn_clientActionPerformed

    private void btn_sqlActionPerformed(java.awt.event.ActionEvent evt) {//GEN-FIRST:event_btn_sqlActionPerformed
        new frm_KetNoiSQL().setVisible(true);
    }//GEN-LAST:event_btn_sqlActionPerformed

    private void btn_historyActionPerformed(java.awt.event.ActionEvent evt) {//GEN-FIRST:event_btn_historyActionPerformed
        new frm_LichSu().setVisible(true);
    }//GEN-LAST:event_btn_historyActionPerformed

    public static void main(String[] args) {
        SwingTask.show(frm_Menu::new);
    }

    // Variables declaration - do not modify//GEN-BEGIN:variables
    private javax.swing.JLabel jLabelTitle;
    private javax.swing.JLabel jLabelPrompt;
    private javax.swing.JButton btn_alice;
    private javax.swing.JButton btn_bob;
    private javax.swing.JButton btn_descs;
    private javax.swing.JButton btn_server;
    private javax.swing.JButton btn_client;
    private javax.swing.JButton btn_sql;
    private javax.swing.JButton btn_history;
    // End of variables declaration//GEN-END:variables
}
