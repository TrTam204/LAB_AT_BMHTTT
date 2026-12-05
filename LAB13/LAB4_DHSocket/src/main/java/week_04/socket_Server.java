package week_04;

import java.util.concurrent.CountDownLatch;

public class socket_Server {
    public static void main(String[] args) throws Exception {
        int port = args.length > 0 ? SocketProtocol.parsePort(args[0]) : SocketProtocol.DEFAULT_PORT;
        ServerWorker worker = new ServerWorker(port, line -> System.out.println("SERVER: " + line));
        worker.start();
        Runtime.getRuntime().addShutdownHook(new Thread(worker::stop));
        new CountDownLatch(1).await();
    }
}
