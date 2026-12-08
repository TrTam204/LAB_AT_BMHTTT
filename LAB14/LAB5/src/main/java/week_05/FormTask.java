package week_05;

import java.awt.Component;
import java.awt.Container;
import java.util.concurrent.Callable;
import javax.swing.*;

final class FormTask {
    private FormTask() {}
    static void run(JFrame frame, JLabel status, Callable<Runnable> work) {
        enable(frame.getContentPane(), false);
        status.setText("Đang xử lý…");
        new SwingWorker<Runnable,Void>() {
            protected Runnable doInBackground() throws Exception { return work.call(); }
            protected void done() {
                try { get().run(); }
                catch (Exception e) {
                    Throwable cause = e.getCause() == null ? e : e.getCause();
                    status.setText("Lỗi: " + cause.getMessage());
                } finally { enable(frame.getContentPane(), true); }
            }
        }.execute();
    }
    private static void enable(Container parent, boolean enabled) {
        for (Component c : parent.getComponents()) {
            c.setEnabled(enabled);
            if (c instanceof Container nested) enable(nested, enabled);
        }
    }
}
