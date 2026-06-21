import gui
import sys

if __name__ == "__main__":
    app = gui.QApplication(sys.argv)
    window = gui.MyApp()
    window.show()
    sys.exit(app.exec())