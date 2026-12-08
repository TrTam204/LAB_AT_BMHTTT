package week_05;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;

/**
 * Bài 5.3 - Kiểm tra toàn vẹn tệp bằng SHA-256.
 * Tệp băm "ten_tep.sha256" nằm cạnh tệp gốc, nội dung: "<64 ký tự hex>  ten_tep" (giống lệnh
sha256sum).
 */
public final class FileHashUtil {

    private FileHashUtil() {
    }

    public static String sha256(Path file) throws Exception {
        return HashUtil.hashFile(file, "SHA-256");
    }

    /** Đường dẫn tệp .sha256 tương ứng. */
    public static Path sidecar(Path file) {
        return file.resolveSibling(file.getFileName() + ".sha256");
    }

    public static Path saveHash(Path file) throws Exception {
        Path side = sidecar(file);
        Files.writeString(side, sha256(file) + "  " + file.getFileName() + System.lineSeparator(),
StandardCharsets.UTF_8);
        return side;
    }

    /** true = MATCH (tệp chưa bị thay đổi), false = MISMATCH. */
    public static boolean verify(Path file) throws Exception {
        Path side = sidecar(file);
        if (!Files.exists(side)) {
            throw new IllegalStateException("Chưa có tệp " + side.getFileName() + ". Hãy bấm Save Hash trước.");
        }
        String record = Files.readString(side, StandardCharsets.UTF_8).stripTrailing();
        if (record.length() < 66 || !record.substring(0,64).matches("[A-Fa-f0-9]{64}") ||
                !record.substring(64).equals("  " + file.getFileName())) {
            throw new IllegalArgumentException("Tệp .sha256 sai định dạng hoặc tên tệp.");
        }
        String saved = record.substring(0,64);
        return saved.equalsIgnoreCase(sha256(file));
    }
}
