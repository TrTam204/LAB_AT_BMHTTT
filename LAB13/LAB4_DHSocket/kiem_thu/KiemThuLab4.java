package week_04;

import java.awt.Component;
import java.awt.Container;
import java.awt.Rectangle;
import java.awt.Robot;
import java.awt.Window;
import java.io.Console;
import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.net.InetSocketAddress;
import java.net.Socket;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.util.Arrays;
import java.util.concurrent.Callable;
import java.util.concurrent.FutureTask;
import java.util.regex.Pattern;
import javax.crypto.AEADBadTagException;
import javax.crypto.interfaces.DHPublicKey;
import javax.swing.JButton;
import javax.swing.JDialog;
import javax.swing.JFileChooser;
import javax.swing.JFrame;
import javax.swing.JLabel;
import javax.swing.JPasswordField;
import javax.swing.JTable;
import javax.swing.SwingUtilities;
import javax.swing.UIManager;
import javax.swing.text.JTextComponent;

public final class KiemThuLab4 {
    private static final String MESSAGE = "Chào Bob! Kiểm thử tiếng Việt có dấu: Nguyễn Hồ Trường Tam.";
    private static final Path EVIDENCE = Path.of("minh_chung");
    private static final Path SAVED_CIPHER = Path.of("descs-test.txt").toAbsolutePath();
    private static final Pattern FINGERPRINT = Pattern.compile("AES = ([0-9A-F]{16})");
    private static final int PORT = SocketProtocol.DEFAULT_PORT;

    public static void main(String[] args) {
        int exit = 0;
        try {
            crypto();
            swing(args.length > 0 && args[0].equals("--sql"));
        } catch (Throwable ex) {
            ex.printStackTrace();
            exit = 1;
        } finally {
            System.exit(exit);
        }
    }

    private static void crypto() throws Exception {
        var alice = CryptoUtil.generateDhKeyPair();
        var bob = CryptoUtil.generateDhKeyPair(alice.getPublic());
        var a = (DHPublicKey) alice.getPublic();
        var b = (DHPublicKey) bob.getPublic();
        check(a.getParams().getP().bitLength() == 2048 && a.getParams().getP().equals(b.getParams().getP())
                && a.getParams().getG().equals(b.getParams().getG()), "DH 2048 và cùng p, g");
        byte[] left = CryptoUtil.sharedSecret(alice.getPrivate(), bob.getPublic());
        byte[] right = CryptoUtil.sharedSecret(bob.getPrivate(), alice.getPublic());
        check(left.length == 256 && Arrays.equals(left, right), "Bí mật chung độc lập trùng nhau");
        check(CryptoUtil.fingerprint(left).equals(CryptoUtil.fingerprint(right)), "Fingerprint DH trùng nhau");
        String aliceKey = CryptoUtil.toHex(CryptoUtil.deriveDesKey(left));
        String bobKey = CryptoUtil.toHex(CryptoUtil.deriveDesKey(right));
        check(aliceKey.length() == 16 && aliceKey.equals(bobKey), "Khóa DES dẫn xuất trùng nhau");
        check(MESSAGE.equals(CryptoUtil.decryptDes(CryptoUtil.encryptDes(MESSAGE, aliceKey), bobKey)), "DES tiếng Việt");
        expect(IllegalArgumentException.class, () -> CryptoUtil.encryptDes(MESSAGE, "xyz"), "DES từ chối HEX lỗi");
        expect(IllegalArgumentException.class, () -> CryptoUtil.decryptDes("@@@", aliceKey), "DES từ chối Base64 lỗi");
        expect(IllegalArgumentException.class, () -> CryptoUtil.decryptDes("AQID", aliceKey), "DES từ chối khung ngắn");
        byte[] aes = CryptoUtil.deriveAesKey(left);
        String ciphertext = CryptoUtil.encryptAesGcm(MESSAGE, aes);
        check(MESSAGE.equals(CryptoUtil.decryptAesGcm(ciphertext, CryptoUtil.deriveAesKey(right))), "AES-GCM tiếng Việt");
        byte[] altered = CryptoUtil.fromBase64(ciphertext);
        altered[altered.length - 1] ^= 1;
        expect(AEADBadTagException.class, () -> CryptoUtil.decryptAesGcm(CryptoUtil.toBase64(altered), aes),
                "AES-GCM từ chối tag bị thay đổi");
        byte[] wrong = aes.clone();
        wrong[0] ^= 1;
        expect(AEADBadTagException.class, () -> CryptoUtil.decryptAesGcm(ciphertext, wrong), "AES-GCM từ chối khóa sai");
    }

