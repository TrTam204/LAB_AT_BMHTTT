package week_04;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.GeneralSecurityException;
import java.security.PublicKey;

public final class LocalExchange {
    public static final Path DIR = Path.of("data_lab4");

    private LocalExchange() {}

    public static String path(String name) {
        return DIR.resolve(name).toAbsolutePath().toString();
    }

    public static void savePublicKey(String name, PublicKey key) throws IOException {
        saveText(name, CryptoUtil.toBase64(key.getEncoded()));
    }

    public static PublicKey loadPublicKey(String name) throws IOException, GeneralSecurityException {
        return CryptoUtil.importPublicKey(CryptoUtil.fromBase64(read(name, "Generate")));
    }

    public static void saveText(String name, String text) throws IOException {
        Files.createDirectories(DIR);
        Files.writeString(DIR.resolve(name), text);
    }

    public static String loadText(String name) throws IOException {
        return read(name, "Encrypt Secret Key").trim();
    }

    private static String read(String name, String button) throws IOException {
        try {
            return Files.readString(DIR.resolve(name));
        } catch (java.nio.file.NoSuchFileException ex) {
            throw new IOException("Chưa có tệp " + path(name) + ". Hãy bấm " + button + " ở form tương ứng.", ex);
        }
    }
}
