package week_03;
import javax.swing.*;
import java.awt.*;
public class frm_Menu extends JFrame {
    public frm_Menu(){JPanel root=Ui.base(this,"LAB 12 · MÃ HÓA KHÓA CÔNG KHAI","LAB 3 theo giáo trình | Java Swing · RSA · ECC · RSA-AES · ECDSA · SQL Server",950,560);setDefaultCloseOperation(EXIT_ON_CLOSE);JPanel grid=new JPanel(new GridLayout(2,3,12,12));grid.setOpaque(false);grid.add(tile("3.2 · RSA","Mã hóa thông điệp ngắn bằng RSA-OAEP.",frm_RSA::new));grid.add(tile("3.3 · ECC","ECDH + HKDF + AES-GCM trên P-256.",frm_ECC::new));grid.add(tile("3.4 · RSA + AES","Mã hóa văn bản dài, phát hiện sửa bản mã.",frm_RSA_AES::new));grid.add(tile("3.5 · ECDSA","Ký và xác minh thông điệp.",frm_ECC_Signature::new));grid.add(tile("SQL Server","Kết nối JDBC và kiểm tra quyền.",frm_KetNoiSQL::new));grid.add(tile("Lịch sử thao tác","Tra cứu bảng dbo.History.",frm_LichSu::new));root.add(grid,BorderLayout.CENTER);root.add(new JLabel("Bài 3.1: chạy RSADemo.java bằng Run File (Shift+F6). Chỉ dùng khóa thử nghiệm."),BorderLayout.SOUTH);}
    JPanel tile(String title,String desc,java.util.function.Supplier<JFrame> f){JPanel p=Ui.card(new BorderLayout(0,12));JLabel t=new JLabel(title);t.setFont(t.getFont().deriveFont(Font.BOLD,20));p.add(t,BorderLayout.NORTH);JTextArea a=Ui.area(false);a.setFont(t.getFont().deriveFont(Font.PLAIN,14));a.setText(desc);p.add(a,BorderLayout.CENTER);p.add(Ui.button("Mở chức năng",()->Ui.start(f.get())),BorderLayout.SOUTH);return p;}
    public static void main(String[] args){Ui.launch(frm_Menu::new);}
}