    private static void swing(boolean useSql) throws Exception {
        UIManager.setLookAndFeel("javax.swing.plaf.nimbus.NimbusLookAndFeel");
        Files.createDirectories(EVIDENCE);
        Files.deleteIfExists(SAVED_CIPHER);
        var menu = show(frm_Menu::new);
        capture("02_Menu_Chinh", menu);
        long before = 0;
        if (useSql) {
            var form = open(menu, "btn_sql", frm_KetNoiSQL.class);
            Console console = System.console();
            char[] password = console != null
                    ? console.readPassword("SQL Server password: ")
                    : new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8)).readLine().toCharArray();
            edt(() -> {
                field(form, "txt_password", JPasswordField.class).setText(new String(password));
                return null;
            });
            Arrays.fill(password, '\0');
            click(form, "btn_test");
            waitFor(() -> status(form).contains("Kết nối thành công"), "Test Connection SQL Server");
            check(DbConfig.isReady(), "Mật khẩu qua form và JDBC Test Connection");
            capture("04_SQLServer_TestConnection", form);
            try (Connection connection = DbConfig.open();
                    PreparedStatement count = connection.prepareStatement("SELECT COALESCE(MAX(id),0) FROM dbo.EventHistory");
                    ResultSet result = count.executeQuery()) {
                result.next();
                before = result.getLong(1);
            }
            close(form);
        }

        var alice = open(menu, "btn_alice", frm_Alice.class);
        var bob = open(menu, "btn_bob", frm_Bob.class);
        edt(() -> {
            Rectangle desktop = alice.getGraphicsConfiguration().getBounds();
            if (desktop.width >= alice.getWidth() + bob.getWidth()) {
                alice.setLocation(desktop.x + 8, desktop.y + 45);
                bob.setLocation(alice.getX() + alice.getWidth(), alice.getY());
            } else {
                alice.setLocation(desktop.x + 12, desktop.y + 30);
                bob.setLocation(desktop.x + 48, desktop.y + 90);
            }
            return null;
        });
        click(alice, "btn_generate");
        click(bob, "btn_generate");
        click(alice, "btn_display");
        click(bob, "btn_display");
        check(!text(alice, "txt_mykey").isBlank() && text(alice, "txt_mykey").equals(text(bob, "txt_peerkey"))
                && text(bob, "txt_mykey").equals(text(alice, "txt_peerkey")), "Swing A.pub/B.pub xuất và đọc chéo");
        capture("05_Alice_Bob_PublicKey", alice, bob);
        click(alice, "btn_secret");
        click(bob, "btn_secret");
        check(text(alice, "txt_secret").length() == 512 && text(alice, "txt_secret").equals(text(bob, "txt_secret")),
                "Swing bí mật chung trùng nhau");
        check(text(alice, "txt_fingerprint").matches("[0-9A-F]{16}")
                && text(alice, "txt_fingerprint").equals(text(bob, "txt_fingerprint")), "Swing fingerprint trùng nhau");
        capture("06_Alice_Bob_SharedSecret", alice, bob);
        click(alice, "btn_encryptkey");
        click(bob, "btn_encryptkey");
        check(text(alice, "txt_deskey").matches("[0-9A-F]{16}")
                && text(alice, "txt_deskey").equals(text(bob, "txt_deskey"))
                && Files.mismatch(Path.of("data_lab4/A.txt"), Path.of("data_lab4/B.txt")) == -1,
                "Swing A.txt/B.txt chứa cùng khóa DES");
        capture("07_Alice_Bob_DESKey", alice, bob);
        close(alice);
        close(bob);

        var descs = open(menu, "btn_descs", frm_DESCS.class);
        click(descs, "btn_alicekey");
        write(descs, "txt_plaintext", MESSAGE);
        click(descs, "btn_encrypt");
        String cipher = text(descs, "txt_ciphertext");
        check(!cipher.isBlank(), "Swing DESCS mã hóa bằng khóa Alice");
        capture("08_DES_Encrypt", descs);
        edt(() -> {
            SwingUtilities.invokeLater(() -> field(descs, "btn_save", JButton.class).doClick(0));
            return null;
        });
        waitFor(() -> edt(() -> findChooser() != null), "Hộp thoại Save to File");
        edt(() -> {
            JFileChooser chooser = findChooser();
            chooser.setSelectedFile(SAVED_CIPHER.toFile());
            chooser.approveSelection();
            return null;
        });
        waitFor(() -> Files.exists(SAVED_CIPHER), "Tệp bản mã DES");
        check(Files.readString(SAVED_CIPHER).equals(cipher), "Swing Save to File UTF-8");
        write(descs, "txt_ciphertext", "");
        edt(() -> {
            SwingUtilities.invokeLater(() -> field(descs, "btn_open", JButton.class).doClick(0));
            return null;
        });
        waitFor(() -> edt(() -> findChooser() != null), "Hộp thoại Open File");
        edt(() -> {
            JFileChooser chooser = findChooser();
            chooser.setSelectedFile(SAVED_CIPHER.toFile());
            chooser.approveSelection();
            return null;
        });
        waitFor(() -> cipher.equals(text(descs, "txt_ciphertext")), "Swing Open File đúng bản mã");
        write(descs, "txt_plaintext", "");
        click(descs, "btn_bobkey");
        click(descs, "btn_decrypt");
        check(MESSAGE.equals(text(descs, "txt_plaintext")), "Swing DESCS khóa Bob giải mã tiếng Việt");
        capture("09_DES_Decrypt", descs);
        write(descs, "txt_ciphertext", "@@@");
        edt(() -> {
            SwingUtilities.invokeLater(() -> field(descs, "btn_decrypt", JButton.class).doClick(0));
            return null;
        });
        waitFor(() -> edt(() -> errorDialog(descs) != null), "Swing DESCS báo lỗi bản mã hỏng");
        capture("10_DES_Invalid_Input", descs);
        dismiss(descs);
        close(descs);

        var server = open(menu, "btn_server", frm_socket_Server.class);
        var client = open(menu, "btn_client", frm_socket_Client.class);
        click(client, "btn_connect");
        waitFor(() -> edt(() -> errorDialog(client) != null), "Swing Client báo Connection refused");
        capture("16_Socket_ConnectionRefused", client);
        dismiss(client);
        click(server, "btn_start");
        waitFor(() -> status(server).contains("Đang chạy"), "Swing Start cổng 12345");
        click(client, "btn_connect");
        waitFor(() -> status(client).contains("Đã kết nối"), "Swing Client bắt tay lần 1");
        String first = latestFingerprint(text(client, "txt_log"));
        write(client, "txt_message", MESSAGE);
        click(client, "btn_send");
        waitFor(() -> text(server, "txt_log").contains(MESSAGE), "Swing TCP nhận tiếng Việt");
        check(latestFingerprint(text(server, "txt_log")).equals(first), "Hai đầu TCP có cùng fingerprint");
        capture("13_Socket_Swing_Client", client);
        capture("14_Socket_Swing_Server", server);
        click(client, "btn_disconnect");
        waitFor(() -> text(server, "txt_log").contains("Client đã ngắt kết nối"), "Swing Disconnect");
        click(client, "btn_connect");
        waitFor(() -> status(client).contains("Đã kết nối"), "Swing Reconnect");
        String second = latestFingerprint(text(client, "txt_log"));
        check(!first.equals(second), "Phiên TCP mới dùng fingerprint AES khác");
        write(client, "txt_message", "Thông điệp sau khi kết nối lại.");
        click(client, "btn_send");
        waitFor(() -> text(server, "txt_log").contains("Thông điệp sau khi kết nối lại."), "Swing TCP sau reconnect");
        capture("15_Socket_Reconnect", client);

        if (useSql) {
            waitFor(() -> status(client).contains("Đã lưu lịch sử SQL Server"), "Ứng dụng ghi sự kiện SEND vào SQL");
        }
        click(server, "btn_stop");
        waitFor(() -> status(server).contains("Đã dừng"), "Swing Stop khi có Client hoạt động");
        click(client, "btn_disconnect");
        click(server, "btn_start");
        waitFor(() -> status(server).contains("Đang chạy"), "Bind lại cổng sau Stop khi đang nhận");
        click(server, "btn_stop");
        waitFor(() -> status(server).contains("Đã dừng"), "Swing Stop trong lúc chờ accept");
        click(server, "btn_start");
        try (Socket stalled = new Socket()) {
            stalled.connect(new InetSocketAddress("127.0.0.1", PORT), 2000);
            stalled.setSoTimeout(3000);
            new java.io.DataInputStream(stalled.getInputStream()).readUTF();
            click(server, "btn_stop");
            check(stalled.getInputStream().read() == -1, "Stop đóng client trong lúc bắt tay DH");
        }
        close(client);
        close(server);

        if (useSql) {
            var history = open(menu, "btn_history", frm_LichSu.class);
            waitFor(() -> status(history).startsWith("Đã tải "), "Swing tải JTable từ SQL Server");
            long minimum = before;
            check(edt(() -> {
                JTable table = field(history, "tbl_history", JTable.class);
                for (int i = 0; i < table.getRowCount(); i++) {
                    if ((Long) table.getValueAt(i, 0) > minimum
                            && "RECEIVE".equals(table.getValueAt(i, 3))
                            && "SUCCESS".equals(table.getValueAt(i, 4))) {
                        return true;
                    }
                }
                return false;
            }), "JTable hiển thị sự kiện RECEIVE từ phiên vừa chạy");
            capture("17_SQLServer_EventHistory", history);
            close(history);
        }
        close(menu);
        Files.deleteIfExists(SAVED_CIPHER);
    }

    private static JFileChooser findChooser() {
        for (Window window : Window.getWindows()) {
            if (window.isShowing() && window instanceof JDialog dialog) {
                JFileChooser chooser = chooserIn(dialog);
                if (chooser != null) {
                    return chooser;
                }
            }
        }
        return null;
    }

    private static JFileChooser chooserIn(Container parent) {
        for (Component component : parent.getComponents()) {
            if (component instanceof JFileChooser chooser) {
                return chooser;
            }
            if (component instanceof Container child) {
                JFileChooser match = chooserIn(child);
                if (match != null) {
                    return match;
                }
            }
        }
        return null;
    }

    private static <T extends JFrame> T show(Callable<T> create) throws Exception {
        return edt(() -> {
            T frame = create.call();
            frame.setVisible(true);
            return frame;
        });
    }

    private static <T extends JFrame> T open(JFrame from, String button, Class<T> type) throws Exception {
        return edt(() -> {
            field(from, button, JButton.class).doClick(0);
            return Arrays.stream(Window.getWindows()).filter(Window::isShowing)
                    .filter(type::isInstance).map(type::cast).findFirst().orElseThrow();
        });
    }

    private static void click(JFrame frame, String button) throws Exception {
        edt(() -> {
            field(frame, button, JButton.class).doClick(0);
            return null;
        });
    }

    private static String text(JFrame frame, String name) throws Exception {
        return edt(() -> field(frame, name, JTextComponent.class).getText());
    }

    private static String status(JFrame frame) throws Exception {
        return edt(() -> field(frame, "lbl_status", JLabel.class).getText());
    }

    private static void write(JFrame frame, String name, String value) throws Exception {
        edt(() -> {
            field(frame, name, JTextComponent.class).setText(value);
            return null;
        });
    }

    private static <T> T field(JFrame frame, String name, Class<T> type) {
        try {
            var member = frame.getClass().getDeclaredField(name);
            member.setAccessible(true);
            return type.cast(member.get(frame));
        } catch (ReflectiveOperationException ex) {
            throw new IllegalStateException(ex);
        }
    }

    private static JDialog errorDialog(JFrame owner) {
        for (Window window : owner.getOwnedWindows()) {
            if (window instanceof JDialog dialog && dialog.isShowing() && "Lỗi".equals(dialog.getTitle())) {
                return dialog;
            }
        }
        return null;
    }

    private static void dismiss(JFrame frame) throws Exception {
        edt(() -> {
            errorDialog(frame).dispose();
            return null;
        });
    }

    private static void close(JFrame frame) throws Exception {
        edt(() -> {
            frame.dispose();
            return null;
        });
    }

    private static String latestFingerprint(String log) {
        var matcher = FINGERPRINT.matcher(log);
        String result = "";
        while (matcher.find()) {
            result = matcher.group(1);
        }
        if (result.isEmpty()) {
            throw new AssertionError("Không tìm thấy fingerprint AES");
        }
        return result;
    }

    private static void capture(String name, JFrame... frames) throws Exception {
        Rectangle rect = edt(() -> {
            Rectangle combined = new Rectangle(frames[0].getBounds());
            for (JFrame frame : frames) {
                frame.setAlwaysOnTop(true);
                frame.toFront();
                combined.add(frame.getBounds());
                JDialog dialog = errorDialog(frame);
                if (dialog != null) {
                    dialog.toFront();
                    combined.add(dialog.getBounds());
                }
            }
            return combined.intersection(frames[0].getGraphicsConfiguration().getBounds());
        });
        Robot robot = new Robot();
        robot.waitForIdle();
        robot.delay(450);
        var screen = robot.createScreenCapture(rect);
        javax.imageio.ImageIO.write(screen, "png", EVIDENCE.resolve(name + ".png").toFile());
        edt(() -> {
            for (JFrame frame : frames) {
                frame.setAlwaysOnTop(false);
            }
            return null;
        });
    }

    private static <T> T edt(Callable<T> task) throws Exception {
        FutureTask<T> future = new FutureTask<>(task);
        SwingUtilities.invokeAndWait(future);
        return future.get();
    }

    private static void waitFor(Callable<Boolean> predicate, String label) throws Exception {
        long deadline = System.nanoTime() + 12_000_000_000L;
        while (System.nanoTime() < deadline) {
            if (predicate.call()) {
                check(true, label);
                return;
            }
            Thread.sleep(50);
        }
        check(false, label);
    }

    private static void check(boolean success, String label) {
        if (!success) {
            throw new AssertionError("FAIL " + label);
        }
        System.out.println("PASS " + label);
    }

    private static void expect(Class<? extends Throwable> type, Callable<?> action, String label) throws Exception {
        try {
            action.call();
        } catch (Exception ex) {
            check(type.isInstance(ex), label);
            return;
        }
        check(false, label);
    }
}
