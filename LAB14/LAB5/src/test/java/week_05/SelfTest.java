package week_05;

import java.nio.file.*;
import java.security.cert.*;
import java.security.interfaces.RSAPublicKey;
import java.sql.*;
import java.util.*;

public final class SelfTest {
    private static int failures;
    interface Check { boolean run() throws Exception; }
    static void check(String name, Check test) {
        try {
            if (!test.run()) throw new AssertionError("Sai kết quả");
            System.out.println("PASS\t" + name);
        } catch (Exception | AssertionError e) {
            failures++;
            System.out.println("FAIL\t" + name + "\t" + e.getMessage());
        }
    }
    static boolean rejects(Check call) throws Exception {
        try { call.run(); return false; }
        catch (IllegalArgumentException | IllegalStateException expected) { return true; }
    }
    static void local() throws Exception {
        for (String row : Files.readAllLines(Path.of("02_DU_LIEU_MAU/vectors.tsv"))) {
            String[] v = row.split("\t",-1);
            String input = v[0].equals("{long}") ? "abc".repeat(10000) : v[0];
            for (int i=0;i<4;i++) {
                String alg = List.of("MD5","SHA-1","SHA-256","SHA-512").get(i);
                String expected = v[i+1];
                check(alg + " " + (v[0].isEmpty() ? "{empty}" : v[0]),
                    () -> HashUtil.hashText(input,alg).equals(expected));
            }
        }
        check("MD5 abc khác abd", () -> !MD5Util.md5("abc").equals(MD5Util.md5("abd")));
        Path data = Path.of("02_DU_LIEU_MAU"), file = data.resolve("hopdong.txt");
        Path temp = Files.createTempDirectory("lab5-");
        Path copy = temp.resolve("hopdong.txt");
        try {
            Files.copy(file, copy);
            check("Thiếu sidecar", () -> rejects(() -> FileHashUtil.verify(copy)));
            FileHashUtil.saveHash(copy);
            check("MATCH ban đầu", () -> FileHashUtil.verify(copy));
            Files.copy(data.resolve("hopdong_modified.txt"),copy,StandardCopyOption.REPLACE_EXISTING);
            check("MISMATCH sau sửa", () -> !FileHashUtil.verify(copy));
            Files.copy(file,copy,StandardCopyOption.REPLACE_EXISTING);
            check("MATCH khôi phục", () -> FileHashUtil.verify(copy));
            Files.writeString(FileHashUtil.sidecar(copy),"bad");
            check("Sai định dạng sidecar", () -> rejects(() -> FileHashUtil.verify(copy)));
        } finally {
            Files.deleteIfExists(FileHashUtil.sidecar(copy)); Files.deleteIfExists(copy); Files.delete(temp);
        }
        var cert = SSLUtil.generate("lab5.local","Truong Dai hoc","Khoa CNTT","Ho Chi Minh","Ho Chi Minh","VN");
        check("Chủ thể và tổ chức phát hành", () -> cert.getSubjectX500Principal().equals(cert.getIssuerX500Principal()));
        check("RSA 2048", () -> ((RSAPublicKey)cert.getPublicKey()).getModulus().bitLength()==2048);
        check("SHA256withRSA và chữ ký", () -> {cert.verify(cert.getPublicKey());return cert.getSigAlgName().equalsIgnoreCase("SHA256withRSA");});
        check("Thời hạn 365 ngày", () -> {cert.checkValidity();return cert.getNotAfter().getTime()-cert.getNotBefore().getTime()==365L*86400000;});
        var parsed=(X509Certificate)CertificateFactory.getInstance("X.509").generateCertificate(
            new java.io.ByteArrayInputStream(SSLUtil.toPem(cert).getBytes(java.nio.charset.StandardCharsets.US_ASCII)));
        check("Đọc PEM và fingerprint", () -> SSLUtil.fingerprint(cert).equals(SSLUtil.fingerprint(parsed)));
        check("CN trống", () -> rejects(() -> SSLUtil.generate("","","","","","VN")!=null));
        check("Country sai", () -> rejects(() -> SSLUtil.generate("lab","","","","","VNM")!=null));
        String pw="MatKhau@123";
        long start=System.nanoTime();
        String a=BCryptUtil.hash(pw), b=BCryptUtil.hash(pw);
        System.out.println("BCrypt A "+a+"\nBCrypt B "+b+"\nHai lần băm (ms) "+(System.nanoTime()-start)/1000000);
        check("Salt ngẫu nhiên", () -> !a.substring(7,29).equals(b.substring(7,29)));
        check("Cost và độ dài", () -> a.startsWith("$2a$12$") && a.length()==60);
        check("Xác thực cả hai hash", () -> BCryptUtil.verify(pw,a) && BCryptUtil.verify(pw,b));
        check("Sai mật khẩu", () -> !BCryptUtil.verify("MatKhau@124",a));
        check("Mật khẩu ngắn", () -> rejects(() -> BCryptUtil.hash("123")!=null));
        check("Giới hạn 72 byte", () -> rejects(() -> BCryptUtil.hash("ấ".repeat(25))!=null));
        check("BCrypt sai định dạng", () -> rejects(() -> BCryptUtil.verify(pw,"bad")));
    }
    static void sql() throws Exception {
        String secret=System.getenv("LAB5_SQL_PASSWORD");
        if (secret==null) { System.out.println("SKIPPED\tTích hợp SQL\tChưa đặt LAB5_SQL_PASSWORD"); return; }
        DbConfig.set("127.0.0.1",14333,"LAB5_HamBam","lab5_user",secret.toCharArray());
        check("JDBC LAB5", () -> DbConfig.test().contains("LAB5_HamBam"));
        String user="sv'O_"+Long.toUnsignedString(System.nanoTime(),36),pw="MatKhau@123";
        check("Đăng ký username chứa dấu nháy", () -> {UserDao.register(user,pw);return true;});
        check("Trùng username", () -> rejects(() -> {UserDao.register(user,pw);return true;}));
        check("Login đúng", () -> UserDao.login(user,pw));
        check("Login sai", () -> !UserDao.login(user,"MatKhau@124"));
        check("Username chưa tồn tại", () -> !UserDao.login(user+"_unknown",pw));
        try (Connection c=DbConfig.open()) {
            for(String t:List.of("HashHistory","PasswordUsers","CertificateHistory")) {
                check("Quyền "+t, () -> {
                    try(var ps=c.prepareStatement("SELECT permission_name FROM sys.fn_my_permissions(?, 'OBJECT')")) {
                        ps.setString(1,"dbo."+t); Set<String> rights=new HashSet<>();
                        try(var rs=ps.executeQuery()){while(rs.next())rights.add(rs.getString(1));}
                        System.out.println(t+" "+rights);
                        return rights.equals(Set.of("SELECT","INSERT"));
                    }
                });
            }
            check("SQL lưu BCrypt", () -> {
                try(var ps=c.prepareStatement("SELECT PasswordHash FROM dbo.PasswordUsers WHERE Username=?")){
                    ps.setString(1,user); try(var rs=ps.executeQuery()){return rs.next() && BCryptUtil.verify(pw,rs.getString(1));}
                }
            });
        }
    }
    public static void main(String[] args) throws Exception {
        if(args.length>0 && args[0].equals("sql")) sql(); else local();
        if(failures!=0) System.exit(1);
    }
}

