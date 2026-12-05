package week_04;

import java.io.EOFException;
import java.io.IOException;
import java.net.InetSocketAddress;
import java.net.ServerSocket;
import java.net.Socket;
import java.util.function.Consumer;

/** Một kết nối mỗi lần. Stop đóng cả listener và client đang hoạt động. */
public final class ServerWorker {
    private final int port;
    private final Consumer<String> log;
    private ServerSocket serverSocket;
    private Socket activeClient;
    private volatile boolean running;

    public ServerWorker(int port, Consumer<String> log) {
        this.port = port;
        this.log = log;
    }

    public synchronized void start() throws IOException {
        if (running) {
            throw new IllegalStateException("Server đang chạy.");
        }
        ServerSocket listener = new ServerSocket();
        try {
            listener.setReuseAddress(true);
            listener.bind(new InetSocketAddress(port));
        } catch (IOException | RuntimeException ex) {
            closeQuietly(listener);
            throw ex;
        }
        serverSocket = listener;
        running = true;
        Thread thread = new Thread(() -> loop(listener), "lab4-server-" + port);
        thread.setDaemon(true);
        log.accept("Server đang nghe cổng " + port + ". Chờ client...");
        thread.start();
    }

    public synchronized void stop() {
        running = false;
        closeQuietly(serverSocket);
        closeQuietly(activeClient);
        activeClient = null;
    }

    public boolean isRunning() {
        return running;
    }

    private void loop(ServerSocket listener) {
        while (!listener.isClosed()) {
            try (Socket socket = listener.accept()) {
                synchronized (this) {
                    if (listener.isClosed()) {
                        break;
                    }
                    activeClient = socket;
                }
                serve(socket, listener);
            } catch (IOException ex) {
                if (!listener.isClosed()) {
                    log.accept("Lỗi nhận kết nối: " + ex.getMessage());
                    stopListener(listener);
                }
            }
        }
        log.accept("Server đã dừng.");
    }

    private void serve(Socket socket, ServerSocket listener) {
        try (SocketProtocol.Channel channel = SocketProtocol.server(socket)) {
            log.accept("Client kết nối: " + socket.getRemoteSocketAddress()
                    + " | vân tay khóa AES = " + channel.keyFingerprint());
            history("ACCEPT", "SUCCESS");
            while (!listener.isClosed()) {
                String plain = channel.receive();
                log.accept("Ciphertext: " + channel.lastCiphertext);
                log.accept("Plaintext : " + plain);
                history("RECEIVE", "SUCCESS");
            }
        } catch (EOFException ex) {
            if (!listener.isClosed()) {
                log.accept("Client đã ngắt kết nối.");
                history("CLIENT_DISCONNECT", "SUCCESS");
            }
        } catch (Exception ex) {
            if (!listener.isClosed()) {
                log.accept("Lỗi: " + ex.getMessage());
                history("SESSION", "FAIL");
            }
        } finally {
            synchronized (this) {
                if (activeClient == socket) {
                    activeClient = null;
                }
            }
        }
    }

    private synchronized void stopListener(ServerSocket listener) {
        if (serverSocket == listener) {
            stop();
        }
    }

    private void history(String action, String result) {
        if (DbConfig.isReady()) {
            log.accept(HistoryDao.tryInsert("Server", action, result));
        }
    }

    private static void closeQuietly(java.io.Closeable socket) {
        if (socket != null) {
            try {
                socket.close();
            } catch (IOException ignored) {
                // Socket may already have been closed by its owning thread.
            }
        }
    }
}
