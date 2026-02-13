# main_gui.py
import sys
import traceback
import os
from datetime import datetime

# Setup basic logging to file for debugging startup crashes
log_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "debug_startup.log")

def log_error(msg):
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(f"{datetime.now()}: {msg}\n")

sys.excepthook = lambda type, value, tb: log_error("".join(traceback.format_exception(type, value, tb)))

try:
    from PyQt6.QtWidgets import QApplication, QMessageBox
    from src.gui.login import LoginWindow
    from src.gui.main_window import MainWindow
    from src.gui.styles import get_app_style
except Exception as e:
    log_error(f"Import Error: {e}")
    sys.exit(1)

def main():
    try:
        log_error("Application starting...")
        app = QApplication(sys.argv)
        app.setStyleSheet(get_app_style())
        
        # Helper class for login data
        class LoginManager:
            def __init__(self):
                self.account = None
            def on_login(self, acc):
                self.account = acc
        
        manager = LoginManager()
        
        # 1. Show Login Dialog
        log_error("Showing LoginWindow")
        login = LoginWindow()
        # Connect signal before exec
        login.login_successful.connect(manager.on_login)
        
        if login.exec():
            if manager.account:
                log_error(f"Login successful for account: {manager.account}")
                # 2. Show Main Window
                window = MainWindow(manager.account)
                window.showMaximized()
                sys.exit(app.exec())
            else:
                log_error("Login successful but no account data")
                QMessageBox.critical(None, "Hata", "Giriş yapılamadı (Hesap nesnesi yok).")
        else:
            log_error("Login cancelled or closed")
            sys.exit(0)

    except Exception as e:
        log_error(f"Runtime Error: {e}")
        traceback.print_exc()

if __name__ == "__main__":
    main()
