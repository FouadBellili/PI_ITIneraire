"""
Module de gestion de l’acquisition IMU et GNSS avec la classe Carte.
"""

from multiprocessing import Process
from datetime import datetime
import os
from typing import Optional

from scripts.utils import Button, LED, LCD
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

    acquisition: bool
    attente: bool
    imu_processus: Optional[Process]
    gnss_processus: Optional[Process]
    output_path: str
    gnss_file: str
    imu_file: str

    def __init__(self) -> None:
        """
        Initialise les périphériques et états.
        """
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

        # Liaison du bouton
        self.button.on_press(self.bouton)

    def bouton(self) -> None:
        """
        Callback sur pression de bouton : démarre ou arrête l’acquisition.
        """
        if not self.acquisition:
            self.lancer_acquisition()
        else:
            self.quitter_acquisition()

    def init_acquisition(self) -> None:
        """
        Prépare le répertoire de sortie et attend l’action.
        """
        self.log("[Initialisation...]")

        # Demande du dossier de sortie si inexistant
        while not os.path.exists(self.output_path):
            if self.output_path:
                print("Le dossier n'existe pas !")
            self.output_path = input("Entrez le dossier d'enregistrement : ")

        self.log("[En Attente...]")
        while self.attente:
            pass

    def lancer_acquisition(self) -> None:
        """
        Lance les processus d’acquisition IMU et GNSS et crée les fichiers.
        """
        self.acquisition = True
        self.log("[Acquisition...]")
        self.led.on()

        # Préparation des chemins de fichiers
        base = os.path.basename(self.output_path)
        self.gnss_file = open(os.path.join(self.output_path, base, "_gps.csv"), "w")
        self.imu_file = open(os.path.join(self.output_path, base, "_imu.csv"), "w")

        # Démarrage des processus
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
                self.imu_file,
                self.lcd,
                True,
            ),
        )
        self.gnss_processus = Process(
            target=acquisition_gnss,
            args=(GPS_BEIDOU_GLONASS, self.gnss_file, self.lcd, True),
        )

        self.imu_processus.start()
        self.gnss_processus.start()

    def quitter_acquisition(self) -> None:
        """
        Arrête les processus, enregistre la sortie et remet à l’état initial.
        """
        self.acquisition = False
        self.attente = False
        self.log("[Enregistrement...]")

        self.enregistrer_sortie()

        # Terminaison des processus
        if self.imu_processus:
            self.imu_processus.terminate()
            self.imu_processus.join()
        if self.gnss_processus:
            self.gnss_processus.terminate()
            self.gnss_processus.join()

        # Nettoyage des périphériques
        self.button.cleanup()
        self.led.off()
        self.led.cleanup()

        # Note: gnss_file et imu_file sont des chemins (str), donc pas de close()
        self.log(f"[Sortie enregistrée dans : {self.output_path}]")

    def enregistrer_sortie(self) -> None:
        """
        Écrit un fichier de description avec la configuration et l’heure.
        """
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

    def log(self, msg: str) -> None:
        """
        Affiche un message dans la console et sur l’écran LCD.

        Args:
            msg: Texte à afficher.
        """
        print(msg)
        self.lcd.afficher(msg)
