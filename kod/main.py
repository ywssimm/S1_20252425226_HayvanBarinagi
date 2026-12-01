import os
import sys

KOD_KLASORU = os.path.dirname(os.path.abspath(__file__))
if KOD_KLASORU not in sys.path:
    sys.path.insert(0, KOD_KLASORU)

from database.veritabani import VeriTabani
from gui.ana_pencere import AnaPencere


def main():
    veritabani = VeriTabani()
    uygulama = AnaPencere(veritabani)
    uygulama.mainloop()


if __name__ == "__main__":
    main()