import platform
import sys

if sys.version_info < (3, 15):
    sys.exit(f"CRT Scaler needs Python 3.15 or newer. This is {platform.python_version()}.")

# Must stay below the check, or an older Python fails here before the message shows.
from ui.main_window import MainWindow

if __name__ == "__main__":
    window = MainWindow()
    window.mainloop()
