from utils.Button import Button
from config.constants import PORT_BOUTON
from get_imu_data import main
from time import sleep

if __name__ == "__main__":
    acquisition = False

    button = Button(PORT_BOUTON)

    def buttonAppuye():
        global acquisition
        if not acquisition:
            acquisition = True
            main()
        else:
            sys.exit()

    button.on_press(buttonAppuye)

    while 1:
        sleep(1)

    button.cleanup()