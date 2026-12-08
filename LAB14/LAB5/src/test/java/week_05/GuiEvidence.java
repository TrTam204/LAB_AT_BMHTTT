package week_05;

import java.awt.*;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;
import javax.imageio.ImageIO;
import javax.swing.*;
import javax.swing.text.JTextComponent;

public final class GuiEvidence {
    static JFrame menu,frame;
    static java.awt.Robot robot;
    static Path data=Path.of("02_DU_LIEU_MAU").toAbsolutePath();
    static <T> T edt(Callable<T> c) throws Exception {
        var t=new FutureTask<T>(c); EventQueue.invokeAndWait(t);return t.get();
    }
    static Object field(String n) throws Exception {
        var f=frame.getClass().getDeclaredField(n);f.setAccessible(true);return f.get(frame);
    }
    static void set(String n,String value) throws Exception {
        edt(()->{((JTextComponent)field("txt_"+n)).setText(value);return null;});
    }
    static String read(String n) throws Exception {
        return edt(()->((JTextComponent)field("txt_"+n)).getText());
    }
    static String status() throws Exception {return edt(()->((JLabel)field("lbl_status")).getText());}
    static void click(String n) throws Exception {
        edt(()->{((JButton)field("btn_"+n)).doClick();return null;});waitReady(n);
    }
    static void waitReady(String n) throws Exception {
        for(int i=0;i<200;i++) {
            if(edt(()->((JButton)field("btn_"+n)).isEnabled()))return;
            Thread.sleep(100);
        }
        throw new IllegalStateException("Timeout "+n);
    }
    static void open(String n,Class<?> c) throws Exception {
        frame=menu;click(n);
        frame=edt(()->Arrays.stream(Frame.getFrames()).filter(w->c.isInstance(w)&&w.isShowing()).map(w->(JFrame)w).findFirst().orElseThrow());
    }
    static void close() throws Exception {edt(()->{frame.dispose();return null;});frame=menu;}
    static void shot(String id,String expected) throws Exception {
        String observed=frame==menu ? frame.getTitle() : status();
        if(!observed.contains(expected)) throw new AssertionError(id+" "+observed);
        edt(()->{frame.toFront();frame.repaint();return null;});
        robot.waitForIdle();Thread.sleep(320);
        Rectangle r=edt(()->new Rectangle(frame.getLocationOnScreen(),frame.getSize()));
        Path out=Path.of("04_MINH_CHUNG",id+".png");Files.createDirectories(out.getParent());
        var img=robot.createScreenCapture(r);
        if(!ImageIO.write(img,"png",out.toFile()))throw new java.io.IOException("PNG");
        System.out.println("PASS\tGUI "+id+"\t"+observed);
    }
    static JFileChooser chooser(Container p) {
        for(Component c:p.getComponents()){
            if(c instanceof JFileChooser fc)return fc;
            if(c instanceof Container container){var fc=chooser(container);if(fc!=null)return fc;}
        }
        return null;
    }
    static void choose(String button,Path target) throws Exception {
        EventQueue.invokeLater(()->{try{((JButton)field("btn_"+button)).doClick();}catch(Exception e){throw new RuntimeException(e);}});
        for(int i=0;i<100;i++){
            Thread.sleep(100);
            if(edt(()->{
                for(Window w:Window.getWindows())if(w instanceof JDialog dialog && w.isShowing()){
                    var fc=chooser(dialog);
                    if(fc!=null){fc.setSelectedFile(target.toFile());fc.approveSelection();return true;}
                }
                return false;
            })){waitReady(button);return;}
        }
        throw new IllegalStateException("Chưa mở hộp thoại chọn tệp.");
    }
    static void run() throws Exception {
        robot=new Robot();
        menu=edt(()->{var m=new frm_Menu();m.setVisible(true);return m;});frame=menu;
        shot("00_ChuanBi/01_Menu","LAB 5");
        open("sql",frm_KetNoiSQL.class);set("password",System.getenv("LAB5_SQL_PASSWORD"));click("test");set("password","");
        shot("06_SQL_Server/01_SQL_KetNoi_ThanhCong","LAB5_HamBam");close();
        String[] inputs={"abc","abd","Tiếng Việt có dấu","", "Văn bản dài. ".repeat(500)};
        String[] labels={"abc","abd","TiengViet","Rong","VanBanDai"};
        for(String kind:new String[]{"md5","sha"}){
            boolean md=kind.equals("md5");
            open(kind,md?frm_MD5.class:frm_SHA.class);
            for(int i=0;i<(md?5:3);i++){
                set("plaintext",inputs[i]);click(kind);
                if(md && !read("hash").equals(MD5Util.md5(inputs[i])))throw new AssertionError();
                if(!md && !read("sha512").equals(SHAUtil.sha512(inputs[i])))throw new AssertionError();
                shot((md?"01_MD5/":"02_SHA/")+"0"+(i+1)+"_"+kind.toUpperCase()+"_"+labels[i],"Đã lưu");
            }close();
        }
        open("file",frm_FileHash.class);
        Path source=data.resolve("hopdong.txt"), tmp=Files.createTempDirectory("lab5-gui-"), file=tmp.resolve("hopdong.txt");
        Files.copy(source,file);
        try {
            choose("choose",file);click("verify");shot("03_FileHash/09_Verify_Thieu_Sidecar","Chưa có tệp");
            click("hash");shot("03_FileHash/02_FileHash_SHA256","Đã lưu");
            click("save");shot("03_FileHash/03_Save_Hash","Đã lưu");
            Files.copy(FileHashUtil.sidecar(file),FileHashUtil.sidecar(source),StandardCopyOption.REPLACE_EXISTING);
            click("verify");shot("03_FileHash/04_Verify_MATCH","MATCH ·");
            Files.copy(data.resolve("hopdong_modified.txt"),file,StandardCopyOption.REPLACE_EXISTING);
            click("verify");shot("03_FileHash/06_Verify_MISMATCH","MISMATCH");
            Files.copy(source,file,StandardCopyOption.REPLACE_EXISTING);
            click("verify");shot("03_FileHash/07_KhoiPhuc_MATCH","MATCH ·");
            Files.writeString(FileHashUtil.sidecar(file),"abc");click("verify");shot("03_FileHash/10_Sidecar_Sai","sai định dạng");
        } finally {Files.deleteIfExists(FileHashUtil.sidecar(file));Files.deleteIfExists(file);Files.delete(tmp);}
        close();open("ssl",frm_SSL.class);click("generate");shot("04_X509/01_Generate_Certificate","Chữ ký và thời hạn hợp lệ");
        Path cert=data.resolve("lab5_certificate.pem.txt");
        if(Files.exists(cert))throw new IllegalStateException("Tệp chứng chỉ đã tồn tại.");
        choose("save",cert);shot("04_X509/02_Save_Certificate","Đã lưu");
        Files.copy(cert,data.resolve("lab5_certificate.crt"));
        set("cn","");click("generate");shot("04_X509/07_CN_KhongHopLe","CN");
        set("cn","lab5.local");set("c","VNM");click("generate");shot("04_X509/08_Country","Country");close();
        open("bcrypt",frm_BCrypt.class);String user="sinhvien_"+Long.toUnsignedString(System.nanoTime(),36);
        set("user",user);set("password","MatKhau@123");click("hash");String a=read("hash");shot("05_BCrypt/01_BCrypt_Hash_Lan1","ms");
        click("hash");if(a.equals(read("hash")))throw new AssertionError();
        shot("05_BCrypt/02_BCrypt_Hash_Lan2","ms");click("verify");shot("05_BCrypt/03_Verify_Dung_MatKhau","Đúng");
        set("password","MatKhau@124");click("verify");shot("05_BCrypt/04_Verify_Sai_MatKhau","Sai");
        set("password","123");click("hash");shot("05_BCrypt/05_MatKhau_QuaNgan","ít nhất");
        set("password","MatKhau@123");click("register");shot("05_BCrypt/06_Register_SQL_ThanhCong","thành công");
        click("register");shot("05_BCrypt/07_Register_Trung_Username","đã tồn tại");
        click("login");shot("05_BCrypt/08_Login_SQL_ThanhCong","thành công");
        set("password","MatKhau@124");click("login");shot("05_BCrypt/09_Login_SQL_ThatBai","Sai");
        set("user",user+"_unknown");click("login");shot("05_BCrypt/11_Unknown","Sai");
        set("hash","bad");click("verify");shot("05_BCrypt/12_BCrypt_Invalid","không hợp lệ");close();
        open("history",frm_LichSu.class);waitReady("refresh");click("refresh");
        shot("06_SQL_Server/05_JTable_LichSu","Đã tải");close();
    }
    public static void main(String[] args) {
        int code=0;
        try {run();}catch(Throwable e){e.printStackTrace();code=1;}
        System.exit(code);
    }
}

