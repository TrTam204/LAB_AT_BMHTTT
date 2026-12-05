package week_04;

import java.io.IOException;
import java.net.Socket;

public class frm_socket_Client extends javax.swing.JFrame {
    public frm_socket_Client() {
        initComponents();
        setLocationRelativeTo(null);
        updateButtons();
    }

    private Socket socket;
    private SocketProtocol.Channel channel;
    private boolean sending;

    private void updateButtons() {
        btn_connect.setEnabled(socket == null);
        btn_disconnect.setEnabled(socket != null);
        btn_send.setEnabled(channel != null && !sending);
        txt_host.setEnabled(socket == null);
        txt_port.setEnabled(socket == null);
    }

    private void log(String text) {
        txt_log.append(text + "\n");
        txt_log.setCaretPosition(txt_log.getDocument().getLength());
    }

    private void closeConnection() {
        if (socket != null) {
            try {
                socket.close();
            } catch (IOException ignored) {
                // Closing an already disconnected socket is harmless.
            }
        }
        socket = null;
        channel = null;
        sending = false;
        updateButtons();
    }

    @Override
    public void dispose() {
        if (socket != null) {
            btn_disconnectActionPerformed(null);
        }
        super.dispose();
    }

    private void connectionError(Throwable error) {
        closeConnection();
        SwingTask.event(lbl_status, "Kết nối thất bại.", "Client", "CONNECT", false);
        SwingTask.error(this, "Không kết nối được (Server đã Start chưa?): " + error.getMessage());
    }

    @SuppressWarnings("unchecked")
    private void initComponents() {//GEN-BEGIN:initComponents
        java.awt.GridBagConstraints constraints;

        jLabelTitle = new javax.swing.JLabel();
        jLabelHost = new javax.swing.JLabel();
        txt_host = new javax.swing.JTextField();
        jLabelPort = new javax.swing.JLabel();
        txt_port = new javax.swing.JTextField();
        btn_connect = new javax.swing.JButton();
        btn_disconnect = new javax.swing.JButton();
        jLabelMessage = new javax.swing.JLabel();
        txt_message_scroll = new javax.swing.JScrollPane();
        txt_message = new javax.swing.JTextArea();
        btn_send = new javax.swing.JButton();
        jLabelLog = new javax.swing.JLabel();
        txt_log_scroll = new javax.swing.JScrollPane();
        txt_log = new javax.swing.JTextArea();
        lbl_status = new javax.swing.JLabel();

        setDefaultCloseOperation(javax.swing.WindowConstants.DISPOSE_ON_CLOSE);
        setTitle("Socket Client - DH + AES-GCM");
        getContentPane().setLayout(new java.awt.GridBagLayout());

        jLabelTitle.setText("TCP SOCKET CLIENT (DIFFIE-HELLMAN + AES-GCM)");
        jLabelTitle.setFont(new java.awt.Font("Segoe UI", java.awt.Font.BOLD, 18));
        jLabelTitle.setPreferredSize(new java.awt.Dimension(625, 34));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 0;
        constraints.gridy = 0;
        constraints.gridwidth = 6;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(10, 14, 3, 9);
        getContentPane().add(jLabelTitle, constraints);

        jLabelHost.setText("Server IP:");
        jLabelHost.setPreferredSize(new java.awt.Dimension(68, 22));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 0;
        constraints.gridy = 1;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 14, 3, 9);
        getContentPane().add(jLabelHost, constraints);

