package week_04;

import java.io.DataInputStream;
import java.io.DataOutputStream;
import java.io.IOException;
import java.net.InetSocketAddress;
import java.net.Socket;
import java.nio.charset.StandardCharsets;
import java.security.KeyPair;
import java.security.PublicKey;
import java.util.Arrays;

public final class SocketProtocol {
    public static final int DEFAULT_PORT = 12345;
    public static final int MAX_MESSAGE_BYTES = 16000;
    private static final int MAX_ENCODED_LENGTH = 4 * ((MAX_MESSAGE_BYTES + 28 + 2) / 3);
    private static final int HANDSHAKE_TIMEOUT = 15000;

    private SocketProtocol() {}

    public static final class Channel implements AutoCloseable {
        private final Socket socket;
        private final DataInputStream in;
        private final DataOutputStream out;
        private final byte[] key;
        public String lastCiphertext;

        private Channel(Socket socket, DataInputStream in, DataOutputStream out, byte[] key) {
            this.socket = socket;
            this.in = in;
            this.out = out;
            this.key = key;
        }

        public synchronized String send(String message) throws Exception {
            if (message.getBytes(StandardCharsets.UTF_8).length > MAX_MESSAGE_BYTES) {
                throw new IllegalArgumentException("Thông điệp quá dài (> 16 000 byte UTF-8).");
            }
            String ciphertext = CryptoUtil.encryptAesGcm(message, key);
            out.writeUTF(ciphertext);
            out.flush();
            return ciphertext;
        }

        public String receive() throws Exception {
            String ciphertext = in.readUTF();
            if (ciphertext.length() > MAX_ENCODED_LENGTH
                    || CryptoUtil.fromBase64(ciphertext).length > MAX_MESSAGE_BYTES + 28) {
                throw new IOException("Khung bản mã vượt giới hạn 16 000 byte dữ liệu.");
            }
            String plaintext = CryptoUtil.decryptAesGcm(ciphertext, key);
            lastCiphertext = ciphertext;
            return plaintext;
        }

        public String keyFingerprint() throws Exception {
            return CryptoUtil.fingerprint(key);
        }

        @Override
        public void close() throws IOException {
            socket.close();
        }
    }

    static void connect(Socket socket, String host, int port) throws IOException {
        socket.connect(new InetSocketAddress(host, port), 5000);
    }

    static int parsePort(String text) {
        int port = Integer.parseInt(text.trim());
        if (port < 1 || port > 65535) {
            throw new IllegalArgumentException("Port phải từ 1 đến 65535.");
        }
        return port;
    }

    public static Channel server(Socket socket) throws Exception {
        return handshake(socket, true);
    }

    public static Channel client(Socket socket) throws Exception {
        return handshake(socket, false);
    }

    private static Channel handshake(Socket socket, boolean server) throws Exception {
        socket.setSoTimeout(HANDSHAKE_TIMEOUT);
        DataInputStream in = new DataInputStream(socket.getInputStream());
        DataOutputStream out = new DataOutputStream(socket.getOutputStream());
        KeyPair own;
        PublicKey peer;
        if (server) {
            own = CryptoUtil.generateDhKeyPair();
            sendPublicKey(out, own.getPublic());
            peer = readPublicKey(in);
        } else {
            peer = readPublicKey(in);
            own = CryptoUtil.generateDhKeyPair(peer);
            sendPublicKey(out, own.getPublic());
        }
        byte[] secret = CryptoUtil.sharedSecret(own.getPrivate(), peer);
        try {
            socket.setSoTimeout(0);
            return new Channel(socket, in, out, CryptoUtil.deriveAesKey(secret));
        } finally {
            Arrays.fill(secret, (byte) 0);
        }
    }

    private static PublicKey readPublicKey(DataInputStream in) throws Exception {
        return CryptoUtil.importPublicKey(CryptoUtil.fromBase64(in.readUTF()));
    }

    private static void sendPublicKey(DataOutputStream out, PublicKey key) throws IOException {
        out.writeUTF(CryptoUtil.toBase64(key.getEncoded()));
        out.flush();
    }
}
