package week_05;

import java.nio.file.Files;
import java.nio.file.Path;
import java.security.cert.CertificateFactory;
import java.security.cert.X509Certificate;

public final class VerifyCertificate {
    public static void main(String[] args) throws Exception {
        Path path = Path.of(args.length == 0 ? "02_DU_LIEU_MAU/lab5_certificate.crt" : args[0]);
        try (var input = Files.newInputStream(path)) {
            X509Certificate cert = (X509Certificate) CertificateFactory.getInstance("X.509").generateCertificate(input);
            cert.verify(cert.getPublicKey());
            cert.checkValidity();
            System.out.println(path.getFileName());
            System.out.println(SSLUtil.describe(cert));
            System.out.println("PASS\tChữ ký và thời hạn của chứng chỉ đọc lại từ đĩa");
        }
    }
}

