package week_05;

import org.mindrot.jbcrypt.BCrypt;

/**
 * Bài 5.5 - Băm mật khẩu bằng BCrypt (thư viện jBCrypt). Mỗi lần băm sinh SALT NGẪU NHIÊN mới,
 * nên cùng một mật khẩu cho ra các chuỗi băm khác nhau; cost 12 = 2^12 vòng lặp (chậm có chủ ý).
 * Chuỗi băm dạng $2a$12$<22 ký tự salt><31 ký tự hash> - dài 60 ký tự.
 */
public final class BCryptUtil {

    public static final int COST = 12;

    private BCryptUtil() {
    }

    public static String hash(String password) {
        validatePassword(password);
        return BCrypt.hashpw(password, BCrypt.gensalt(COST));
    }

    private static void validatePassword(String password) {
        if (password.getBytes(java.nio.charset.StandardCharsets.UTF_8).length > 72) {
            throw new IllegalArgumentException("Mật khẩu vượt quá 72 byte UTF-8.");
        }
        if (password.codePointCount(0,password.length()) < 8) {
            throw new IllegalArgumentException("Mật khẩu phải có ít nhất 8 ký tự.");
        }
    }

    public static boolean verify(String password, String hash) {
        validatePassword(password);
        if (hash == null || !hash.matches("[$]2a[$]12[$][./A-Za-z0-9]{53}")) {
            throw new IllegalArgumentException("Chuỗi BCrypt không hợp lệ (phải bắt đầu bằng $2).");
        }
        return BCrypt.checkpw(password, hash);
    }
}
