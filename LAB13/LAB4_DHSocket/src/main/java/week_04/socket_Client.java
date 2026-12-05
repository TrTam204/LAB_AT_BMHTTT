package week_04;

import java.net.ConnectException;
import java.net.Socket;
import java.nio.charset.StandardCharsets;
import java.util.Scanner;

public class socket_Client {
    public static void main(String[] args) throws Exception {
        String host = args.length > 0 ? args[0] : "127.0.0.1";
        int port = args.length > 1 ? SocketProtocol.parsePort(args[1]) : SocketProtocol.DEFAULT_PORT;
        try (Socket socket = new Socket()) {
            SocketProtocol.connect(socket, host, port);
            try (SocketProtocol.Channel channel = SocketProtocol.client(socket);
                    Scanner input = new Scanner(System.in, StandardCharsets.UTF_8)) {
                System.out.println("CLIENT: Đã kết nối " + host + ":" + port
                        + " | vân tay khóa AES = " + channel.keyFingerprint());
                while (true) {
                    System.out.println("Nhập thông điệp (exit để thoát):");
                    if (!input.hasNextLine()) {
                        break;
                    }
                    String message = input.nextLine();
                    if (message.equalsIgnoreCase("exit")) {
                        break;
                    }
                    try {
                        System.out.println("Đã gửi ciphertext: " + channel.send(message));
                    } catch (IllegalArgumentException ex) {
                        System.err.println(ex.getMessage());
                    }
                }
            }
        } catch (ConnectException ex) {
            System.err.println("CLIENT: Không kết nối được (Server đã Start chưa?): " + ex.getMessage());
            System.exit(1);
        }
        System.out.println("CLIENT: Đã ngắt kết nối.");
    }
}
