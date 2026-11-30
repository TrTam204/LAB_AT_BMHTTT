package week_03;
import java.awt.*;
import java.nio.file.*;
import javax.imageio.ImageIO;
import javax.swing.*;
/** Runs actual Swing handlers and records real rendered windows, with no database simulation. */
public class SwingEvidence {
    static Path out; static Robot robot; static int checks;
    static void edt(Runnable r)throws Exception{SwingUtilities.invokeAndWait(r);}
    static <T extends JFrame> T make(java.util.function.Supplier<T> factory)throws Exception{java.util.concurrent.atomic.AtomicReference<T> r=new java.util.concurrent.atomic.AtomicReference<>();edt(()->r.set(factory.get()));return r.get();}
    static void show(JFrame f)throws Exception{edt(()->{f.setVisible(true);f.toFront();});robot.waitForIdle();}
    static void capture(JFrame f,String name)throws Exception{robot.waitForIdle();Thread.sleep(160);Rectangle r=f.getBounds();ImageIO.write(robot.createScreenCapture(r),"png",out.resolve(name+".png").toFile());}
    static void close(JFrame f)throws Exception{edt(f::dispose);}
    static void check(boolean ok,String s){if(!ok)throw new AssertionError(s);checks++;System.out.println("PASS | "+s);}
    public static void main(String[] args)throws Exception{out=Path.of(args.length==0?"EVIDENCE":args[0]);Files.createDirectories(out);robot=new Robot();
        frm_Menu menu=make(frm_Menu::new);show(menu);capture(menu,"01_Menu");close(menu);
        frm_RSA rsa=make(frm_RSA::new);show(rsa);edt(()->{rsa.generate();rsa.operate(true);});String first=rsa.encoded.getText();capture(rsa,"02_RSA_Encrypt_1");edt(()->rsa.operate(true));check(!first.equals(rsa.encoded.getText()),"Swing RSA OAEP randomized");capture(rsa,"03_RSA_Encrypt_2");edt(()->rsa.operate(false));check(rsa.result.getText().equals("HELLO RSA"),"Swing RSA decrypt");capture(rsa,"04_RSA_Decrypt");close(rsa);
        frm_ECC ecc=make(frm_ECC::new);show(ecc);edt(()->{ecc.generate();ecc.operate(true);ecc.operate(false);});check(ecc.result.getText().equals("HELLO ECC"),"Swing ECC decrypt");capture(ecc,"05_ECC_Decrypt");java.security.KeyPair old=ecc.pair;edt(()->{ecc.generate();ecc.operate(false);});check(ecc.status.getText().contains("thất bại"),"Swing ECC wrong key");capture(ecc,"06_ECC_Wrong_Key");Path temp=Files.createTempFile("lab12-evidence-",".labkey");char[] pw=java.util.UUID.randomUUID().toString().toCharArray();try{KeyStorage.save(temp,old,pw);var loaded=KeyStorage.load(temp,"EC",pw);edt(()->{ecc.pair=loaded;try{ecc.updateKeys();}catch(Exception e){throw new RuntimeException(e);}ecc.operate(false);});check(ecc.result.getText().equals("HELLO ECC"),"Swing ECC restored key via KeyStorage");capture(ecc,"07_ECC_Restored_Key");}finally{Files.deleteIfExists(temp);java.util.Arrays.fill(pw,'\0');}close(ecc);
        frm_RSA_AES hybrid=make(frm_RSA_AES::new);show(hybrid);edt(()->{hybrid.generate();hybrid.operate(true);hybrid.operate(false);});check(hybrid.plain.getText().length()>1000&&hybrid.plain.getText().equals(hybrid.result.getText()),"Swing RSA-AES long text ("+hybrid.plain.getText().length()+" chars)");capture(hybrid,"08_RSA_AES_Decrypt");edt(()->{hybrid.tamper();hybrid.operate(false);});check(hybrid.status.getText().contains("thất bại"),"Swing RSA-AES tampering");capture(hybrid,"09_RSA_AES_Tamper");close(hybrid);
        frm_ECC_Signature s=make(frm_ECC_Signature::new);show(s);edt(()->{s.generate();s.operate(true);s.operate(false);});check(s.result.getText().equals("VALID"),"Swing ECDSA VALID");capture(s,"10_ECDSA_VALID");edt(()->{s.plain.setText("THONG DIEP B");s.operate(false);});check(s.result.getText().equals("INVALID"),"Swing ECDSA changed message");capture(s,"11_ECDSA_INVALID_Message");edt(()->{s.plain.setText("THONG DIEP A");s.generate();s.operate(false);});check(s.result.getText().equals("INVALID"),"Swing ECDSA wrong key");capture(s,"12_ECDSA_INVALID_Key");close(s);
        System.out.println("TOTAL: "+checks+" PASS; Swing crypto handlers executed; no SQL Server connection.");System.exit(0);
    }
}
