from PyQt5.QtWidgets import QApplication,QPlainTextEdit
from pathlib import Path
app=QApplication([])
w=QPlainTextEdit(Path('evidence/linux.log').read_text().strip())
w.setReadOnly(True);w.setStyleSheet('background:#102d45;color:white;font:26px monospace;padding:20px')
w.resize(1280,390);w.show();app.processEvents();assert not w.verticalScrollBar().maximum();w.grab().save('evidence/linux.png')
