package week_03;
import javax.swing.*;
import java.awt.*;
import java.util.Arrays;
public class frm_KetNoiSQL extends JFrame {
    final JTextField host=new JTextField("127.0.0.1"),port=new JTextField("14333"),db=new JTextField("LAB3_MaHoaKhoaCongKhai"),user=new JTextField("lab3_user");final JPasswordField pass=new JPasswordField();final JCheckBox trust=new JCheckBox("Tin cậy chứng chỉ tự ký (chỉ máy lab)",true);final JLabel status=new JLabel("Chưa kiểm tra kết nối");
    public frm_KetNoiSQL(){JPanel root=Ui.base(this,"Kết nối Microsoft SQL Server","JDBC · SQL Server Authentication",790,500),p=Ui.card(new GridLayout(7,2,12,12));String[] labels={"Máy chủ","Cổng TCP","Cơ sở dữ liệu","Tài khoản SQL","Mật khẩu"};JComponent[] fields={host,port,db,user,pass};for(int i=0;i<labels.length;i++){p.add(new JLabel(labels[i]));p.add(fields[i]);}p.add(new JLabel("TLS"));p.add(trust);p.add(new JLabel("Trạng thái"));p.add(status);root.add(p,BorderLayout.CENTER);root.add(Ui.row(Ui.button("Test Connection",this::test),Ui.button("Ngắt kết nối",()->{DbConfig.clear();status.setText("Đã ngắt kết nối");}),Ui.button("Xem lịch sử",()->Ui.start(new frm_LichSu()))),BorderLayout.SOUTH);}
    void test(){char[] pw=pass.getPassword();try{status.setText(DbConfig.test(host.getText().trim(),Integer.parseInt(port.getText().trim()),db.getText().trim(),user.getText().trim(),pw,trust.isSelected()));status.setForeground(Ui.GREEN);}catch(Exception e){DbConfig.clear();status.setText("Kết nối thất bại");status.setForeground(Ui.RED);JOptionPane.showMessageDialog(this,e.getMessage(),"Lỗi JDBC",JOptionPane.ERROR_MESSAGE);}finally{Arrays.fill(pw,'\0');pass.setText("");}}
    public static void main(String[] args){Ui.launch(frm_KetNoiSQL::new);}
}
