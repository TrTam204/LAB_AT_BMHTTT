package week_04;

import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.security.InvalidKeyException;
import java.security.KeyFactory;
import java.security.KeyPair;
import java.security.KeyPairGenerator;
import java.security.MessageDigest;
import java.security.PrivateKey;
import java.security.PublicKey;
import java.security.SecureRandom;
import java.security.spec.X509EncodedKeySpec;
import java.util.Arrays;
import java.util.Base64;
import java.util.HexFormat;
import javax.crypto.Cipher;
import javax.crypto.KeyAgreement;
import javax.crypto.interfaces.DHPublicKey;
import javax.crypto.spec.DHParameterSpec;
import javax.crypto.spec.GCMParameterSpec;
import javax.crypto.spec.IvParameterSpec;
import javax.crypto.spec.SecretKeySpec;

public final class CryptoUtil {
    private static final SecureRandom RANDOM = new SecureRandom();
    private static final HexFormat HEX = HexFormat.of().withUpperCase();

    private CryptoUtil() {}

    public static String toHex(byte[] data) {
        return HEX.formatHex(data);
    }

    public static byte[] fromHex(String hex) {
        try {
            return HEX.parseHex(hex.trim());
        } catch (IllegalArgumentException ex) {
            throw new IllegalArgumentException("Khóa HEX không hợp lệ.", ex);
        }
    }

    public static String toBase64(byte[] data) {
        return Base64.getEncoder().encodeToString(data);
    }

    public static byte[] fromBase64(String text) {
        try {
            return Base64.getDecoder().decode(text.trim());
        } catch (IllegalArgumentException ex) {
            throw new IllegalArgumentException("Dữ liệu không phải Base64 hợp lệ.", ex);
        }
    }

    public static KeyPair generateDhKeyPair() throws GeneralSecurityException {
        KeyPairGenerator generator = KeyPairGenerator.getInstance("DH");
        generator.initialize(2048, RANDOM);
        return generator.generateKeyPair();
    }

    public static KeyPair generateDhKeyPair(PublicKey peer) throws GeneralSecurityException {
        KeyPairGenerator generator = KeyPairGenerator.getInstance("DH");
        DHParameterSpec params = dhParams(peer);
        generator.initialize(new DHParameterSpec(params.getP(), params.getG()), RANDOM);
        return generator.generateKeyPair();
    }

    private static DHParameterSpec dhParams(PublicKey key) throws InvalidKeyException {
        if (key instanceof DHPublicKey dh && dh.getParams().getP().bitLength() == 2048) {
            return dh.getParams();
        }
        throw new InvalidKeyException("Cần khóa công khai Diffie–Hellman 2048 bit.");
    }

    public static PublicKey importPublicKey(byte[] x509) throws GeneralSecurityException {
        PublicKey key = KeyFactory.getInstance("DH").generatePublic(new X509EncodedKeySpec(x509));
        dhParams(key);
        return key;
    }

    public static byte[] sharedSecret(PrivateKey mine, PublicKey peer) throws GeneralSecurityException {
        dhParams(peer);
        KeyAgreement agreement = KeyAgreement.getInstance("DH");
        agreement.init(mine);
        agreement.doPhase(peer, true);
        return agreement.generateSecret();
    }

    public static String fingerprint(byte[] secret) throws GeneralSecurityException {
        return toHex(MessageDigest.getInstance("SHA-256").digest(secret)).substring(0, 16);
    }

    public static byte[] deriveDesKey(byte[] secret) throws GeneralSecurityException {
        return deriveKey("LAB4-DES", secret, 8);
    }

    public static byte[] deriveAesKey(byte[] secret) throws GeneralSecurityException {
        return deriveKey("LAB4-AES", secret, 16);
    }

    private static byte[] deriveKey(String label, byte[] secret, int length) throws GeneralSecurityException {
        MessageDigest digest = MessageDigest.getInstance("SHA-256");
        digest.update(label.getBytes(StandardCharsets.US_ASCII));
        return Arrays.copyOf(digest.digest(secret), length);
    }

    public static String encryptDes(String text, String keyHex) throws GeneralSecurityException {
        byte[] iv = randomIv(8);
        Cipher cipher = Cipher.getInstance("DES/CBC/PKCS5Padding");
        cipher.init(Cipher.ENCRYPT_MODE, desKey(keyHex), new IvParameterSpec(iv));
        return encode(iv, cipher.doFinal(text.getBytes(StandardCharsets.UTF_8)));
    }

    public static String decryptDes(String encoded, String keyHex) throws GeneralSecurityException {
        byte[] payload = fromBase64(encoded);
        if (payload.length < 16 || payload.length % 8 != 0) {
            throw new IllegalArgumentException("Độ dài bản mã DES không hợp lệ.");
        }
        Cipher cipher = Cipher.getInstance("DES/CBC/PKCS5Padding");
        cipher.init(Cipher.DECRYPT_MODE, desKey(keyHex), new IvParameterSpec(payload, 0, 8));
        return new String(cipher.doFinal(payload, 8, payload.length - 8), StandardCharsets.UTF_8);
    }

    private static SecretKeySpec desKey(String hex) {
        byte[] key = fromHex(hex);
        if (key.length != 8) {
            throw new IllegalArgumentException("Khóa DES phải gồm 16 ký tự HEX (8 byte).");
        }
        return new SecretKeySpec(key, "DES");
    }

    public static String encryptAesGcm(String plain, byte[] key) throws GeneralSecurityException {
        byte[] iv = randomIv(12);
        Cipher cipher = Cipher.getInstance("AES/GCM/NoPadding");
        cipher.init(Cipher.ENCRYPT_MODE, new SecretKeySpec(key, "AES"), new GCMParameterSpec(128, iv));
        return encode(iv, cipher.doFinal(plain.getBytes(StandardCharsets.UTF_8)));
    }

    public static String decryptAesGcm(String encoded, byte[] key) throws GeneralSecurityException {
        byte[] payload = fromBase64(encoded);
        if (payload.length < 28) {
            throw new IllegalArgumentException("Bản mã AES-GCM không hợp lệ.");
        }
        Cipher cipher = Cipher.getInstance("AES/GCM/NoPadding");
        cipher.init(Cipher.DECRYPT_MODE, new SecretKeySpec(key, "AES"), new GCMParameterSpec(128, payload, 0, 12));
        return new String(cipher.doFinal(payload, 12, payload.length - 12), StandardCharsets.UTF_8);
    }

    private static byte[] randomIv(int length) {
        byte[] iv = new byte[length];
        RANDOM.nextBytes(iv);
        return iv;
    }

    private static String encode(byte[] iv, byte[] encrypted) {
        return toBase64(ByteBuffer.allocate(iv.length + encrypted.length).put(iv).put(encrypted).array());
    }
}
