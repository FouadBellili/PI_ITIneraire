"""
Module de gestion de l’acquisition IMU et GNSS avec la classe Carte.
"""

from multiprocessing import Process
from datetime import datetime
import os

from scripts.utils import Button, LED, LCD, CSVHandler
from scripts.config.constants import PORT_BOUTON, PORT_LED, LCD_DEVICE_ADDR, GPS_BEIDOU_GLONASS
from scripts.config import (
    LSM6DSO_ADDR,
    LIS3MDL_ADDR,
    ACCEL_RANGE,
    ACCEL_FREQ,
    GYRO_RANGE,
    GYRO_FREQ,
    MAGNETO_RANGE,
    MAGNETO_FREQ,
)
from scripts.core.IMU_wrapper import acquisition_imu
from scripts.core.GNSS_wrapper import acquisition_gnss

__all__ = ["Carte"]

class Carte:
    """
    Gère l’acquisition et l’enregistrement des données IMU et GNSS.
    """

    def __init__(self) -> None:
        self.acquisition = False
        self.imu_processus: Process | None = None
        self.gnss_processus: Process | None = None
        self.output_path = ""
        self.imu_path: str = ""
        self.gnss_path: str = ""
        # self.imu_file: CSVHandler | None = None
        # self.gnss_file: CSVHandler | None = None

        self.button = Button(PORT_BOUTON)
        self.led = LED(PORT_LED)
        self.lcd = LCD(LCD_DEVICE_ADDR)
        self.button.on_press(self.bouton)

    def bouton(self) -> None:
        if not self.acquisition:
            self.lancer_acquisition()
        else:
            self.quitter_acquisition()

    def lancer_acquisition(self) -> None:
        """
        Lance les processus d’acquisition IMU et GNSS.
        """
        self.acquisition = True
        self.log("[Acquisition...]")
        self.led.on()

        base = os.path.basename(self.output_path)
        self.gnss_path = os.path.join(self.output_path, f"{base}_gps.csv")
        self.imu_path = os.path.join(self.output_path, f"{base}_imu.csv")

        # Instantiation du handler CSV avec chemins (str)
        self.gnss_file = CSVHandler(self.gnss_path)
        self.imu_file = CSVHandler(self.imu_path)

        # Démarrage des processus, on passe les chemins (str) au lieu des file objects
        self.imu_processus = Process(
            target=acquisition_imu,
            args=(
                LSM6DSO_ADDR,
                LIS3MDL_ADDR,
                ACCEL_RANGE,
                ACCEL_FREQ,
                GYRO_RANGE,
                GYRO_FREQ,
                MAGNETO_RANGE,
                MAGNETO_FREQ,
                self.imu_path,
                self.lcd,
                True,
            ),
        )
        self.gnss_processus = Process(
            target=acquisition_gnss,
            args=(GPS_BEIDOU_GLONASS, self.gnss_path, self.lcd, True),
        )

        self.imu_processus.start()
        self.gnss_processus.start()

    def quitter_acquisition(self) -> None:
        """
        Arrête les processus et termine l’acquisition.
        """
        self.acquisition = False
        self.log("[Enregistrement...]")

        if self.imu_processus is not None:
            self.imu_processus.terminate()
            self.imu_processus.join()
        if self.gnss_processus is not None:
            self.gnss_processus.terminate()
            self.gnss_processus.join()

        # Nettoyage des périphériques
        self.button.cleanup()
        self.led.off()
        self.led.cleanup()

        self.log(f"[Sortie enregistrée dans : {self.output_path}]")

    def log(self, msg: str) -> None:
        print(msg)
        self.lcd.afficher(msg)

    def enregistrer_sortie(self) -> None:
        desc_dir = os.path.join(self.output_path, os.path.basename(self.output_path))
        os.makedirs(desc_dir, exist_ok=True)
        desc_path = os.path.join(desc_dir, "_description.md")
        with open(desc_path, "w") as f:
            f.write("## Configuration\n")
            f.write(f"- Accel Range : {ACCEL_RANGE}\n")
            f.write(f"- Accel Fréq : {ACCEL_FREQ}\n")
            f.write(f"- Gyro Range : {GYRO_RANGE}\n")
            f.write(f"- Gyro Fréq : {GYRO_FREQ}\n")
            f.write(f"- Mag Range : {MAGNETO_RANGE}\n")
            f.write(f"- Mag Fréq : {MAGNETO_FREQ}\n")
            f.write("## Conditions\n")
            f.write(str(datetime.now()))
