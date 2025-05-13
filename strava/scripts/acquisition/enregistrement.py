from time import datetime
from config import ACCEL_RANGE, ACCEL_FREQ, GYRO_RANGE, GYRO_FREQ, MAGNETO_RANGE, MAGNETO_FREQ

__all__ = ["enregistrement"]

def enregistrer_sortie(path):
    desc_file = os.path.join(path, os.path.basename(path), "_description.md")
    with open(desc_file, "w") as fichier:
        fichier.write("## Configuration\n")
        fichier.write(f"-Acceleration Range : {ACCEL_RANGE}\n")
        fichier.write(f"-Acceleration Fréquence : {ACCEL_FREQ}\n")
        fichier.write(f"-Gyroscope Range : {GYRO_RANGE}\n")
        fichier.write(f"-Gyroscope Fréquence : {GYRO_FREQ}\n")
        fichier.write(f"-Magnétoscope Range : {MAGNETO_RANGE}\n")
        fichier.write(f"-Magnétoscope Fréquence : {MAGNETO_FREQ}\n")
        fichier.write("## Conditions\n")
        fichier.write(str(datetime.now()))