from utils import Button, LED, LCD
from config.constants import PORT_BOUTON, PORT_LED, LCD_DEVICE_ADDR, GPS_BEIDOU_GLONASS
from config import LSM6DSO_ADDR, LIS3MDL_ADDR, ACCEL_RANGE, ACCEL_FREQ, GYRO_RANGE, GYRO_FREQ, MAGNETO_RANGE, MAGNETO_FREQ
from GNSS_wrapper import GNSSW
from IMU_wrapper import IMUW
from datetime import datetime
from sys import exit
import os

class StravaDevice:

    def __init__(self, sample_data_path):
        self.sample_data_path = sample_data_path
        self.button = Button(PORT_BOUTON)
        self.button.on_press(self.button_press)
        self.led = LED(PORT_LED)
        self.lcd = LCD(LCD_DEVICE_ADDR)

        self.lcd.afficher("[Initialisation...]")

        gnss_file = os.path.join(sample_data_path, os.path.basename(sample_data_path) + "_gps.csv")
        self.GNSS = GNSSW(GPS_BEIDOU_GLONASS, gnss_file, self.lcd, True)
    
        imu_file = os.path.join(sample_data_path, os.path.basename(sample_data_path) + "_imu.csv")
        self.IMU = IMUW(LSM6DSO_ADDR, LIS3MDL_ADDR, ACCEL_RANGE, ACCEL_FREQ, GYRO_RANGE, GYRO_FREQ, MAGNETO_RANGE, MAGNETO_FREQ, imu_file, None, True)
        self.running = False
    
    def button_press(self):
        if self.running:
            self.running = False
        else:
            self.run()
    
    def update(self):
        self.GNSS.update()
        self.IMU.update()

    def run(self):
        self.running = True

        self.led.afficher("[Acquisition...]")
        self.led.on()

        while self.running:
            self.update()
        
        self.led.off()
        self.quit()

    def quit(self):
        self.led.afficher("[Enregistrement...]")

        desc_file = os.path.join(self.sample_data_path, "description.md")
        with open(desc_file, "w") as file:
            file.write("---- Configuration ----")
            file.write(f"Acceleration Range : {ACCEL_RANGE}")
            file.write(f"Acceleration Fréquence : {ACCEL_FREQ}")
            file.write(f"Gyroscope Range : {GYRO_RANGE}")
            file.write(f"Gyroscope Fréquence : {GYRO_FREQ}")
            file.write(f"Magnétoscope Range : {MAGNETO_RANGE}")
            file.write(f"Magnétoscope Fréquence : {MAGNETO_FREQ}")
            file.write("---- Conditions ----")
            file.write(datatime.now())

        self.button.cleanup()
        self.led.cleanup()
        exit()

if __name__ == "__main__":
    path = input("Sample data path : ")
    StravaDevice(path)