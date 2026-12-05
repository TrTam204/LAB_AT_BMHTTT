package week_04;

import javax.swing.SwingUtilities;

public class frm_socket_Server extends javax.swing.JFrame {
    public frm_socket_Server() {
        initComponents();
        setLocationRelativeTo(null);
        btn_stop.setEnabled(false);
    }

    private ServerWorker worker;
    private int generation;

    private void log(int session, String line) {
        SwingUtilities.invokeLater(() -> {
            if (session == generation) {
                txt_log.append(line + "\n");
                txt_log.setCaretPosition(txt_log.getDocument().getLength());
            }
        });
    }

    private void stopServer() {
        if (worker != null) {
            worker.stop();
            worker = null;
            btn_start.setEnabled(true);
            btn_stop.setEnabled(false);
            txt_port.setEnabled(true);
            SwingTask.event(lbl_status, "Đã dừng server.", "Server", "STOP", true);
        }
    }

    @Override
    public void dispose() {
        stopServer();
        super.dispose();
    }

    @SuppressWarnings("unchecked")
    private void initComponents() {//GEN-BEGIN:initComponents
        java.awt.GridBagConstraints constraints;

        jLabelTitle = new javax.swing.JLabel();
        jLabelPort = new javax.swing.JLabel();
        txt_port = new javax.swing.JTextField();
        btn_start = new javax.swing.JButton();
        btn_stop = new javax.swing.JButton();
        jLabelLog = new javax.swing.JLabel();
        txt_log_scroll = new javax.swing.JScrollPane();
        txt_log = new javax.swing.JTextArea();
        lbl_status = new javax.swing.JLabel();

        setDefaultCloseOperation(javax.swing.WindowConstants.DISPOSE_ON_CLOSE);
        setTitle("Socket Server - DH + AES-GCM");
        getContentPane().setLayout(new java.awt.GridBagLayout());

        jLabelTitle.setText("TCP SOCKET SERVER (DIFFIE-HELLMAN + AES-GCM)");
        jLabelTitle.setFont(new java.awt.Font("Segoe UI", java.awt.Font.BOLD, 18));
        jLabelTitle.setPreferredSize(new java.awt.Dimension(625, 34));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 0;
        constraints.gridy = 0;
        constraints.gridwidth = 4;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(10, 14, 3, 9);
        getContentPane().add(jLabelTitle, constraints);

        jLabelPort.setText("Port:");
        jLabelPort.setPreferredSize(new java.awt.Dimension(48, 22));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 0;
        constraints.gridy = 1;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 14, 3, 9);
        getContentPane().add(jLabelPort, constraints);

        txt_port.setText("12345");
        txt_port.setPreferredSize(new java.awt.Dimension(100, 28));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 1;
        constraints.gridy = 1;
        constraints.weightx = 1.0;
        constraints.fill = java.awt.GridBagConstraints.HORIZONTAL;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 4, 3, 9);
        getContentPane().add(txt_port, constraints);

        btn_start.setText("Start");
        btn_start.setPreferredSize(new java.awt.Dimension(100, 30));
        btn_start.addActionListener(this::btn_startActionPerformed);
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 2;
        constraints.gridy = 1;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 4, 3, 9);
        getContentPane().add(btn_start, constraints);

        btn_stop.setText("Stop");
        btn_stop.setPreferredSize(new java.awt.Dimension(100, 30));
        btn_stop.addActionListener(this::btn_stopActionPerformed);
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 3;
        constraints.gridy = 1;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 4, 3, 9);
        getContentPane().add(btn_stop, constraints);

        jLabelLog.setText("Nhật ký: bản mã nhận được và bản rõ sau khi giải mã");
        jLabelLog.setPreferredSize(new java.awt.Dimension(625, 22));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 0;
        constraints.gridy = 2;
        constraints.gridwidth = 4;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 14, 3, 9);
        getContentPane().add(jLabelLog, constraints);

        txt_log.setEditable(false);
        txt_log.setLineWrap(true);
        txt_log.setWrapStyleWord(false);
        txt_log_scroll.setViewportView(txt_log);
        txt_log_scroll.setPreferredSize(new java.awt.Dimension(640, 255));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 0;
        constraints.gridy = 3;
        constraints.gridwidth = 4;
        constraints.weightx = 1.0;
        constraints.fill = java.awt.GridBagConstraints.BOTH;
        constraints.weighty = 1.0;
        constraints.anchor = java.awt.GridBagConstraints.NORTHWEST;
        constraints.insets = new java.awt.Insets(3, 14, 3, 9);
        getContentPane().add(txt_log_scroll, constraints);

        lbl_status.setText("Server chưa chạy.");
        lbl_status.setPreferredSize(new java.awt.Dimension(630, 28));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 0;
        constraints.gridy = 4;
        constraints.gridwidth = 4;
        constraints.weightx = 1.0;
        constraints.fill = java.awt.GridBagConstraints.HORIZONTAL;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 14, 3, 9);
        getContentPane().add(lbl_status, constraints);

        pack();
    }//GEN-END:initComponents

    private void btn_startActionPerformed(java.awt.event.ActionEvent evt) {//GEN-FIRST:event_btn_startActionPerformed
        try {
            int port = SocketProtocol.parsePort(txt_port.getText());
            int session = ++generation;
            ServerWorker candidate = new ServerWorker(port, line -> log(session, line));
            candidate.start();
            worker = candidate;
            btn_start.setEnabled(false);
            btn_stop.setEnabled(true);
            txt_port.setEnabled(false);
            SwingTask.event(lbl_status, "Đang chạy ở cổng " + port + ".", "Server", "START", true);
        } catch (Exception ex) {
            SwingTask.event(lbl_status, "Không mở được cổng.", "Server", "START", false);
            SwingTask.error(this, "Không mở được cổng: " + ex.getMessage());
        }
    }//GEN-LAST:event_btn_startActionPerformed

    private void btn_stopActionPerformed(java.awt.event.ActionEvent evt) {//GEN-FIRST:event_btn_stopActionPerformed
        stopServer();
    }//GEN-LAST:event_btn_stopActionPerformed

    public static void main(String[] args) {
        SwingTask.show(frm_socket_Server::new);
    }

    // Variables declaration - do not modify//GEN-BEGIN:variables
    private javax.swing.JLabel jLabelTitle;
    private javax.swing.JLabel jLabelPort;
    private javax.swing.JTextField txt_port;
    private javax.swing.JButton btn_start;
    private javax.swing.JButton btn_stop;
    private javax.swing.JLabel jLabelLog;
    private javax.swing.JScrollPane txt_log_scroll;
    private javax.swing.JTextArea txt_log;
    private javax.swing.JLabel lbl_status;
    // End of variables declaration//GEN-END:variables
}
