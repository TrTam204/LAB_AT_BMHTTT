package week_03;
import javax.swing.*;
import javax.swing.border.*;
import java.awt.*;
import java.nio.file.*;
import java.util.Arrays;
final class Ui {
    static final Color NAVY=new Color(25,49,68), BG=new Color(238,243,247), GREEN=new Color(24,112,79), RED=new Color(169,42,49);
    static void start(JFrame f){f.setVisible(true);}
    static void launch(java.util.function.Supplier<JFrame> f){SwingUtilities.invokeLater(()->{try{UIManager.setLookAndFeel(UIManager.getSystemLookAndFeelClassName());}catch(Exception ignored){}start(f.get());});}
    static JPanel base(JFrame f,String title,String desc,int w,int h){f.setTitle(title);f.setDefaultCloseOperation(JFrame.DISPOSE_ON_CLOSE);JPanel root=new JPanel(new BorderLayout(12,12));root.setBackground(BG);root.setBorder(new EmptyBorder(12,12,12,12));JPanel head=new JPanel(new GridLayout(2,1,0,5));head.setBorder(new EmptyBorder(16,20,16,20));head.setBackground(NAVY);JLabel a=new JLabel(title),b=new JLabel(desc);a.setForeground(Color.WHITE);a.setFont(a.getFont().deriveFont(Font.BOLD,23f));b.setForeground(new Color(220,232,241));head.add(a);head.add(b);root.add(head,BorderLayout.NORTH);f.setContentPane(root);f.setSize(w,h);f.setMinimumSize(new Dimension(700,470));f.setLocationRelativeTo(null);return root;}
    static JPanel card(LayoutManager layout){JPanel p=new JPanel(layout);p.setBackground(Color.WHITE);p.setBorder(new CompoundBorder(new LineBorder(new Color(210,220,228)),new EmptyBorder(12,12,12,12)));return p;}
    static JButton button(String s,Runnable r){JButton b=new JButton(s);b.addActionListener(e->r.run());return b;}
    static JTextArea area(boolean editable){JTextArea a=new JTextArea();a.setLineWrap(true);a.setWrapStyleWord(true);a.setEditable(editable);a.setFont(new Font(Font.MONOSPACED,Font.PLAIN,14));return a;}
    static JPanel textCard(String title,JTextArea a,JComponent controls){JPanel p=card(new BorderLayout(0,8));p.add(new JLabel(title),BorderLayout.NORTH);p.add(new JScrollPane(a),BorderLayout.CENTER);if(controls!=null)p.add(controls,BorderLayout.SOUTH);return p;}
    static JPanel row(JComponent... cs){JPanel p=new JPanel(new FlowLayout(FlowLayout.LEFT,6,0));p.setOpaque(false);for(JComponent c:cs)p.add(c);return p;}
    static Path choose(JFrame f,boolean save,String name){JFileChooser c=new JFileChooser();if(save)c.setSelectedFile(new java.io.File(name));int n=save?c.showSaveDialog(f):c.showOpenDialog(f);if(n!=JFileChooser.APPROVE_OPTION)return null;Path p=c.getSelectedFile().toPath();if(save&&Files.exists(p)&&JOptionPane.showConfirmDialog(f,"Ghi đè tệp đã tồn tại?","Xác nhận",JOptionPane.YES_NO_OPTION)!=JOptionPane.YES_OPTION)return null;return p;}
    static char[] password(JFrame f,boolean confirm){JPasswordField p=new JPasswordField(20),q=new JPasswordField(20);Object[] fields=confirm?new Object[]{"Mật khẩu (ít nhất 8 ký tự)",p,"Nhập lại mật khẩu",q}:new Object[]{"Mật khẩu tệp khóa",p};if(JOptionPane.showConfirmDialog(f,fields,"Bảo vệ khóa riêng",JOptionPane.OK_CANCEL_OPTION)!=JOptionPane.OK_OPTION)return null;char[] a=p.getPassword(),b=q.getPassword();try{if(confirm&&!Arrays.equals(a,b)){Arrays.fill(a,'\0');throw new IllegalArgumentException("Mật khẩu không khớp");}return a;}finally{Arrays.fill(b,'\0');p.setText("");q.setText("");}}
}