        txt_host.setText("127.0.0.1");
        txt_host.setPreferredSize(new java.awt.Dimension(143, 28));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 1;
        constraints.gridy = 1;
        constraints.weightx = 1.0;
        constraints.fill = java.awt.GridBagConstraints.HORIZONTAL;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 4, 3, 9);
        getContentPane().add(txt_host, constraints);

        jLabelPort.setText("Port:");
        jLabelPort.setPreferredSize(new java.awt.Dimension(37, 22));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 2;
        constraints.gridy = 1;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 4, 3, 9);
        getContentPane().add(jLabelPort, constraints);

        txt_port.setText("12345");
        txt_port.setPreferredSize(new java.awt.Dimension(69, 28));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 3;
        constraints.gridy = 1;
        constraints.weightx = 1.0;
        constraints.fill = java.awt.GridBagConstraints.HORIZONTAL;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 4, 3, 9);
        getContentPane().add(txt_port, constraints);

        btn_connect.setText("Connect");
        btn_connect.setPreferredSize(new java.awt.Dimension(103, 30));
        btn_connect.addActionListener(this::btn_connectActionPerformed);
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 4;
        constraints.gridy = 1;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 4, 3, 9);
        getContentPane().add(btn_connect, constraints);

        btn_disconnect.setText("Disconnect");
        btn_disconnect.setPreferredSize(new java.awt.Dimension(116, 30));
        btn_disconnect.addActionListener(this::btn_disconnectActionPerformed);
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 5;
        constraints.gridy = 1;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 4, 3, 9);
        getContentPane().add(btn_disconnect, constraints);

        jLabelMessage.setText("Thông điệp:");
        jLabelMessage.setPreferredSize(new java.awt.Dimension(625, 22));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 0;
        constraints.gridy = 2;
        constraints.gridwidth = 6;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 14, 3, 9);
        getContentPane().add(jLabelMessage, constraints);

        txt_message.setLineWrap(true);
        txt_message.setWrapStyleWord(true);
        txt_message_scroll.setViewportView(txt_message);
        txt_message_scroll.setPreferredSize(new java.awt.Dimension(640, 70));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 0;
        constraints.gridy = 3;
        constraints.gridwidth = 6;
        constraints.weightx = 1.0;
        constraints.fill = java.awt.GridBagConstraints.BOTH;
        constraints.weighty = 1.0;
        constraints.anchor = java.awt.GridBagConstraints.NORTHWEST;
        constraints.insets = new java.awt.Insets(3, 14, 3, 9);
        getContentPane().add(txt_message_scroll, constraints);

        btn_send.setText("Send to Server");
        btn_send.setPreferredSize(new java.awt.Dimension(160, 30));
        btn_send.addActionListener(this::btn_sendActionPerformed);
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 0;
        constraints.gridy = 4;
        constraints.gridwidth = 2;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 14, 3, 9);
        getContentPane().add(btn_send, constraints);

        jLabelLog.setText("Nhật ký phía Client:");
        jLabelLog.setPreferredSize(new java.awt.Dimension(625, 22));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 0;
        constraints.gridy = 5;
        constraints.gridwidth = 6;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 14, 3, 9);
        getContentPane().add(jLabelLog, constraints);

        txt_log.setEditable(false);
        txt_log.setLineWrap(true);
        txt_log.setWrapStyleWord(false);
        txt_log_scroll.setViewportView(txt_log);
        txt_log_scroll.setPreferredSize(new java.awt.Dimension(640, 130));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 0;
        constraints.gridy = 6;
        constraints.gridwidth = 6;
        constraints.weightx = 1.0;
        constraints.fill = java.awt.GridBagConstraints.BOTH;
        constraints.weighty = 1.0;
        constraints.anchor = java.awt.GridBagConstraints.NORTHWEST;
        constraints.insets = new java.awt.Insets(3, 14, 3, 9);
        getContentPane().add(txt_log_scroll, constraints);

        lbl_status.setText("Chưa kết nối.");
        lbl_status.setPreferredSize(new java.awt.Dimension(630, 28));
        constraints = new java.awt.GridBagConstraints();
        constraints.gridx = 0;
        constraints.gridy = 7;
        constraints.gridwidth = 6;
        constraints.weightx = 1.0;
        constraints.fill = java.awt.GridBagConstraints.HORIZONTAL;
        constraints.anchor = java.awt.GridBagConstraints.WEST;
        constraints.insets = new java.awt.Insets(3, 14, 3, 9);
        getContentPane().add(lbl_status, constraints);

        pack();
    }//GEN-END:initComponents

    private void btn_connectActionPerformed(java.awt.event.ActionEvent evt) {//GEN-FIRST:event_btn_connectActionPerformed
        String host = txt_host.getText().trim();
        int port;
        try {
            if (host.isBlank()) {
                throw new IllegalArgumentException("Nhập địa chỉ Server IP.");
            }
            port = SocketProtocol.parsePort(txt_port.getText());
        } catch (IllegalArgumentException ex) {
            connectionError(ex);
            return;
        }
        Socket candidate = new Socket();
        socket = candidate;
        updateButtons();
        lbl_status.setText("Đang kết nối...");
        record Session(SocketProtocol.Channel channel, String fingerprint) {}
        SwingTask.run(() -> {
            SocketProtocol.connect(candidate, host, port);
            SocketProtocol.Channel opened = SocketProtocol.client(candidate);
            return new Session(opened, opened.keyFingerprint());
        }, session -> {
            if (socket == candidate) {
                channel = session.channel();
                updateButtons();
                log("Đã kết nối " + host + ":" + port + " | vân tay khóa AES = " + session.fingerprint());
                SwingTask.event(lbl_status, "Đã kết nối.", "Client", "CONNECT", true);
            }
        }, error -> {
            if (socket == candidate) {
                connectionError(error);
            }
        });
    }//GEN-LAST:event_btn_connectActionPerformed

    private void btn_sendActionPerformed(java.awt.event.ActionEvent evt) {//GEN-FIRST:event_btn_sendActionPerformed
        String message = txt_message.getText();
        if (message.isEmpty()) {
            SwingTask.error(this, "Hãy nhập thông điệp.");
            return;
        }
        SocketProtocol.Channel active = channel;
        sending = true;
        updateButtons();
        SwingTask.run(() -> active.send(message), encrypted -> {
            if (channel == active) {
                sending = false;
                updateButtons();
                log("Đã gửi ciphertext: " + encrypted);
                SwingTask.event(lbl_status, "Đã gửi " + message.length() + " ký tự.", "Client", "SEND", true);
            }
        }, error -> {
            if (channel == active) {
                if (error instanceof IOException) {
                    closeConnection();
                } else {
                    sending = false;
                    updateButtons();
                }
                SwingTask.event(lbl_status, "Gửi thất bại.", "Client", "SEND", false);
                SwingTask.error(this, error.getMessage());
            }
        });
    }//GEN-LAST:event_btn_sendActionPerformed

    private void btn_disconnectActionPerformed(java.awt.event.ActionEvent evt) {//GEN-FIRST:event_btn_disconnectActionPerformed
        closeConnection();
        log("Đã ngắt kết nối.");
        SwingTask.event(lbl_status, "Đã ngắt kết nối.", "Client", "DISCONNECT", true);
    }//GEN-LAST:event_btn_disconnectActionPerformed

    public static void main(String[] args) {
        SwingTask.show(frm_socket_Client::new);
    }

    // Variables declaration - do not modify//GEN-BEGIN:variables
    private javax.swing.JLabel jLabelTitle;
    private javax.swing.JLabel jLabelHost;
    private javax.swing.JTextField txt_host;
    private javax.swing.JLabel jLabelPort;
    private javax.swing.JTextField txt_port;
    private javax.swing.JButton btn_connect;
    private javax.swing.JButton btn_disconnect;
    private javax.swing.JLabel jLabelMessage;
    private javax.swing.JScrollPane txt_message_scroll;
    private javax.swing.JTextArea txt_message;
    private javax.swing.JButton btn_send;
    private javax.swing.JLabel jLabelLog;
    private javax.swing.JScrollPane txt_log_scroll;
    private javax.swing.JTextArea txt_log;
    private javax.swing.JLabel lbl_status;
    // End of variables declaration//GEN-END:variables
}
