#!/usr/bin/env python3
import sys
import os

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt

from database import Database
from ui_main import MainWindow
from styles import DARK_THEME


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Music Player")
    app.setStyleSheet(DARK_THEME)

    db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "library.db")
    db = Database(db_path)

    window = MainWindow(db)
    window.setAcceptDrops(True)
    window.show()

    code = app.exec()
    db.close()
    sys.exit(code)


if __name__ == "__main__":
    main()
