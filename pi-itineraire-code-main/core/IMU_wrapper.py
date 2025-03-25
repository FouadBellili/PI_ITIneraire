from time import time, sleep
from utils import CSVHandler
from sensors.IMU import read_IMU, initialize_sensors

class IMUW:

    def __init__(self, XL_addr, MAG_ADDR, accel_range, accel_freq, gyro_range, gyro_freq, magneto_range, magneto_freq, save_path="", lcd=None, console=True):
        self.XL_addr = XL_addr
        self.MAG_ADDR = MAG_ADDR
        self.accel_range = accel_range
        self.gyro_range = gyro_range
        self.gyro_freq = gyro_freq
        self.magneto_range = magneto_range
        self.magneto_freq = magneto_freq
        self.interval = 1 / min(accel_freq, gyro_freq)

        self.save_path = save_path
        self.csv_file = None
        self.lcd = lcd
        self.console = console

        if self.save_path:
            self.csv_file = CSVHandler(csv_out)
            self.csv_file.create_csv_with_header(['Timestamp', 'Accel X', 'Accel Y', 'Accel Z', 'Gyro X', 'Gyro Y', 'Gyro Z', 'Magneto X', 'Magneto Y', 'Magneto Z'])

        # Initialisation des capteurs
        initialize_sensors(self.XL_addr, self.MAG_ADDR, self.accel_range, self.accel_freq, self.gyro_range, self.gyro_freq, self.magneto_range, self.magneto_freq)

    def update(self):
        start_time = time()

        # Lecture des données
        accel_x, accel_y, accel_z, gyro_x, gyro_y, gyro_z, magneto_x, magneto_y, magneto_z = read_IMU(self.XL_addr, self.MAG_ADDR, self.accel_range, self.gyro_range, self.magneto_range)

        # Enregistrement des données dans le fichier CSV
        if self.save_csv:
            self.csv_file.append_row([time(), accel_x, accel_y, accel_z, gyro_x, gyro_y, gyro_z, magneto_x, magneto_y, magneto_z])

        if self.lcd:
            self.lcd.afficher(f"Accelerometer (g): X={accel_x:.3f}, Y={accel_y:.3f}, Z={accel_z:.3f}")

        # Affichage des résultats
        if self.console:
            print("-------------------- IMU --------------------------------------------")
            print(f"Accelerometer (g): X={accel_x:.3f}, Y={accel_y:.3f}, Z={accel_z:.3f}")
            print(f"Gyroscope (dps): X={gyro_x:.3f}, Y={gyro_y:.3f}, Z={gyro_z:.3f}")
            print(f"Magnetometer (gauss): X={magneto_x:.3f}, Y={magneto_y:.3f}, Z={magneto_z:.3f}")
            print('-' * 50)

        # Calcul de la durée de la boucle et ajustement du délai
        elapsed_time = time() - start_time
        time_to_sleep = max(0, interval - elapsed_time)
        sleep(time_to_sleep)