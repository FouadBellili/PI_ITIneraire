from multiprocessing import Process
from datetime import datetime
import os

from utils import Button, LED, LCD
from config.constants import PORT_BOUTON, PORT_LED, LCD_DEVICE_ADDR, GPS_BEIDOU_GLONASS
from config import LSM6DSO_ADDR, LIS3MDL_ADDR, ACCEL_RANGE, ACCEL_FREQ, GYRO_RANGE, GYRO_FREQ, MAGNETO_RANGE, MAGNETO_FREQ
from core.IMU_wrapper import acquisition_imu
from core.GNSS_wrapper import acquisition_gnss
from acquisition.enregistrement import enregistrer_sortie

__all__ = ["Carte"]

class Carte:

    def __init__():
        self.acquisition = False
        self.attente = False

        self.imu_processus = None
        self.gnss_processus = None

        self.output_path = ""
        self.gnss_file = None
        self.imu_file = None

        self.button = Button(PORT_BOUTON)
        self.led = LED(PORT_LED)
        self.lcd = LCD(LCD_DEVICE_ADDR)
        self.button.on_press(self.bouton)

    def bouton(self):
        if self.acquisition:
            self.lancer_acquisition()
        else:
            self.quitter_acquisition()
    
    def init_acquisition():
        self.log("[Initialisation...]")

        while not os.path.exists(self.output_path):
            if self.output_path:
                print("Le dossier n'existe pas !")
            self.output_path = input("Entrez le dossier d'enregistrement de la sortie : ")

        self.log("[En Attente...]")
        while self.attente:
            pass
    
    def lancer_acquisition(self):
        self.acquisition = True

        self.log("[Acquisition...]")
        led.on()

        self.gnss_file = os.path.join(self.output_path, os.path.basename(self.output_path), "_gps.csv")
        self.imu_file  = os.path.join(self.output_path, os.path.basename(self.output_path), "_imu.csv")

        self.imu_processus = Process(
            target=acquisition_imu,
            args=(
                LSM6DSO_ADDR, LIS3MDL_ADDR,
                ACCEL_RANGE, ACCEL_FREQ,
                GYRO_RANGE, GYRO_FREQ,
                MAGNETO_RANGE, MAGNETO_FREQ,
                self.imu_file, self.lcd, True
            )
        )

        self.gnss_processus = Process(
            target=acquisition_gnss,
            args=(GPS_BEIDOU_GLONASS, self.gnss_file, self.lcd, True)
        )

        self.imu_processus.start()
        self.gnss_processus.start()

    def quitter_acquisition():
        self.acquisition = False
        self.attente = False
        self.log("[Enregistrement...]")

        enregistrer_sortie(self.output_path)

        if self.imu_processus is not None:
            self.imu_processus.terminate()
            self.imu_processus.join()
        if self.gnss_processus is not None:
            self.gnss_processus.terminate()
            self.gnss_processus.join()

        self.button.cleanup()
        self.led.off()
        self.led.cleanup()

        self.gnss_file.close()
        self.imu_file.close()
        self.log(f"[Sortie Enregistrée dans : {self.output_path}]")

    def log(self, msg):
        print(msg)
        self.lcd.afficher(msg)