package week_03;
import java.security.*;
import java.security.spec.*;
import java.util.*;
import java.nio.ByteBuffer;
import java.nio.file.*;
import javax.crypto.*;
import javax.crypto.spec.*;

public final class KeyStorage {
    private static final String HEADER="LAB3-KEY-V1";
    private static byte[] key(char[] password,byte[] salt) throws Exception { PBEKeySpec spec=new PBEKeySpec(password,salt,600000,256);try{return SecretKeyFactory.getInstance("PBKDF2WithHmacSHA256").generateSecret(spec).getEncoded();}finally{spec.clearPassword();} }
    public static void save(Path path,KeyPair pair,char[] password) throws Exception {if(password.length<8)throw new IllegalArgumentException("Mật khẩu ít nhất 8 ký tự");byte[] pub=pair.getPublic().getEncoded(),pri=pair.getPrivate().getEncoded(),salt=CryptoSupport.randomBytes(16),nonce=CryptoSupport.randomBytes(12),k=key(password,salt),payload=CryptoSupport.concat(ByteBuffer.allocate(4).putInt(pub.length).array(),pub,pri);try{Files.writeString(path,HEADER+"\n"+CryptoSupport.b64(CryptoSupport.concat(salt,nonce,CryptoSupport.gcm(Cipher.ENCRYPT_MODE,k,nonce,payload)))+"\n");}finally{Arrays.fill(k,(byte)0);Arrays.fill(pri,(byte)0);Arrays.fill(payload,(byte)0);} }
    public static KeyPair load(Path path,String algorithm,char[] password) throws Exception {String[] lines=Files.readString(path).strip().split("\\R");if(lines.length!=2||!HEADER.equals(lines[0]))throw new IllegalArgumentException("Tệp khóa không hợp lệ");byte[] all=CryptoSupport.unb64(lines[1]),k=key(password,CryptoSupport.slice(all,0,16)),payload=null;try{payload=CryptoSupport.gcm(Cipher.DECRYPT_MODE,k,CryptoSupport.slice(all,16,28),CryptoSupport.slice(all,28,all.length));int n=ByteBuffer.wrap(CryptoSupport.slice(payload,0,4)).getInt();if(n<1||n>payload.length-5)throw new GeneralSecurityException("Tệp khóa lỗi");KeyFactory f=KeyFactory.getInstance(algorithm);return new KeyPair(f.generatePublic(new X509EncodedKeySpec(CryptoSupport.slice(payload,4,4+n))),f.generatePrivate(new PKCS8EncodedKeySpec(CryptoSupport.slice(payload,4+n,payload.length))));}finally{Arrays.fill(k,(byte)0);if(payload!=null)Arrays.fill(payload,(byte)0);} }
}
