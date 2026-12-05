package week_04;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Locale;
import javax.swing.JFileChooser;
import javax.swing.JFrame;
import javax.swing.JOptionPane;
import javax.swing.JTextArea;
import javax.swing.filechooser.FileNameExtensionFilter;

public final class FileTextIO {
    private FileTextIO() {}

    public static String openText(JFrame parent, JTextArea target) {
        JFileChooser chooser = newChooser();
        if (chooser.showOpenDialog(parent) != JFileChooser.APPROVE_OPTION) {
            return null;
        }
        Path path = chooser.getSelectedFile().toPath();
        try {
            target.setText(Files.readString(path));
            return path.toAbsolutePath().toString();
        } catch (IOException ex) {
            JOptionPane.showMessageDialog(parent, "Không đọc được tệp: " + ex.getMessage());
            return null;
        }
    }

    public static String saveText(JFrame parent, JTextArea source, String defaultName) {
        if (source.getText().isBlank()) {
            JOptionPane.showMessageDialog(parent, "Chưa có nội dung để lưu.");
            return null;
        }
        JFileChooser chooser = newChooser();
        chooser.setSelectedFile(new java.io.File(defaultName));
        if (chooser.showSaveDialog(parent) != JFileChooser.APPROVE_OPTION) {
            return null;
        }
        Path path = chooser.getSelectedFile().toPath();
        if (!path.getFileName().toString().toLowerCase(Locale.ROOT).endsWith(".txt")) {
            path = path.resolveSibling(path.getFileName() + ".txt");
        }
        if (Files.exists(path) && JOptionPane.showConfirmDialog(parent,
                "Ghi đè tệp " + path.getFileName() + "?", "Lưu tệp",
                JOptionPane.YES_NO_OPTION) != JOptionPane.YES_OPTION) {
            return null;
        }
        try {
            Files.writeString(path, source.getText());
            return path.toAbsolutePath().toString();
        } catch (IOException ex) {
            JOptionPane.showMessageDialog(parent, "Không lưu được tệp: " + ex.getMessage());
            return null;
        }
    }

    private static JFileChooser newChooser() {
        JFileChooser chooser = new JFileChooser();
        chooser.setFileFilter(new FileNameExtensionFilter("Text file (*.txt)", "txt"));
        return chooser;
    }
}
