package week_05;

import javax.swing.*;
import java.util.Arrays;
import java.awt.Frame;
import java.awt.Robot;

public final class CheckMenu {
    public static void main(String[] args) throws Exception {
        try {
            GuiEvidence.robot=new Robot();
            GuiEvidence.menu=GuiEvidence.edt(()->{var menu=new frm_Menu();menu.setVisible(true);return menu;});
            GuiEvidence.open("md5",frm_MD5.class);
            GuiEvidence.set("plaintext","abc");
            GuiEvidence.click("md5");
            GuiEvidence.shot("01_MD5/06_NgoaiTuyen","chưa lưu lịch sử");
            GuiEvidence.close();
            GuiEvidence.open("bcrypt",frm_BCrypt.class);
            GuiEvidence.set("password","MatKhau@123");
            GuiEvidence.click("register");
            GuiEvidence.shot("05_BCrypt/13_ChuaKetNoiSQL","Chưa cấu hình");
            GuiEvidence.close();
            DbConfig.set("127.0.0.1",14333,"LAB5_HamBam","lab5_user",System.getenv("LAB5_SQL_PASSWORD").toCharArray());
            GuiEvidence.open("history",frm_LichSu.class);
            GuiEvidence.waitReady("refresh");
            var model=GuiEvidence.edt(()->((JTable)GuiEvidence.field("tbl_history")).getModel());
            var actual=HistoryDao.loadLatest(50);
            if (actual.getRowCount()!=model.getRowCount()) throw new AssertionError("row count");
            for (int r=0;r<actual.getRowCount();r++) {
                for(int c=0;c<actual.getColumnCount();c++) {
                    if(!java.util.Objects.equals(actual.getValueAt(r,c),model.getValueAt(r,c))) throw new AssertionError("row "+r);
                }
            }
            GuiEvidence.shot("06_SQL_Server/05_JTable_LichSu","Đã tải");
            System.out.println("PASS\tĐối chiếu từng ô JTable với truy vấn SQL ("+actual.getRowCount()+" dòng)");
        } finally {
            GuiEvidence.edt(()->{Arrays.stream(Frame.getFrames()).forEach(Frame::dispose);return null;});
        }
    }
}

