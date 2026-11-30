package week_03;
import javax.swing.*;
import java.awt.*;
public class frm_LichSu extends JFrame {
    final JTable table=new JTable(HistoryDao.model());final JComboBox<String> alg=new JComboBox<>(new String[]{"Tất cả","RSA","ECC","RSA-AES","ECDSA"}),op=new JComboBox<>(new String[]{"Tất cả","ENCRYPT","DECRYPT","SIGN","VERIFY"});final JLabel status=new JLabel();
    public frm_LichSu(){JPanel root=Ui.base(this,"Lịch sử thao tác","SQL Server · dbo.History · tối đa 500 bản ghi mới nhất",1000,590),p=Ui.card(new BorderLayout(0,10));p.add(Ui.row(new JLabel("Thuật toán:"),alg,new JLabel("Thao tác:"),op,Ui.button("Làm mới",this::load)),BorderLayout.NORTH);table.setRowHeight(24);table.setAutoCreateRowSorter(true);p.add(new JScrollPane(table),BorderLayout.CENTER);root.add(p,BorderLayout.CENTER);root.add(status,BorderLayout.SOUTH);load();}
    void load(){try{table.setModel(HistoryDao.load(alg.getSelectedIndex()==0?"":(String)alg.getSelectedItem(),op.getSelectedIndex()==0?"":(String)op.getSelectedItem()));status.setText("Đã đọc "+table.getRowCount()+" bản ghi SQL Server.");status.setForeground(Ui.GREEN);}catch(Exception e){table.setModel(HistoryDao.model());status.setText("Chưa đọc được lịch sử: hãy kiểm tra kết nối SQL Server.");status.setForeground(Ui.RED);}}
    public static void main(String[] args){Ui.launch(frm_LichSu::new);}
}
