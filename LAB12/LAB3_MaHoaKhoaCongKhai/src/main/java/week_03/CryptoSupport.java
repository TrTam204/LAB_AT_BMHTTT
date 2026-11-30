package week_03;
import java.security.*;
import java.security.spec.*;
import java.security.interfaces.RSAKey;
import java.nio.charset.StandardCharsets;
import java.nio.ByteBuffer;
import java.util.*;
import javax.crypto.*;
import javax.crypto.spec.*;

public final class CryptoSupport {
    private CryptoSupport() {}
    static final SecureRandom RNG = new SecureRandom();
    static final OAEPParameterSpec OAEP = new OAEPParameterSpec("SHA-256", "MGF1", MGF1ParameterSpec.SHA256, PSource.PSpecified.DEFAULT);
    public static byte[] randomBytes(int n) { byte[] b = new byte[n]; RNG.nextBytes(b); return b; }
    public static byte[] utf8(String s) { return s.getBytes(StandardCharsets.UTF_8); }
    public static String text(byte[] b) { return new String(b, StandardCharsets.UTF_8); }
    public static String b64(byte[] b) { return Base64.getEncoder().encodeToString(b); }
    public static byte[] unb64(String s) { return Base64.getDecoder().decode(s.replaceAll("\\s+", "")); }
    public static byte[] concat(byte[]... parts) { int n=0; for(byte[] p:parts)n=Math.addExact(n,p.length); ByteBuffer b=ByteBuffer.allocate(n); for(byte[] p:parts)b.put(p); return b.array(); }
    public static byte[] slice(byte[] b,int a,int z) { if(a<0||z<a||z>b.length)throw new IllegalArgumentException("Gói dữ liệu không hợp lệ");return Arrays.copyOfRange(b,a,z); }
    public static KeyPair rsaKeys(int bits) throws Exception { if(bits!=2048&&bits!=3072)throw new IllegalArgumentException("Chỉ hỗ trợ RSA 2048/3072"); KeyPairGenerator g=KeyPairGenerator.getInstance("RSA");g.initialize(bits,RNG);return g.generateKeyPair(); }
    public static KeyPair ecKeys() throws Exception { KeyPairGenerator g=KeyPairGenerator.getInstance("EC");g.initialize(new ECGenParameterSpec("secp256r1"),RNG);return g.generateKeyPair(); }
    public static int rsaBytes(Key k) { return (((RSAKey)k).getModulus().bitLength()+7)/8; }
    public static int limit(Key k) { return rsaBytes(k)-66; }
    public static byte[] rsa(int mode,Key key,byte[] data) throws Exception { if(mode==Cipher.ENCRYPT_MODE&&data.length>limit(key))throw new IllegalArgumentException("Vượt giới hạn RSA: "+limit(key)+" byte UTF-8"); Cipher c=Cipher.getInstance("RSA/ECB/OAEPWithSHA-256AndMGF1Padding"); c.init(mode,key,OAEP);return c.doFinal(data); }
    static byte[] gcm(int mode,byte[] key,byte[] nonce,byte[] data) throws Exception { Cipher c=Cipher.getInstance("AES/GCM/NoPadding");c.init(mode,new SecretKeySpec(key,"AES"),new GCMParameterSpec(128,nonce));return c.doFinal(data); }
    public static byte[] hkdf(byte[] secret,byte[] salt,byte[] info) throws Exception { Mac m=Mac.getInstance("HmacSHA256");m.init(new SecretKeySpec(salt,"HmacSHA256"));byte[] prk=m.doFinal(secret);try {m.init(new SecretKeySpec(prk,"HmacSHA256"));m.update(info);m.update((byte)1);return m.doFinal();}finally{Arrays.fill(prk,(byte)0);} }
    static byte[] derive(PrivateKey pri,PublicKey pub,byte[] salt) throws Exception { KeyAgreement a=KeyAgreement.getInstance("ECDH");a.init(pri);a.doPhase(pub,true);byte[] secret=a.generateSecret();try{return hkdf(secret,salt,utf8("LAB3-ECC-P256-v1"));}finally{Arrays.fill(secret,(byte)0);} }
    public static byte[] eccEncrypt(PublicKey pub,byte[] data) throws Exception { KeyPair eph=ecKeys();byte[] ep=eph.getPublic().getEncoded(),salt=randomBytes(16),nonce=randomBytes(12),key=derive(eph.getPrivate(),pub,salt);try{return concat(ByteBuffer.allocate(4).putInt(ep.length).array(),ep,salt,nonce,gcm(Cipher.ENCRYPT_MODE,key,nonce,data));}finally{Arrays.fill(key,(byte)0);} }
    public static byte[] eccDecrypt(PrivateKey pri,byte[] packet) throws Exception {int n=ByteBuffer.wrap(slice(packet,0,4)).getInt();if(n<1||n>512||packet.length<4+n+44)throw new IllegalArgumentException("Gói ECC không hợp lệ");int p=4+n;PublicKey ep=KeyFactory.getInstance("EC").generatePublic(new X509EncodedKeySpec(slice(packet,4,p)));byte[] key=derive(pri,ep,slice(packet,p,p+16));try{return gcm(Cipher.DECRYPT_MODE,key,slice(packet,p+16,p+28),slice(packet,p+28,packet.length));}finally{Arrays.fill(key,(byte)0);} }
    public static byte[] hybridEncrypt(PublicKey pub,byte[] data) throws Exception {byte[] key=randomBytes(32),nonce=randomBytes(12);try{return concat(rsa(Cipher.ENCRYPT_MODE,pub,key),nonce,gcm(Cipher.ENCRYPT_MODE,key,nonce,data));}finally{Arrays.fill(key,(byte)0);} }
    public static byte[] hybridDecrypt(PrivateKey pri,byte[] packet) throws Exception {int n=rsaBytes(pri);if(packet.length<n+28)throw new IllegalArgumentException("Gói RSA-AES không hợp lệ");byte[] key=rsa(Cipher.DECRYPT_MODE,pri,slice(packet,0,n));try{if(key.length!=32)throw new GeneralSecurityException("Khóa AES không hợp lệ");return gcm(Cipher.DECRYPT_MODE,key,slice(packet,n,n+12),slice(packet,n+12,packet.length));}finally{Arrays.fill(key,(byte)0);} }
    public static byte[] sign(PrivateKey key,byte[] msg) throws Exception {Signature s=Signature.getInstance("SHA256withECDSA");s.initSign(key,RNG);s.update(msg);return s.sign();}
    public static boolean verify(PublicKey key,byte[] msg,byte[] sig) throws Exception {Signature s=Signature.getInstance("SHA256withECDSA");s.initVerify(key);s.update(msg);try{return s.verify(sig);}catch(SignatureException e){return false;}}
}
