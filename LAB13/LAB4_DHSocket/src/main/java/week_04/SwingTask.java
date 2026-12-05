package week_04;

import java.util.concurrent.Callable;
import java.util.concurrent.ExecutionException;
import java.util.function.Consumer;
import java.util.function.Supplier;
import javax.swing.JFrame;
import javax.swing.JLabel;
import javax.swing.JOptionPane;
import javax.swing.SwingWorker;

final class SwingTask {
    private SwingTask() {}

    static void show(Supplier<? extends JFrame> frame) {
        javax.swing.SwingUtilities.invokeLater(() -> {
            try {
                javax.swing.UIManager.setLookAndFeel("javax.swing.plaf.nimbus.NimbusLookAndFeel");
            } catch (ReflectiveOperationException | javax.swing.UnsupportedLookAndFeelException ignored) {
                // Use the default Swing look and feel if Nimbus is unavailable.
            }
            frame.get().setVisible(true);
        });
    }

    static <T> void run(Callable<T> work, Consumer<T> success, Consumer<Throwable> failure) {
        new SwingWorker<T, Void>() {
            @Override
            protected T doInBackground() throws Exception {
                return work.call();
            }

            @Override
            protected void done() {
                try {
                    success.accept(get());
                } catch (ExecutionException ex) {
                    failure.accept(ex.getCause());
                } catch (InterruptedException ex) {
                    Thread.currentThread().interrupt();
                    failure.accept(ex);
                }
            }
        }.execute();
    }

    static void error(JFrame parent, String message) {
        JOptionPane.showMessageDialog(parent, message, "Lỗi", JOptionPane.ERROR_MESSAGE);
    }

    static void event(JLabel status, String message, String actor, String action, boolean success) {
        status.setText(message);
        if (DbConfig.isReady()) {
            run(() -> HistoryDao.tryInsert(actor, action, success ? "SUCCESS" : "FAIL"),
                result -> {
                    if (message.equals(status.getText())) {
                        status.setText(message + " " + result);
                    }
                }, ignored -> {});
        }
    }
}
