from sensors.GNSS import GNSS
from utils import CSVHandler, LCD
from config import GNSS_DEVICE_ADDR, LCD_DEVICE_ADDR, GPS_BEIDOU_GLONASS

class GNSSW:

    def __init__(self, mode=GPS_BEIDOU_GLONASS, save_path="", lcd=None, console=True):
        self.gnss = GNSS(1, GNSS_DEVICE_ADDR)
        self.gnss.initialisation(mode)
        self.save_path = save_path
        self.csv_file = None
        self.lcd = lcd
        self.console = console
        
        if self.save_path:
            self.csv_file = CSVHandler(save_path)
            self.csv_file.create_csv_with_header(['Timestamp','UTC','Latitude','Longitude'])
  
    def update(self):
        # Actualisation des données GNSS
        self.gnss.wait_for_next_scan()  # Attend que le GNSS obtienne le scan suivant
        self.gnss.update()

        if self.save_path and self.gnss.reception_ok:
            self.csv_file.append_row([self.gnss.timestamp, self.gnss.utc, self.gnss.latitude.coordinates_DD, self.gnss.longitude.coordinates_DD])

        latitude = self.gnss.latitude.coordinates_DD
        longitude = self.gnss.longitude.coordinates_DD       

        # Affichage sur le LCD
        if self.gnss.reception_ok:
            self.lcd.afficher(str(latitude)[0:7]+' '+str(longitude)[0:7])
        else:
            self.lcd.afficher("Recherche du signal GNSS...")

        # Affichage sur console
        if self.console:
            print("----------------------- GNSS ---------------------")
            if self.gnss.reception_ok:
                print(f"Nombre de satellites utilisés: {self.gnss.number_satellites}")
                print(f"Latitude : {latitude}")
                print(f"Longitude : {longitude}")
                print("")
            else:
                print("Recherche de signal GNSS...")